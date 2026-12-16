from pathlib import Path
import shutil
import json 
import sys

PROTECTED = {".chase", ".git"}

def is_protected(rel : Path) -> bool:
    return bool(rel.parts) and rel.parts[0] in PROTECTED


def load_meta(meta_path) -> dict:
    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
            # 坏 meta 直接阻止
            if not isinstance(meta, dict):
                raise RuntimeError(f"bad meta: {meta_path}")
            for key in ("id", "time", "message", "files"):
                if key not in meta:
                    raise RuntimeError(f"bad meta: {meta_path}")
        return meta
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"bad meta: {meta_path} : {exc}") from exc 
    
def find_snapshots(snapshots: Path, snapshot_id:int) -> list[Path]:
    """Return all snapshot dirs whose meta id mathches

    Args:
        snapshots (Path): _description_
        snapshot_id (int): _description_

    Returns:
        list[Path]: _description_
    """
    matches = []
    for p in snapshots.iterdir():
        if not p.is_dir():
            continue
        meta = load_meta(p / "meta.json")
        if meta["id"] == snapshot_id:
            matches.append(p)
    return matches

def safe_target(root: Path, rel:Path) -> Path:
    """检验相对路径， 并确保目标父目录在工作区内"""
    if rel.is_absolute() or ".." in rel.parts or is_protected(rel):
        raise OSError(f"unsafe path in snapshot: {rel}")
    
    dst = root / rel
    root_res = root.resolve()
    parent_res = dst.parent.resolve()
    if not parent_res.is_relative_to(root_res):
        raise OSError(f"refusing to write outside workspace:{root_res}")
    
    return dst 

# 写一个迭代器， 带文件类型的遍历迭代器
def iter_workspace(root: Path):
    # 深度优先遍历
    stack = [root]
    while stack:
        current = stack.pop()
        for entry in current.iterdir():
            rel = entry.relative_to(root)
            if is_protected(rel):
                continue
            # 系统链接要单独判断
            if entry.is_symlink():
                yield entry, "link"
                
            elif entry.is_dir():
                yield entry, "dir"
                stack.append(entry)
            
            else:
                yield entry, "file"
                
# 废弃                
def vlidate_delete_target(target:Path, safe_root:Path)->Path:
    # 1. parse the resolve path of safe_root 
    root = safe_root.resolve()
    # 2. parse the resolve path of target
    resloved = target.resolve()
    # 3. hard check 
    if not resloved.relative_to(root) or resloved == root:
        raise ValueError(f"Refuse to delete {target} which is a dangerous path for {safe_root}")
    return resloved

# 坏功能
# Dangerous !!!
def copy_workspace(src:Path, dst:Path):
    """ Use shutil.copytree, But the new files will be removed, too

    Args:
        src (Path): _description_
        dst (Path): _description_
    """
    ignores = [".chase", ".git"]
    
    # 1. the first thing is just a simple copy_tree, this will ensure that the new created files will come into the dst
    shutil.copytree(
        src = src,
        dst = dst,
        ignore = shutil.ignore_patterns(".chase", ".git"),
        dirs_exist_ok = True
    )  
    # 2. remove the more files in dst, this will track the delete operation in src
    
    # 2.1 list the extra_dirs of dst
    src_dirs = {p.relative_to(src) for p in src.rglob("*") if p.is_dir()}
    extra_dirs = []
    for d in dst.rglob("*"):
        if not d.is_dir():
            continue
        if d.relative_to(dst) not in src_dirs:
            for ignore in ignores:
                if ignore not in d.parts:
                    extra_dirs.append(d)
    
    # 2.2 remove the extra dirs safely
    
    for extra_dir in extra_dirs:
        vlidated_path = vlidate_delete_target(extra_dir, dst)
        if vlidated_path.exists():
            shutil.rmtree(vlidated_path)
    
    
    
"""
def mirror(snapshot_id: int):
    # Before mirror that, We Are gonna resotre the snapshot of the current worksapce, So that the user can go back
    
    # We are gonna use a specific directory to store the mirror snapshot
    # which is ".chase/mirror_sanpshot"
    dot_chase = Path.cwd() / ".chase" 
    if not dot_chase.exists():
        raise FileExistsError("[Error:] Check your .chase workspace which has been broken")
    mirror_snap_shot_path = dot_chase / ".mirror_sanpshot"
    mirror_snap_shot_path.mkdir(exist_ok=True)
    # copy logic  root -> .mirror_snap (include the .chase)
    copy_workspace(Path.cwd(), mirror_snap_shot_path)
    
    # Then I am gonna to resore the given snapshot which will cover the current worksapce 
    # if any mistake happens, We will return the workspace
    
    try:
         # 1. check the target snapshot 
         snapshot_path_list = find_snapshots(dot_chase / "snapshots", snapshot_id=snapshot_id)
         if not snapshot_path_list:
             raise ValueError(f"Fail to find snapshots: {snapshot_id}")
         
         # the very upper Path
         snapshot_path = snapshot_path_list[0]
         worksapce_path = dot_chase.parent
         
         copy_workspace(src = snapshot_path / "files", dst = worksapce_path)
         
         
         
    except Exception as e:
        print(e) 
"""

def mirror(src_files:Path, root: Path) -> tuple[int, int]:
    src_file_set: set[Path] = set()
    src_dir_set: set[Path] = set()
    
    
    # 构造 dir_set 的目的是先建立目录树
    # 然后构造 file_set 补充文件， 就像 枝干和叶子
    for p in src_files.rglob("*"):
        rel = p.relative_to(src_files)
        if is_protected(rel):
            continue
        if p.is_dir():
            src_dir_set.add(rel)
        elif p.is_file():
            src_file_set.add(rel)
    
    copied = 0
    # 1) 建目录（包括空目录）， 浅到深
    for rel in sorted(src_dir_set, key = lambda r: len(r.parts)):
        dst = safe_target(root, rel)
        if dst.is_symlink() or (dst.exists() and not dst.is_dir()):
            dst.unlink()
        dst.mkdir(parents=True, exist_ok=True)
    
    # 2) 复制文件
    for rel in sorted(src_file_set):
        src = src_files / rel
        dst = safe_target(root, rel)
        dst.parent.mkdir(parents=True, exist_ok=True)
        # 防止文件通过链接逃逸
        if dst.is_symlink():
            dst.unlink()
        elif dst.is_dir():
            shutil.rmtree(dst)
        shutil.copy2(src, dst)
        copied += 1
        
    # 3) 删除多余文件
    removed = 0
    for path, kind in iter_workspace(root):
        if kind == "dir":
            continue
        rel = path.relative_to(root)
        if rel not in src_file_set:
            path.unlink()
            removed += 1
            

    # 4) 删除多余目录
    dirs = [path for path, kind in iter_workspace(root) if kind == "dir"]
    for d in sorted(dirs, key=lambda p: len(p.relative_to(root).parts), reverse=True):
        rel = d.relative_to(root)
        if rel in src_dir_set:
            continue
        try:
            d.rmdir()
        except OSError:
            pass 
    return copied, removed
 
    
def cmd_restore(args) -> int:
    root = Path.cwd().resolve()
    snapshots = root / ".chase" / "snapshots"

    # 1. 没有快照目录
    if not snapshots.is_dir():
        print("chase: no snapshots", file=sys.stderr)
        return 1  # chase-git error code 

    # 2. 查找目标（先校验，后备份）
    try:
        matches = find_snapshots(snapshots, int(args.id))
    except RuntimeError as exc:
        print(f"chase: {exc}", file=sys.stderr)
        return 1

    if not matches:
        print(f"chase: snapshot {args.id} not found", file=sys.stderr)
        return 1
    if len(matches) > 1:
        print(f"chase: duplicate snapshot id {args.id}", file=sys.stderr)
        return 1

    target = matches[0]

    # 3. 自动快照
    backup_dir = root / ".chase" / "mirror_snap"
    try:
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
        backup_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            root,
            backup_dir,
            ignore=shutil.ignore_patterns(*PROTECTED)
        )           
        
    except OSError as exc:
        print(f"chase: {exc}", file=sys.stderr)
        return 1

    # 4. 镜像 + 失败回滚
    try:
        copied, removed = mirror(target / "files", root)
    except OSError as exc:
        print(f"chase: {exc}", file=sys.stderr)
        try:
            mirror(backup_dir, root)
        except OSError as rb_exc:
            print(f"chase: rollback failed: {rb_exc}", file=sys.stderr)
        return 1

    # 5. 输出
    print(f"Saved snapshot to {backup_dir}")
    removed_text = f", {removed} removed" if removed else ""
    print(f"Restored snapshot {args.id} ({copied} files{removed_text})")
    return 0