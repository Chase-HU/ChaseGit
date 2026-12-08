import argparse
from . import __version__

parser = argparse.ArgumentParser(prog = "chase", description= "ChaseGit: A mini git built from scratch by ChaseHu.")
parser.add_argument("-v", "--version", action="version", version= __version__, help = "Show the verison of ChaseGit")

# 子解析器工厂， 后续 “init”， "commit" 等解析器都用 sub.add_parser()
sub = parser.add_subparsers(dest="command", metavar="command")

def main(argv : list[str])->int:
    try:
        args = parser.parse_args(argv)
        if args.command is None:
            parser.print_help()
            return 0
    except SystemExit as exc:
        return exc.code