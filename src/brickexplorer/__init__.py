# read version from installed package
from importlib.metadata import version
__version__ = version("brickexplorer")
from .brickexplorer import BrickExplorer
