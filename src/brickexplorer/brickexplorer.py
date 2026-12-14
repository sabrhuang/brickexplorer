"""A client for the Compare the Bricks LEGO API."""

import os
import re
import time

import pandas as pd
import requests

BASE_URL = "https://api.comparethebricks.com/v1"


class BrickExplorer:
    """A client for the Compare the Bricks API."""

    def __init__(self, api_key=None):
        api_key = api_key or os.getenv("CTB_API_KEY")
        if not api_key:
            raise ValueError("No API key found. Set CTB_API_KEY.")
        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {api_key}"

    def _get(self, path, params=None, retries=3):
        """Send a GET request, handle errors and return the JSON."""
        for attempt in range(retries):
            response = self.session.get(BASE_URL + path, params=params, timeout=10)
            if response.status_code != 429:
                break
            if attempt < retries - 1:
                time.sleep(2 ** attempt)

        if response.status_code == 401:
            raise RuntimeError("Invalid API key (401).")
        if response.status_code == 404:
            raise RuntimeError("Not found (404).")
        if response.status_code == 429:
            raise RuntimeError("Too many requests (429). Try again later.")
        response.raise_for_status()
        return response.json()

    def _paginate(self, path, params, max_pages=1):
        """Follow the cursor from page to page and collect the records."""
        params = dict(params)
        records = []
        for _ in range(max_pages):
            data = self._get(path, params)
            records.extend(data["data"])
            if not data.get("hasMore"):
                break
            params["cursor"] = data["nextCursor"]
        return records

    def search_sets(self, query=None, theme=None, year=None,
                    min_pieces=None, max_pieces=None, limit=50, max_pages=1):
        """Search and filter LEGO sets.

        Parameters
        ----------
        query : str, optional
            Search text, such as "flower".
        theme : str, optional
            Theme name, such as "City".
        year : int, optional
            Release year.
        min_pieces, max_pieces : int, optional
            Piece count range.
        limit : int, default 50
            Sets per page (at most 250).
        max_pages : int, default 1
            Maximum number of requests.

        Returns
        -------
        pandas.DataFrame
            One row per set.

        Examples
        --------
        >>> BrickExplorer().search_sets(theme="City", year=2024)  # doctest: +SKIP
        """
        params = {"q": query, "theme": theme, "year": year,
                  "minPieces": min_pieces, "maxPieces": max_pieces, "limit": limit}
        records = self._paginate("/sets", params, max_pages)
        columns = ["id", "setNumber", "name", "theme", "year",
                   "pieceCount", "minifigureCount", "retired"]
        df = pd.DataFrame(records).reindex(columns=columns)
        for column in ["year", "pieceCount", "minifigureCount"]:
            df[column] = df[column].astype("Int64")
        return df

    def list_themes(self):
        """Return all LEGO themes with their set counts."""
        return pd.DataFrame(self._get("/themes")["data"])

    def search_minifigures(self, query, limit=50, max_pages=1):
        """Search minifigures by name, such as "astronaut"."""
        params = {"q": query, "limit": limit}
        return pd.DataFrame(self._paginate("/minifigures", params, max_pages))

    def get_set_minifigures(self, set_number):
        """Return the minifigures in a set, such as "75192-1"."""
        set_id = self._set_id(set_number)
        return pd.DataFrame(self._get(f"/sets/{set_id}/minifigures")["data"])

    def get_minifigure_sets(self, code):
        """Return the sets that a minifigure appears in."""
        return pd.DataFrame(self._get(f"/minifigures/{code}/sets")["data"])

    def _set_id(self, set_number):
        """Turn 75192 or "#75192" into "75192-1"."""
        text = str(set_number).strip().lstrip("#")
        if not re.fullmatch(r"[A-Za-z0-9]+(-\d+)?", text):
            raise ValueError(f"Not a valid set number: {set_number!r}")
        return text if "-" in text else f"{text}-1"

    def get_collection(self, set_numbers):
        """Look up your own sets. Unknown numbers have found=False."""
        ids = list(dict.fromkeys(self._set_id(n) for n in set_numbers))
        records = []
        for start in range(0, len(ids), 100):
            params = {"ids": ",".join(ids[start:start + 100]), "limit": 100}
            records.extend(self._get("/sets", params)["data"])
        columns = ["id", "name", "theme", "year", "pieceCount", "minifigureCount"]
        found = pd.DataFrame(records).reindex(columns=columns)
        result = pd.DataFrame({"id": ids}).merge(found, on="id", how="left")
        result["found"] = result["id"].isin(found["id"])
        return result

    def compare_themes(self, themes, year=None, max_pages=10):
        """Compare themes by number of sets and piece count."""
        rows = []
        for theme in themes:
            sets = self.search_sets(theme=theme, year=year,
                                    limit=250, max_pages=max_pages)
            rows.append({"theme": theme,
                         "number_of_sets": len(sets),
                         "average_pieces": sets["pieceCount"].mean(),
                         "sets_with_piece_count": sets["pieceCount"].count()})
        return pd.DataFrame(rows)