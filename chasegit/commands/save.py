import json
import shutil
import sys
from datetime import datetime
from pathlib import Path


def id_in_use(snapshots: Path, candidate:int)->bool:
    """Return True if candidate is used by a directory name or any meta id.

    Args:
        snapshots (Path): snapshots directory
        candidate (int): the meta_id you want to check 

    Returns:
        bool: 
    """
    for p in snapshots.iterdir():
        # 目录名称
        if p.name.isdigit() and p.name == str(candidate):
            return True

        # 读 p / meta.json
        meta_data_path = p / "meta.json"
        try:
            with open(meta_data_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
                if (meta.get("id") == candidate): return True
        # 坏数据留到 list/restore 报错， 这里不崩
        except json.JSONDecodeError as jserror:
            print(jserror)
        except OSError as oserror:
            print(oserror)
            


def next_id(snapshots: Path) -> int:
    """Return the next numeric snapshot id (max existing + 1)."""
    ids = [
        int(p.name)
        for p in snapshots.iterdir()
        if p.is_dir() and p.name.isdigit()
    ]
    return max(ids, default=0) + 1


def collect_files(files_dir: Path) -> list[str]:
    """Return sorted POSIX-relative paths of regular files under files_dir."""
    
    # 后续 shutil 时会直接 ignore ".chase"
    return sorted(
        p.relative_to(files_dir).as_posix()
        for p in files_dir.rglob("*")
        if p.is_file()
    )

def create_snapshot(root:Path, message: str) -> tuple[Path, dict]:
        snapshots = root / ".chase" / "snapshots"
        new_dir: Path | None = None

        try:
            snapshots.mkdir(parents=True, exist_ok=True)
            candidate = next_id(snapshots)
            
            # gate 
            while id_in_use(snapshots, candidate):
                candidate += 1
            version_id = candidate
            
            
            new_dir = snapshots / str(version_id)
            
            # copy 
            shutil.copytree(
                root,
                new_dir / "files",
                ignore=shutil.ignore_patterns(".chase"),
            )
            
            # construct meta 
            files = collect_files(new_dir / "files")
            meta = {
                "id": version_id,
                "time": datetime.now().isoformat(timespec="seconds"),
                "message": message,
                "files": files,
            }
            
            # write meta_file 
            with open(new_dir / "meta.json", "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)
            
            return (new_dir, meta)
        
        except OSError as exc:
            # Remove only this attempt's partial snapshot; older snapshots stay.
            if new_dir is not None:
                shutil.rmtree(new_dir, ignore_errors=True)
            print(f"chase: {exc}", file=sys.stderr)
            raise OSError


def cmd_save(args) -> int:
    root = Path.cwd()
    message = args.message
    try:
        new_dir, meta = create_snapshot(root, message)
    except OSError as exc:
        print(f"chase: {exc}", file=sys.stderr) 
        return 1       
    print(f"Saved snapshot {meta['id']} ({len(meta['files'])} files) to {new_dir}")
    return 0
