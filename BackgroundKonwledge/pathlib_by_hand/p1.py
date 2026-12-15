from pathlib import Path 

root = Path.cwd()


store = root / ".chase"

(store / "snapshots").mkdir(parents=True, exist_ok=True)
for p in root.iterdir():
    print(p.name, p.is_file(), p.relative_to(root).as_posix())