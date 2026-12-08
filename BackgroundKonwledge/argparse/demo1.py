import argparse 

parser = argparse.ArgumentParser(prog="demo")



parser.add_argument("time")
parser.add_argument("name")
parser.add_argument("--shout", action="store_true")
parser.add_argument("--store_name", action="store")


args = parser.parse_args()
print(args)
if args.shout:
    print(f"HELLO, {args.name.upper()}!")
else:
    print(f"hello, {args.name}!")
    