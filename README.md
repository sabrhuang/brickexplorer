# brickexplorer

A python package to help with learning more about LEGO sets!

## Installation

```bash
$ uv add brickexplorer
```

or, without uv, `pip install brickexplorer`.

## Development

```bash
$ uv sync                       # create .venv and install the package with its dev and docs groups
$ uv run pytest                 # run the tests
$ uv run make html -C docs      # build the documentation
$ uv build                      # build the sdist and wheel into dist/
```

# brickexplorer

Search, explore and organize LEGO sets, themes and minifigures in Python, using the
[Compare the Bricks API](https://comparethebricks.com/en-us/api-docs/).
This is a student project and is not affiliated with Compare the Bricks or the LEGO Group.

## Installation

```bash
pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ brickexplorer
```

## Get an API key

1. Create and verify a free account at https://comparethebricks.com/en-us/api-access/
2. Generate a key in your account's Developer API tab.
3. Set it as an environment variable. Never put it in your code.

```bash
export CTB_API_KEY="your-key"
```

## Usage

```python
from brickexplorer import BrickExplorer

bricks = BrickExplorer()
bricks.search_sets(query="flower")
bricks.get_collection(["75192", "10280"])
bricks.compare_themes(["City", "Creator", "Architecture"])
```

The free plan allows 250 requests a day.

## License

`brickexplorer` was created by Sabrina Huang. It is licensed under the terms of the MIT license.

## Credits

`brickexplorer` was created with [`cookiecutter`](https://cookiecutter.readthedocs.io/en/latest/) and the `qmss-pkgs-cookiecutter` [template](https://github.com/QMSS-G5072-2026/qmss-pkgs-cookiecutter), a uv-based fork of [`py-pkgs-cookiecutter`](https://github.com/py-pkgs/py-pkgs-cookiecutter).
