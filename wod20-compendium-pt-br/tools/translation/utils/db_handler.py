import json
import os

def load_db(path: str) -> dict:
    """Loads an NDJSON file into a dictionary indexed by _id."""
    result = {}
    if not os.path.exists(path):
        return result
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                _id = obj.get("_id")
                if _id:
                    result[_id] = obj
            except json.JSONDecodeError:
                pass
    return result

def save_db(path: str, entries: dict, original_order: list = None):
    """Saves a dictionary of entries back to an NDJSON file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp_path = path + ".tmp"
    
    with open(temp_path, "w", encoding="utf-8") as f:
        # If we have an original order (list of IDs), use it
        order = original_order if original_order else entries.keys()
        for _id in order:
            if _id in entries:
                f.write(json.dumps(entries[_id], ensure_ascii=False) + "\n")
    
    if os.path.exists(path):
        os.replace(temp_path, path)
    else:
        os.rename(temp_path, path)

def get_db_files(src_dir: str) -> list:
    """Recursively finds all .db files in a directory."""
    db_files = []
    for root, dirs, files in os.walk(src_dir):
        for f in files:
            if f.endswith(".db"):
                rel_path = os.path.relpath(os.path.join(root, f), src_dir)
                db_files.append(rel_path)
    return db_files
