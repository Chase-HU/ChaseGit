import json 
from pathlib import Path
import shutil

store_index = 1
root = Path().cwd()
store_path = root / ".chase" / str(store_index)

shutil.copytree(
    root,
    store_path,
    ignore = shutil.ignore_patterns(".chase")
)

meta_path = store_path / "meta.json"
skip_dirs = {".chase"}
files = []
for p in root.rglob("*"):
    if set(p.parts).isdisjoint(skip_dirs):
        continue
    files.append(p.name)
files = sorted(files)

meta = {
    "id" : 1,
    "message" : "first",
    "files" : files
}

with open(meta_path, "w", encoding="utf-8") as f:
    # ensure_ascii = False (默认是 True) 默认情况下只能显示英文（Ascii char）, 不能显示中文 或者 emoji 等等
    # indent 缩进几个格子 ---> 美观
    json.dump(meta, f, ensure_ascii=False, indent=2)
