import os
import zipfile

def package_project():
    """Packages all project files, scripts, SQL, and documentation into a portable ZIP archive."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    zip_filename = "school_staff_management_project.zip"
    zip_filepath = os.path.join(current_dir, zip_filename)

    print(f"Packaging project from {current_dir} into {zip_filename}...")

    with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(current_dir):
            for file in files:
                # Exclude existing zips or cache folders to keep archive clean
                if file.endswith('.zip') or file.endswith('.pyc') or '__pycache__' in root:
                    continue
                
                file_path = os.path.join(root, file)
                archive_name = os.path.relpath(file_path, current_dir)
                zipf.write(file_path, archive_name)
                print(f" Added: {archive_name}")

    print(f"\nSuccessfully created portable project ZIP archive:\n{zip_filepath}")

if __name__ == "__main__":
    package_project()
