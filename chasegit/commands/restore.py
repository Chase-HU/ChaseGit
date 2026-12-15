from pathlib import Path
import shutil
import json 


def find_snapshots(snapshots: Path, snapshot_id:int) -> list[Path]:
    """Return all snapshot dirs whose meta id mathches

    Args:
        snapshots (Path): _description_
        snapshot_id (int): _description_

    Returns:
        list[Path]: _description_
    """
    res = []
    for p in snapshots.iterdir():
        try: 
            with open(p / "meta.json", "r", encoding="utf-8") as f:
                meta = json.load(f)
                if p.name.isdigit() and int(meta["id"]) == snapshot_id:
                    res.append(p)
        except json.JSONDecodeError as jerror:
            pass
        except OSError as exc:
            pass 