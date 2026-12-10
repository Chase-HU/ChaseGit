import argparse
from . import __version__
from .commands.init import cmd_init
parser = argparse.ArgumentParser(prog = "chase", description= "ChaseGit: A mini git built from scratch by ChaseHu.")
parser.add_argument("-v", "--version", action="version", version= __version__, help = "Show the verison of ChaseGit")

# 子解析器工厂， 后续 “init”， "commit" 等解析器都用 sub.add_parser()
sub = parser.add_subparsers(dest="command", metavar="command")


# <command>



# -----init---------
# 注册 init_command 
initer = sub.add_parser("init", help="Create an empty ChaseGit repository")
initer.add_argument("path", nargs='?', default=".")
# 在initer 的 Namespace 中 塞一个键叫 "func" 值为 cmd_init 的函数地址
initer.set_defaults(func=cmd_init)
# ------------------

def main(argv : list[str])->int:
    try:
        args = parser.parse_args(argv)
        if args.command == "init":
            print("done_init")
            return 0
    except SystemExit as exc:
        return exc.code