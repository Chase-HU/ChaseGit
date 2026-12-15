import json 
from pathlib import Path



# Here, Let us try to read json 
# translate json to dict in python 

root = Path.cwd().parent.parent
print(root)

meta_path = root / ".chase/snapshots/1/meta.json"
with open(meta_path, encoding="utf-8")as f:
    meta = json.load(f)
print(len(meta["files"]))