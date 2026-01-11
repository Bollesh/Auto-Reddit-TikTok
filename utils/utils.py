import os

def clear_folder(folder_path, extension=None):
    head_directory_path = "/mnt/1670554E70553629/Python-Comding/auto reddit/"
    path = os.path.join(head_directory_path, folder_path)
    for filename in os.listdir(path):
        file_path = os.path.join(path, filename)
        try:
            # if os.path.isfile(file_path) or os.path.islink(file_path):
            if not extension:
                os.unlink(file_path) # Deletes files and symlinks 
            else:
                if filename.endswith(extension):
                    os.unlink(file_path)
        except Exception as e:
            print(f'Failed to delete {file_path}. Reason: {e}')