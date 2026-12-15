"""pathlib demo 3：建目录、写文件、读文件——init 真正用到的部分。

运行：python3 demo3.py
"""

import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as td:
    root = Path(td)

    print("== mkdir：parents 与 exist_ok ==")
    try:
        (root / "a" / "b").mkdir()          # 父目录 a 不存在
    except FileNotFoundError:
        print("mkdir() 缺父目录          → FileNotFoundError")

    (root / "a" / "b").mkdir(parents=True)  # 等价于 mkdir -p
    print("mkdir(parents=True) 后 is_dir =", (root / "a" / "b").is_dir())

    (root / "a" / "b").mkdir(parents=True, exist_ok=True)  # 已存在也不报错
    print("再 mkdir(parents=True, exist_ok=True) 不报错")

    try:
        (root / "x" / "y").mkdir(exist_ok=True)  # exist_ok 不负责建父目录
    except FileNotFoundError:
        print("exist_ok=True 但不建父目录 → FileNotFoundError")

    print("\n== write_text：创建或覆盖 ==")
    plain = root / "plain.txt"
    plain.write_text("hello\n")
    print("默认写入字节 =", plain.read_bytes())

    # 显式 encoding + newline：跨平台也保证 \n 就是 \n
    # （Windows 上 newline=None 会把 \n 翻译成 \r\n）
    plain.write_text("hello\n", encoding="utf-8", newline="\n")
    print("显式写入字节 =", plain.read_bytes())

    head = root / "HEAD"
    head.write_text("ref: refs/heads/master\n", encoding="utf-8", newline="\n")
    print("HEAD 字节    =", head.read_bytes())
    print("HEAD 文本    =", repr(head.read_text(encoding="utf-8")))

    cfg = root / "config"
    cfg.write_text(
        "[core]\n\trepositoryformatversion = 0\n\tbare = false\n",
        encoding="utf-8",
        newline="\n",
    )
    print("\nconfig 读回：")
    print(cfg.read_text(encoding="utf-8"))

    print("== 追加：write_text 会清空，追加要用 open('a') ==")
    with cfg.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write("[user]\n\tname = Chase\n")
    print(cfg.read_text(encoding="utf-8"))

    print("== 写二进制用 write_bytes ==")
    blob = root / "data.bin"
    blob.write_bytes(b"\x00\x01\xff")
    print("blob =", blob.read_bytes())

    print("== 不存在的父目录：写入会失败 ==")
    try:
        (root / "missing" / "file.txt").write_text("x")
    except FileNotFoundError:
        print("父目录不存在 → FileNotFoundError（先 mkdir）")

    print("== 覆盖前先判断：重初始化保留已有文件 ==")
    if not head.exists():
        head.write_text("ref: refs/heads/master\n", encoding="utf-8", newline="\n")
    print("HEAD 内容仍是：", repr(head.read_text(encoding="utf-8")))
