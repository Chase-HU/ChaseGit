import argparse 

parser = argparse.ArgumentParser(prog="demo")

parser.add_argument("--version", action="version", version="demo 0.1.0")

try:
    arg = parser.parse_args()
    print(arg)  # 这一行不执行了
except SystemExit as exc:
    print(f"[SystemExit]> argparse 想以 {exc.code} 退出")
