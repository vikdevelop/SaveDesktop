import os, sys, shutil, subprocess, argparse, re, tempfile
from savedesktop.globals import *
from savedesktop.core.password_store import PasswordStore
from savedesktop.core.de_config import Save, Import

TEMP_CACHE = f"{CACHE}/workspace"
temp_file = f"{CACHE}/temp_file"

# Prepare the workspace for importing
def cleanup_cache_dir():
    print("Cleaning up the cache directory")
    # The workspace path can be left behind as a file or a symlink instead of a
    # directory, and shutil.rmtree is not able to remove either of them
    if os.path.islink(TEMP_CACHE) or os.path.isfile(TEMP_CACHE):
        os.remove(TEMP_CACHE)
    else:
        try:
            shutil.rmtree(TEMP_CACHE)
        except FileNotFoundError:
            pass
    os.makedirs(TEMP_CACHE, exist_ok=True)
    os.chdir(TEMP_CACHE)

# Get password entered in the "Create a new password" dialog from the temporary file
def get_password():
    if os.path.exists(temp_file):
        with open(temp_file) as tmp:
            return tmp.read().strip()
    elif os.path.exists(f"{DATA}/password"):
        p = PasswordStore()
        return p.password

# Remove above temporary file
def remove_temp_file():
    if os.path.exists(temp_file):
        os.remove(temp_file)

password = get_password()

def verify_archive_password(file_path: str, password: str) -> None:
    if not password:
        return

    # 1. We'll determine the path to the first truly encrypted file (Encrypted = +)
    list_res = subprocess.run(
        ['7z', 'l', '-slt', '-p', file_path],
        capture_output=True, text=True, errors="replace"
    )

    # If the archive's header (file names) is also encrypted, we can tell right away here
    if "Wrong password" in list_res.stderr or "Can't open encrypted archive" in list_res.stderr:
        # Let's try to open the header with the specified password
        header_test = subprocess.run(
            ['7z', 'l', f'-p{password}', file_path],
            capture_output=True, text=True, errors="replace"
        )
        if header_test.returncode != 0:
            raise ValueError("Wrong password")
        return

    first_encrypted_file = None
    current_path = None
    for line in list_res.stdout.splitlines():
        if line.startswith("Path = "):
            current_path = line[7:]
        elif line == "Encrypted = +" and current_path:
            first_encrypted_file = current_path
            break

    # If there are no password-protected files in the archive, there is nothing to verify
    if not first_encrypted_file:
        return

    # 2. We will test ONLY this one specific encrypted file
    test_res = subprocess.run(
        ['7z', 't', f'-p{password}', file_path, first_encrypted_file],
        capture_output=True, text=True, errors="replace"
    )

    if test_res.returncode != 0:
        first_error = next((l for l in test_res.stderr.splitlines() if "Wrong password" in l), None)
        raise ValueError(first_error or "Wrong password")

class Create:
    def __init__(self, dir_path):
        self.path_with_filename = dir_path
        print(f"Output path: {self.path_with_filename}")
        self.start_saving()

    def start_saving(self):
        # The Flatpak installer may still need the import workspace at login.
        # Only remove files created by this save.
        previous_dir = os.getcwd()
        with tempfile.TemporaryDirectory(dir=CACHE, prefix="save-") as save_dir:
            try:
                os.chdir(save_dir)
                Save() # de_config.py
            finally:
                os.chdir(previous_dir)

            # Resolve relative output paths from the caller's directory.
            if self.path_with_filename.endswith(".sdar"):
                self._create_archive(save_dir)
            else:
                print("Moving the configuration to the user-defined directory")
                self._copy_config_to_folder(save_dir)

        print("Configuration saved successfully.")
        remove_temp_file()

    # Copy the configuration folder to the user-defined directory
    def _copy_config_to_folder(self, save_dir):
        if os.path.exists(self.path_with_filename):
            # Never replace the caller's directory or a pending import.
            target = os.path.realpath(self.path_with_filename)
            workspace = os.path.realpath(TEMP_CACHE)
            if (os.path.commonpath([target, os.getcwd()]) == target or
                    os.path.commonpath([target, workspace]) in (target, workspace)):
                raise OSError("Cannot replace the working directory or import workspace")
            shutil.rmtree(self.path_with_filename)

        shutil.move(save_dir, self.path_with_filename)

    # Create a new ZIP archive with 7-Zip
    def _create_archive(self, save_dir):
        cmd = ['7z', 'a', '-snL', '-mx=3', '-x!*.zip', '-x!saving_status']

        if settings["enable-encryption"] or os.path.exists(f"{CACHE}/pb"):
            if password:
                cmd.append("-tzip")
                cmd.append("-mem=AES256")
                cmd.append(f"-p{password}")

        cmd.extend(['cfg.sdar', '.'])

        proc = subprocess.run(cmd, cwd=save_dir, capture_output=True, text=True)
        print(proc.stdout)

        if proc.returncode not in (0, 1):
            # 0 = everything is OK, 1 = warning (e.g. file not found)
            raise OSError(f"7z failed: {proc.stderr}")
        else:
            print("7z finished with warnings:", proc.stderr)

        print("Moving the configuration archive to the user-defined directory")
        shutil.copyfile(os.path.join(save_dir, 'cfg.sdar'), self.path_with_filename)

class Unpack:
    def __init__(self, dir_path):
        self.path_with_filename = dir_path
        print(f"Input path: {self.path_with_filename}")
        self.start_importing()

    def start_importing(self):
        cleanup_cache_dir()
        self._check_config_type()
        
        if os.path.exists("dconf-settings.ini"):
            self._sanitize_dconf_dump(path="dconf-settings.ini")

        self._replace_home_in_files(".", home)

        Import() # de_config.py

        print("Configuration imported successfully.")
        remove_temp_file()

    # Check, if the input is archive or folder
    def _check_config_type(self):
        # Check, if the input is folder or not
        if self.path_with_filename.endswith((".sdar", ".sd.zip")):
            self._unpack_zip_archive()
        elif self.path_with_filename.endswith(".sd.tar.gz"):
            self._unpack_tar_archive()
        else:
            self._copy_folder_to_cache()

    # Remove the org/gnome/portal/filechooser string from the dconf-settings.ini file
    def _sanitize_dconf_dump(self, path):
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        sanitized = []
        skip_block = False

        for line in lines:
            # Start of problematic schema
            if line.startswith("[org/gnome/portal/filechooser"):
                skip_block = True
                continue

            # End of schema block
            if skip_block and line.startswith("["):
                skip_block = False

            if not skip_block:
                sanitized.append(line)

        if sanitized != lines:
            with open(path, "w", encoding="utf-8") as f:
                f.writelines(sanitized)

            print("Removed org/gnome/portal/filechooser from dconf-settings.ini")
            
    # Replace original /home/$USER path with actual path in the dconf-settings.ini file and other XML files
    def _replace_home_in_files(self, root, home, patterns=(".xml", ".ini")):
        # Define a regular expression as binary (prefix "b")
        regex = re.compile(br"""(?:/var)?/home/[^/\s'"\\<>]+(?=/|['"<>\s]|$)""")
        # Convert the target path to bytes in UTF-8 encoding (which is the most common encoding for paths)
        home_bytes = str(home).encode("utf-8")

        for dirpath, _, filenames in os.walk(root):
            for filename in filenames:
                if filename.endswith(patterns):
                    path = os.path.join(dirpath, filename)

                    # Read in binary ("rb")—encoding is ignored, and no error occurs
                    with open(path, "rb") as f:
                        text_bytes = f.read()

                    new_bytes = regex.sub(lambda _: home_bytes, text_bytes)

                    if new_bytes != text_bytes:
                        # Write in binary ("wb")— preserve the original structure
                        with open(path, "wb") as f:
                            f.write(new_bytes)
                        print(f"Updated /home/$USER path in: {path}")


    # Copy the user-defined folder to the cache directory
    def _copy_folder_to_cache(self):
        print("Copying a folder with the configuration to the cache directory")
        shutil.copytree(self.path_with_filename, TEMP_CACHE, dirs_exist_ok=True, ignore_dangling_symlinks=True)

    # Unpack the ZIP archive with 7-Zip
    def _unpack_zip_archive(self):
        if password:
            # Check, if the password for archive is correct or not
            try:
                verify_archive_password(self.path_with_filename, password)
            except ValueError as e:
                self.__handle_sync_error()
                first_error = e
                raise ValueError(first_error or "Wrong password")
            print("Checking password is completed.")

        cmd = ['7z', 'x', '-y', '-snL']

        if password:
            cmd.append(f'-p{password}')

        cmd.extend([
            self.path_with_filename,
            f'-o{TEMP_CACHE}'
        ])

        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )

        if proc.returncode >= 7:
            raise OSError(proc.stderr)

    def __handle_sync_error(self):
        # If 7-Zip returns an error regarding an incorrect password and the {CACHE}/sync file
        # is available, the {DATA}/password and {CACHE}/temp_file files will be deleted
        # because them contain the incorrect password for the archive.
        if os.path.exists(f"{CACHE}/sync"):
            os.remove(f"{CACHE}/sync")
            if os.path.exists(f"{DATA}/password"):
                os.remove(f"{DATA}/password")
            subprocess.run(["notify-send", "An error occured", "Password is not enterred, or it's incorrect. Unable to continue."])

        remove_temp_file()

    # Unpack a legacy archive with Tarball (for backward compatibility)
    def _unpack_tar_archive(self):
        cmd = subprocess.run(["tar", "-xzf", self.path_with_filename, "-C", f"{TEMP_CACHE}"], capture_output=True, text=True, check=True)
        print(cmd.stdout)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-c", "--create", help="Create archive", type=str)
    parser.add_argument("-u", "--unpack", help="Unpack archive", type=str)
    args = parser.parse_args()

    if args.create:
        dir_path = args.create
        Create(dir_path)
    elif args.unpack:
        dir_path = args.unpack
        Unpack(dir_path)
    else:
        pass
