import argparse

def cmd_greet(args):
    print(f"Hello, {args.name}!")
    return 0

def cmd_disgreet(args):
    if args.sure:
        print(f"You are a Loser! {args.name}")
    else:
        print(f"You are the best! {args.name}")
    return 0

parser = argparse.ArgumentParser(prog = "demo3")
parser.add_argument("--verison", "-v", action="version", version=0.01)

# 子解析器
sub = parser.add_subparsers(dest="command", metavar="<command>")


greet = sub.add_parser("greet", help="say hello")
greet.add_argument("--name", default="Chase Hu")
# 往 NameSapce 里 塞一个键： func
greet.set_defaults(func=cmd_greet)

disgreet = sub.add_parser("disgreet", help = "say you are a loser")
disgreet.add_argument("--name", default="Chase Hu")
disgreet.add_argument("--sure", action="store_true")
# 往 NameSpace 里 塞一个键: func
disgreet.set_defaults(func=cmd_disgreet)


args = parser.parse_args()
print(args)
if args.command is None:
    parser.print_help()
else:
    raise SystemExit(args.func(args))