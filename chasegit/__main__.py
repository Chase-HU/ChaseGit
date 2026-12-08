# python3 chasegit 的入口

import sys
from .cli import main

# sys.argv 是 参数列表， 第一个是进程名
# print(f"run python script> {sys.argv[0]}")
raise SystemExit(main(sys.argv[1:]))

