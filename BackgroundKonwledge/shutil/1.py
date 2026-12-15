import shutil 
from pathlib import Path

root = Path().cwd()
store = root / ".chase" / "2"


shutil.copytree(
    root,
    store,
    ignore=shutil.ignore_patterns(".chase")
)