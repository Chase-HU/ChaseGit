import shutil 
from pathlib import Path 

src = Path(".chase/snapshots/1/files/a.txt")
dst = Path("a.txt")
dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(src, dst)
