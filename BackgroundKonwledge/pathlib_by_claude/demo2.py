"""pathlib demo 2：判断路径、看 stat、遍历目录。

运行：python3 demo2.py
"""

import tempfile
from pathlib import Path

# __file__ 是本文件路径；三级 parent 从 BackgroundKonwledge/pathlib/ 回到仓库根
repo = Path(__file__).resolve().parent.parent.parent
print("仓库根 =", repo)

print("\n== exists / is_file / is_dir ==")
names = [
    "chase",
    "chasegit",
    "tests",
    "plans/02-课1-init.md",
    ".gitignore",
    "no-such-thing",
]
for name in names:
    p = repo / name
    print(
        f"{name:24} exists={p.exists():<5} "
        f"is_file={p.is_file():<5} is_dir={p.is_dir():<5}"
    )

print("\n== 文件权限位（stat）==")
st = (repo / "chase").stat()
print("st_mode（含文件类型位） =", oct(st.st_mode))
print("权限部分               =", oct(st.st_mode & 0o777))
print("有可执行位             =", bool(st.st_mode & 0o111))
print("大小（字节）           =", st.st_size)

print("\n== 在临时目录里造一棵树并遍历 ==")
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    (root / "refs" / "heads").mkdir(parents=True)
    (root / "refs" / "tags").mkdir(parents=True)
    (root / "objects" / "info").mkdir(parents=True)
    (root / "objects" / "pack").mkdir(parents=True)
    (root / "HEAD").write_text("ref: refs/heads/master\n", encoding="utf-8", newline="\n")
    (root / "config").write_text("[core]\n\tbare = false\n", encoding="utf-8", newline="\n")

    # iterdir() 顺序不保证；要稳定输出就自己排序
    print("iterdir() 原始顺序 :", [p.name for p in root.iterdir()])
    print("iterdir() 排序后   :", sorted(p.name for p in root.iterdir()))

    # rglob("*") 递归所有层级；同样要自己排序
    all_paths = sorted(p.relative_to(root).as_posix() for p in root.rglob("*"))
    print("rglob('*') 排序后  :")
    for rel in all_paths:
        print("  ", rel)

    # glob 只在指定层级匹配；rglob 才递归
    print("glob('*.txt')      :", [p.name for p in root.glob("*.txt")])
    print("glob('refs/*')     :", sorted(p.name for p in root.glob("refs/*")))
    print("rglob('*/*')       :", sorted(p.relative_to(root).as_posix() for p in root.rglob("*/*")))
