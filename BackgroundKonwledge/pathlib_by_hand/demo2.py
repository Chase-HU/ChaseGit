import tempfile 
from pathlib import Path 


repo = Path(__file__).resolve().parent.parent.parent

names = ["chase", "chasegit", "tests", "plans/02-课1-init.md", ".gitignore", "8y2p8eu"]

# p.exists()   p.is_file()   p.is_dir()
for name in names:
    p = repo / name
    print(
        f"{name:24} exists={p.exists():<5}"
        f"if_file:{p.is_file()}, if_directory:{p.is_dir()}"
    )

print("-----------------------------------------")
st = (repo / "chase").stat()
print(st)    


# Let's try to create a dictory in /tmp 
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    print(root)
    (root / "refs" / "heads").mkdir(parents=True)
    (root/ "refs" / "tags").mkdir(parents=True)
    (root/ "objects" / "info").mkdir(parents=True)
    (root/ "objects" / "pack").mkdir(parents=True)
    (root / "HEAD").write_text("ref: refs/head/master\n", encoding="utf-8", newline="\n")
    (root / "config").write_text("[core]\n\tbare = false\n", encoding="utf-8", newline="\n")
    (root / "text.txt").write_text("")
    (root / "refs" / "text2.txt").write_text("")
    (root / "objects" / "info" / "1.py").write_text("print("")", encoding="utf-8", newline="\n")
    
    # iterdir()
    print(f"iterdir() the original order: {[p.name for p in root.iterdir()]}")   
    print(f"iterdir() the sorted order: {sorted(p.name for p in root.iterdir())}")
     
    # rglob("*")
    print([p.relative_to(root).as_posix() for p in root.rglob("*")])
    
    # give rglob a pattern 
    print([p.name for p in root.rglob("*.txt")])
    
    # glob the given directory with given partten 
    print([p.name for p in root.glob("objects/info/*.py")])