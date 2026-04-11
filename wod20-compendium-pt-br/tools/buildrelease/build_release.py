import os
import zipfile
import json
from pathlib import Path

def build_release():
    # Paths relative to script location (Releases folder moved inside buildrelease)
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    source_folder_name = "wod20-compendium-pt-br"
    source_dir = project_root / source_folder_name
    releases_dir = Path(__file__).resolve().parent / "Releases"
    module_json_path = source_dir / "module.json"

    # 1. Get version from module.json
    if not module_json_path.exists():
        print(f"Error: {module_json_path} not found.")
        return

    with open(module_json_path, 'r', encoding='utf-8') as f:
        module_data = json.load(f)
        version = module_data.get("version", "unknown")

    # 2. Prepare zip filename
    zip_filename = f"{source_folder_name}-v{version}.zip"
    zip_path = releases_dir / zip_filename

    print(f"Building release version {version}...")
    print(f"Source: {source_dir}")
    print(f"Destination: {zip_path}")

    # 3. Create the zip file
    ignored_folders = {'backups', 'tools'}
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source_dir):
            # Extract relative path to filter
            rel_path = Path(root).relative_to(source_dir)
            
            # Filter out ignored folders
            # dirs[:] modifies the dirs list in-place so os.walk skips them
            dirs[:] = [d for d in dirs if d not in ignored_folders]
            
            for file in files:
                file_path = Path(root) / file
                # The path inside the zip should be relative to the source_dir
                # But typically for Foundry modules, the zip contains a folder name (optional)
                # or just the contents. If the user wants to zip "the folder", 
                # usually it means the contents of the folder should be at the root of the zip, 
                # OR the folder itself should be the root.
                # Given it's a "package", usually we zip the *contents* so it extracts into the current dir,
                # OR include the folder name if it's meant to be dropped into 'modules/'.
                # Let's include the folder name to be safe, as it's standard for release zips.
                archive_name = os.path.join(source_folder_name, rel_path, file)
                zipf.write(file_path, archive_name)

    print(f"Successfully created: {zip_path}")

if __name__ == "__main__":
    build_release()
