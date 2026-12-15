from colorama import just_fix_windows_console
from colorama import Fore, Style
import os 
import sys 
import json
from json import JSONDecodeError
from pathlib import Path

# fix the Windows Terminal 
if os.name == "nt":
    just_fix_windows_console()
    
def load_meta(meta_path : Path) -> dict | None | int:
    """ load the json format into python dict so that we can use the data in python script

    Args:
        meta_path (Path): the target meta.json file 

    Returns:
        dict | None | int : the load data or just None 
                            When int is out which means an error code, throw it out in the outter func
    """
    
    try:
        # use json.load(fp) to load the meta.json
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
            return meta
    except JSONDecodeError as jserror:
        print(jserror)
        raise RuntimeError 
    except OSError as oserror:
        print(oserror)
        raise RuntimeError
    


def collect_snapshots(snapshots: Path) -> list[dict] | None:
    """iterate all the directory of snapshots, if there is a broken meta, then shut down rasie the error code 

    Args:
        snapshots (Path): .chase snapshots path

    Returns:
        list[dict] | None:  ALL the snapshoted repos in snapshots. 
                            |-----------------|
                            |KEY    |VALUE    |
                            |p.name |meta_path|      
                            |sting  | Path()  |
                            |-----------------|
    """
    dirs = [p for p in snapshots.iterdir() if p.is_dir() and p.name.isdigit()]
    dirs.sort(key=lambda p : int(p.name), reverse=True)
    metas = [{p.name: p /"meta.json"} for p in dirs]
    return metas or None 

def cmd_list(args) -> int:
    root = Path.cwd()
    snapshots = root / ".chase" / "snapshots"
    if not snapshots.exists():
        print(Fore.YELLOW + Style.BRIGHT + "[Warning]  " + Style.RESET_ALL + f"chsae: no snapshots")
        return 0
    
    
    metas = collect_snapshots(snapshots=snapshots)
    # 创建了snapshots 但是没有 目录， 显然是被删除了
    if not metas:
        print(Fore.RED + Style.BRIGHT + "[Error]" + Style.RESET_ALL + "SnapShots Broken!")
        return 1
    
    # 逐个遍历打印 遇到错误抛出 退出
    rows = []
    for meta_dict in metas:
        meta_name = next(iter(meta_dict.keys()))
        meta_path = next(iter(meta_dict.values()))
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
                rows.append((meta["id"], meta["time"], meta["message"], meta["files"]))
                   
        except RuntimeError as e:
            print(Fore.RED + Style.BRIGHT + "[Error]" + Style.RESET_ALL + f"{meta_name} Broken!")
            return 1
    rows.sort(key = lambda row : row[0], reverse=True)
    # fprinting 
    print(f"{'ID':<4} {'TIME':<23} {'FILES':<6} 'MESSAGE'")
    for id, time, msg, files in rows:
       print(Fore.YELLOW + Style.BRIGHT + f"{id:<4}" + Style.RESET_ALL + f"{time:<23} {len(files):<6} {msg}")
       print("---------------------------------------------------------------------------------------------")
        
