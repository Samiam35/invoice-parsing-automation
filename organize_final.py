import os
import shutil

# Set the folder to organize
folder_path = r"C:\Users\pc\Desktop\file_organizer"
backup_folder = os.path.join(folder_path, "Undo_Backup")

def backup_folder_state():
    if os.path.exists(backup_folder):
        print("🔁 Backup already exists. Skipping backup.")
        return
    print("📦 Creating backup before organizing...")
    shutil.copytree(folder_path, backup_folder, ignore=shutil.ignore_patterns("Undo_Backup", "*.py"))
    print("✅ Backup created at Undo_Backup.")

def undo_changes():
    print("⏪ Undoing changes...")
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        if item != "Undo_Backup":
            if os.path.isdir(item_path):
                shutil.rmtree(item_path)
            else:
                os.remove(item_path)
    # Restore from backup
    for item in os.listdir(backup_folder):
        src = os.path.join(backup_folder, item)
        dst = os.path.join(folder_path, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    # Now remove backup to allow future cycles
    shutil.rmtree(backup_folder)
    print("✅ Undo complete. Backup deleted. Ready to organize again.")

def organize_folder(path):
    print("📁 Organizing folder...")
    for file in os.listdir(path):
        file_path = os.path.join(path, file)
        if os.path.isfile(file_path):
            ext = os.path.splitext(file)[1][1:].lower() or "Others"
            dest_folder = os.path.join(path, ext.capitalize())
            os.makedirs(dest_folder, exist_ok=True)
            shutil.move(file_path, os.path.join(dest_folder, file))
    print("✅ Organization complete.")

# MAIN
if os.path.exists(backup_folder):
    undo_changes()
else:
    backup_folder_state()
    organize_folder(folder_path)