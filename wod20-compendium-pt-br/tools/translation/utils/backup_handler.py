import os
import zipfile
from datetime import datetime

def create_backup(source_dir, backup_dir):
    """
    Creates a compressed backup of the source_dir in backup_dir.
    The filename includes the current date and time.
    """
    if not os.path.exists(source_dir):
        print(f"Aviso: Diretório de origem para backup não encontrado: {source_dir}")
        return False

    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir, exist_ok=True)

    # Generate filename: packs_backup_YYYYMMDD_HHMMSS.zip
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"packs_backup_{timestamp}.zip"
    backup_path = os.path.join(backup_dir, backup_filename)

    try:
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(source_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, source_dir)
                    zipf.write(file_path, arcname)
        
        print(f"[BACKUP] Backup criado com sucesso: {backup_filename}")
        return True
    except Exception as e:
        print(f"[ERRO] Falha ao criar backup: {e}")
        return False
