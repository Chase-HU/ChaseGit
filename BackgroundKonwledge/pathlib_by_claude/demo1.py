"""pathlib demo 1：Path 的构造、拼接与解析。

运行：python3 demo1.py
"""

from pathlib import Path

print("== 构造与类型 ==")
p = Path("a/b/c.txt")
print("p        =", p)
print("type(p)  =", type(p).__name__)
print("str(p)   =", str(p))
print("repr(p)  =", repr(p))

print("\n== / 运算符拼接 ==")
print('Path("a") / "b"                 =', Path("a") / "b")
print('Path("a") / Path("b") / "c.txt" =', Path("a") / Path("b") / "c.txt")
print('Path("/tmp") / "x"              =', Path("/tmp") / "x")
# 右边是绝对路径时，左边的部分会被丢掉——这是 pathlib 的约定，不是 bug
print('Path("/tmp") / "/etc"           =', Path("/tmp") / "/etc")
print('Path("a") / "b" == Path("a/b")  =', Path("a") / "b" == Path("a/b"))

print("\n== 相对路径 vs 绝对路径 ==")
print("Path.cwd()          =", Path.cwd())
print('Path(".").resolve() =', Path(".").resolve())

rel = Path("plans") / "02-课1-init.md"
print("rel          =", rel)
print("absolute()   =", rel.absolute())   # 只补全成绝对路径，不做其它规整
print("resolve()    =", rel.resolve())    # 绝对路径 + 规整 . / .. + 解析符号链接

print("\n== resolve 不要求路径存在 ==")
not_yet = Path("no/such/dir")
print("resolve() 仍可用 =", not_yet.resolve())     # 默认 strict=False
try:
    not_yet.resolve(strict=True)
except FileNotFoundError:
    print("strict=True 会检查存在 → FileNotFoundError")

print("\n== 点与点点：Path 构造时只折叠 .，不折叠 .. ==")
print('Path("a/./b")       =', Path("a/./b"))
print('Path("a/../b")      =', Path("a/../b"))
print('Path("a/../b").resolve() =', Path("a/../b").resolve())

print("\n== 取路径的零件 ==")
q = Path("/usr/bin/python3")
print("q           =", q)
print("q.parts     =", q.parts)
print("q.name      =", q.name)
print("q.stem      =", q.stem)
print("q.suffix    =", repr(q.suffix))
print("q.parent    =", q.parent)
print('Path("file").parent =', repr(str(Path("file").parent)), "← 不是空字符串")

print("\n== 改名不碰磁盘 ==")
print('Path("archive.tar.gz").suffix =', Path("archive.tar.gz").suffix)
print('Path("archive.tar.gz").stem   =', Path("archive.tar.gz").stem)
print('Path("file.txt").with_suffix(".md")   =', Path("file.txt").with_suffix(".md"))
print('Path("a/b/c.txt").with_name("d.txt")  =', Path("a/b/c.txt").with_name("d.txt"))

print("\n== ~ 不会自动展开 ==")
print('Path("~")            =', Path("~"), "← 字面量，不是家目录")
print('Path("~/notes").expanduser() =', Path("~/notes").expanduser())
print("Path.home()          =", Path.home())

print("\n== Path 只是对象：纯计算不访问磁盘 ==")
ghost = Path("/definitely/not/here")
print("ghost.name   =", ghost.name, "← 纯计算，不查磁盘")
print("ghost.exists() =", ghost.exists(), "← 这一下才访问磁盘")
