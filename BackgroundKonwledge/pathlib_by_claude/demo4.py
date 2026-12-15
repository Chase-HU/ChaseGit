"""pathlib demo 4：常见异常、删除、符号链接。

运行：python3 demo4.py
"""

import errno
import os
import shutil
import tempfile
from pathlib import Path

print("== 异常都属于 OSError ==")
for exc in (FileNotFoundError, FileExistsError, PermissionError,
            NotADirectoryError, IsADirectoryError):
    print(f"{exc.__name__:22} 是 OSError 的子类:", issubclass(exc, OSError))

with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    file = root / "a-file"
    file.write_text("x", encoding="utf-8")

    print("\n== 把文件当目录 ==")
    try:
        (file / "child").write_text("y")
    except NotADirectoryError as exc:
        print("写 file/child →", type(exc).__name__, "| errno =", exc.errno, "(ENOTDIR)")
    try:
        list(file.iterdir())
    except NotADirectoryError as exc:
        print("iterdir(file) →", type(exc).__name__)

    print("\n== mkdir 撞上同名文件：exist_ok 也救不了 ==")
    try:
        file.mkdir(exist_ok=True)
    except FileExistsError as exc:
        print("mkdir 同名文件 →", type(exc).__name__)

    print("\n== 读不存在的文件 ==")
    try:
        (root / "missing").read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        print("read_text(不存在) →", type(exc).__name__, "| errno =", exc.errno)

    print("\n== 删除 ==")
    file.unlink()
    print("unlink 后 exists =", file.exists())
    file.unlink(missing_ok=True)          # 已不存在也不报错（3.8+）
    print("unlink(missing_ok=True) 通过")

    empty = root / "empty"
    empty.mkdir()
    empty.rmdir()                          # 只能删空目录
    print("rmdir 空目录后 exists =", empty.exists())

    full = root / "full"
    (full / "x").mkdir(parents=True)
    try:
        full.rmdir()
    except OSError as exc:
        print("rmdir 非空目录 → OSError | errno =", exc.errno, "(ENOTEMPTY)")
    shutil.rmtree(full)                    # 非空目录要 shutil.rmtree
    print("shutil.rmtree 后 exists =", full.exists())

    print("\n== 符号链接（测试里遇到 realpath 差异时想到它）==")
    target = root / "target.txt"
    target.write_text("t", encoding="utf-8")
    link = root / "link"
    link.symlink_to(target)
    broken = root / "broken"
    broken.symlink_to(root / "nowhere")

    print("link    : is_symlink =", link.is_symlink(), "| is_file =", link.is_file())
    print("broken  : is_symlink =", broken.is_symlink(), "| exists =", broken.exists())

    print("\n== 权限不足 ==")
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        locked = root / "locked"
        locked.mkdir()
        locked.chmod(0o500)                # r-x，不能写
        try:
            (locked / "inside").write_text("x")
        except PermissionError as exc:
            print("在只读目录里写 →", type(exc).__name__, "| errno =", exc.errno, "(EACCES)")
        finally:
            locked.chmod(0o700)            # 恢复，否则临时目录都删不掉

print("\n== 统一捕获：except OSError 能接住以上全部 ==")
try:
    Path("/definitely/not/here/file.txt").read_text()
except OSError as exc:
    print("OSError 捕获到：", type(exc).__name__, "|", exc)
