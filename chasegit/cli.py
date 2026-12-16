import argparse
from . import __version__
from .commands.save import cmd_save
from .commands.list import cmd_list
from .commands.restore import cmd_restore

parser = argparse.ArgumentParser(prog = "chase", description= "ChaseGit: A mini git built from scratch by ChaseHu.")
parser.add_argument("-v", "--version", action="version", version= __version__, help = "Show the verison of ChaseGit")

# 子解析器工厂， 后续 “init”， "commit" 等解析器都用 sub.add_parser()
sub = parser.add_subparsers(dest="command", metavar="command")


# <command>


# -----save---------
# 注册 save 
saver = sub.add_parser("save", help = "Save a snapshot of the current directory")
saver.add_argument("-m", "--message", default="")
saver.set_defaults(func = cmd_save)
# ------------------


#-----list-----------
# regist List 
lister = sub.add_parser("list", help = "List saved snapshots")
lister.set_defaults(func = cmd_list)
def main(argv : list[str])->int:
    try:
        args = parser.parse_args(argv)
        
        if args.command is not None:
            return(args.func(args))
            
        else:
            parser.print_help()
            return 0
            
    except SystemExit as exc:
        return exc.code


#--------restore-----------
restorer = sub.add_parser("restore", help = "restore the current worksapce to the given snapshot")
restorer.add_argument("id", help = "The snapshot's id you want to restore")
restorer.set_defaults(func = cmd_restore)


