import os, shutil, subprocess, json, glob, re
from gi.repository import GLib
from savedesktop.globals import *
from pathlib import Path
from datetime import date

# ------------------------
# KDE Plasma dirs
# ------------------------

# Directories for KDE Plasma DE
KDE_DIRS_SAVE = [
    (f"{home}/.config/plasmarc", "xdg-config/plasmarc"),
    (f"{home}/.config/plasmashellrc", "xdg-config/plasmashellrc"),
    (f"{home}/.config/plasma-org.kde.plasma.desktop-appletsrc", "xdg-config/plasma-org.kde.plasma.desktop-appletsrc"),
    (f"{home}/.config/dolphinrc", "xdg-config/dolphinrc"),
    (f"{home}/.config/gtkrc", "xdg-config/gtkrc"),
    (f"{home}/.config/Kvantum", "xdg-config/Kvantum"),
    (f"{home}/.config/latte", "xdg-config/latte"),
    (f"{home}/.local/share/dolphin", "xdg-data/dolphin"),
    (f"{home}/.local/share/sddm", "xdg-data/sddm"),
    (f"{home}/.local/share/aurorae", "xdg-data/aurorae"),
    (f"{home}/.local/share/plasma-systemmonitor", "xdg-data/plasma-systemmonitor"),
    (f"{home}/.local/share/color-schemes", "xdg-data/color-schemes"),
]

KDE_DIRS_IMPORT = [
    ("xdg-config", f"{home}/.config"),
    ("xdg-data", f"{home}/.local/share"),
]


# ------------------------
# Helpers
# ------------------------

def safe_copy(src: str, dst: str):
    if os.path.isfile(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            shutil.copy2(src, dst)
            print(f"[OK] Copied file: {src} → {dst}")
        except Exception as e:
            print(f"[ERR] File copy failed {src} → {dst}: {e}")
    else:
        print(f"[SKIP] File not found: {src}")

def safe_copytree(src: str, dst: str):
    if os.path.isdir(src):
        try:
            shutil.copytree(src, dst, dirs_exist_ok=True, symlinks=True)
            print(f"[OK] Copied dir: {src} → {dst}")
        except Exception as e:
            print(f"[ERR] Dir copy failed {src} → {dst}: {e}")
    else:
        print(f"[SKIP] Directory not found: {src}")

def is_drive_mounted(target_path: Path) -> bool:
    # It traverses the path from the destination toward the root (‘/’)
    for parent in [target_path, *target_path.parents]:
        # If it encounters a mount point other than the root directory '/'
        if parent.is_mount() and parent != Path("/"):
            return True

    # If the path leads to /mnt, /media, etc., but no subdirectory is a mount point,
    # it means the disk is disconnected!
    mount_roots = ("/mnt", "/var/mnt", "/media", "/run/media")
    if str(target_path).startswith(mount_roots):
        return False

    # Returns True for standard paths on the system disk (e.g., /home/user)
    return True

# ------------------------
# Special handlers
# ------------------------

def save_icons():
    xdg_path = f"{home}/.local/share"
    legacy_path = f"{home}"

    if os.path.isdir(f"{xdg_path}/icons"):
        subprocess.run(["tar", "-czf", "General/icon-themes.tgz", "-C", xdg_path, "icons"])

    if os.path.isdir(f"{legacy_path}/.icons"):
        subprocess.run(["tar", "-czf", "General/icon-themes-legacy.tgz", "-C", legacy_path, ".icons"])

    print("[OK] Saving icons")

def import_icons():
    if os.path.exists("General"):
        if os.path.exists("General/icon-themes.tgz"):
            subprocess.run(["tar", "-xzf", "General/icon-themes.tgz", "-C", f"{home}/.local/share"])

        if os.path.exists("General/icon-themes-legacy.tgz"):
            subprocess.run(["tar", "-xzf", "General/icon-themes-legacy.tgz", "-C", home])

        print("[OK] Importing icons")
    else:
        if os.path.exists("icon-themes.tgz"):
            subprocess.run(["tar", "-xzf", "icon-themes.tgz", "-C", f"{home}/.local/share"])

        if os.path.exists("icon-themes-legacy.tgz"):
            subprocess.run(["tar", "-xzf", "icon-themes-legacy.tgz", "-C", home])

        print("[OK] Importing icons")

def save_flatpak_data():
    if not os.path.isdir(f"{home}/.var/app"):
        print(f"[SKIP] Directory not found: {home}/.var/app")
        return

    blacklist = settings["disabled-flatpak-apps-data"]
    os.makedirs("Flatpak_Apps", exist_ok=True)

    # Unreadable files are skipped with a warning instead of failing the archive
    cmd = ["tar", "--ignore-failed-read", "-czf", "Flatpak_Apps/flatpak-apps-data.tgz", "--exclude=*/cache"]

    for app in blacklist:
        cmd.append(f"--exclude={app}")

    cmd.extend(["-C", f"{home}/.var", "app"])

    proc = subprocess.run(cmd)

    # Exit code 1 means a file changed while being read, e.g. by a running app
    if proc.returncode not in (0, 1):
        raise OSError(f"tar failed with exit code {proc.returncode} while saving Flatpak app data")

    print("[OK] Saving Flatpak app data")

def export_flatpaks(path, output_file, install_type):
    if os.path.exists(path):
        apps = [d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))]
        with open(output_file, 'w') as f:
            for app in apps:
                if not app in settings["disabled-flatpak-apps-data"]:
                    f.write(f"flatpak install --{install_type} {app} -y\n")

def create_flatpak_list():
    os.makedirs("Flatpak_Apps", exist_ok=True)
    export_flatpaks('/var/lib/flatpak/app/', 'Flatpak_Apps/installed_flatpaks.sh', 'system')
    export_flatpaks(f'{home}/.local/share/flatpak/app', 'Flatpak_Apps/installed_user_flatpaks.sh', 'user')
    print("[OK] Saving Flatpak app list")

def create_flatpak_autostart():
    # Without this, cp creates the workspace path as a file when it is missing
    os.makedirs(f"{CACHE}/workspace", exist_ok=True)
    os.system(f"cp /app/share/savedesktop/savedesktop/core/flatpaks_installer.py {CACHE}/workspace")

    # Create a JSON file with the user's preferences for Flatpak apps
    with open(f"{CACHE}/workspace/flatpak-prefs.json", "w") as fl:
        json.dump({"keep-flatpaks": settings["keep-flatpaks"], "disabled-flatpaks": settings["disabled-flatpak-apps-data"], "install-flatpaks": settings["save-installed-flatpaks"], "copy-data": settings["save-flatpak-data"]}, fl)

    # Create an autostart file for post-login Flatpak installation
    os.makedirs(f"{home}/.config/autostart", exist_ok=True)
    if not os.path.exists(f"{DATA}/savedesktop-synchronization.sh"):
        with open(f"{home}/.config/autostart/io.github.vikdevelop.SaveDesktop.Flatpak.desktop", "w") as f:
            f.write(
                "[Desktop Entry]\n"
                "Name=SaveDesktop (Flatpak Apps installer)\n"
                "Type=Application\n"
                f"Exec=sh -c \"flatpak run io.github.vikdevelop.SaveDesktop --show-flatpaks-installer & python3 -u {CACHE}/workspace/flatpaks_installer.py > {CACHE}/workspace/log.pipe 2>&1\""
            )

    print("[OK] Created Flatpak autostart")

def save_bookmarks():
    safe_copytree(f"{home}/.config/gtk-4.0", "General/gtk-4.0")
    if settings["save-bookmarks"]:
        safe_copy(f"{home}/.config/gtk-3.0/bookmarks", "General/gtk-3.0/bookmarks")

def import_bookmarks():
    if os.path.exists("General"):
        safe_copytree("General/gtk-4.0", f"{home}/.config/gtk-4.0", )
        if settings["save-bookmarks"]:
            safe_copy("General/gtk-3.0/bookmarks", f"{home}/.config/gtk-3.0/bookmarks")
    else:
        safe_copytree("gtk-4.0", f"{home}/.config/gtk-4.0", )
        if settings["save-bookmarks"]:
            safe_copy("gtk-3.0/bookmarks", f"{home}/.config/gtk-3.0/bookmarks")

# ------------------------
# Desktop folder
# ------------------------

desktop_dir = Path(GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DESKTOP))

def save_desktop_folder():
    subprocess.run([
        "tar", "-czf", "General/desktop-folder.tgz",
        "-C", str(desktop_dir.parent),
        desktop_dir.name
    ])

    safe_copytree(f"{home}/.local/share/gvfs-metadata", "General/gvfs-metadata")
    print("[OK] Saving Desktop folder")

def import_desktop_folder():
    if os.path.exists("General"):
        subprocess.run([
            "tar", "-xzf", "General/desktop-folder.tgz",
            "-C", str(desktop_dir.parent)
        ])
        safe_copytree("General/gvfs-metadata", f"{home}/.local/share/gvfs-metadata")
        print("[OK] Restored Desktop folder")
    else:
        subprocess.run([
            "tar", "-xzf", "desktop-folder.tgz",
            "-C", str(desktop_dir.parent)
        ])
        safe_copytree("gvfs-metadata", f"{home}/.local/share/gvfs-metadata")
        print("[OK] Restored Desktop folder")

# Disable importing directories to the ~/.config directory, if the value from GSettings is FALSE
def disable_config_dirs():
    if environment and "dirs" in environment:
        environment["dirs"] = [
            ent for ent in environment["dirs"]
            if ".config/" not in ent[0]
        ]

def remove_kde_config_dir():
    if not settings["save-system-settings"]:
        if os.path.exists("DE/xdg-config"):
            shutil.rmtree("DE/xdg-config")

# ------------------------
# GENERAL ITEMS (DATA MODEL)
# ------------------------

GENERAL_ITEMS = {

    "fonts": {
        "key": "save-fonts",
        "dirs": [
            (f"{home}/.fonts", ".fonts"),
            (f"{home}/.local/share/fonts", "fonts"),
        ],
    },

    "themes": {
        "key": "save-themes",
        "dirs": [
            (f"{home}/.themes", ".themes"),
            (f"{home}/.local/share/themes", "themes"),
        ],
    },

    "backgrounds": {
        "key": "save-backgrounds",
        "dirs": [
            (f"{home}/.local/share/backgrounds", "backgrounds"),
            (f"{home}/.local/share/wallpapers", "wallpapers"),
        ],
    },

    "extensions": {
        "key": "save-extensions",
        "dirs": [
            (f"{home}/.local/share/gnome-shell", "gnome-shell"),
            (f"{home}/.local/share/cinnamon", "cinnamon"),
            (f"{home}/.local/share/plasma", "plasma"),
        ],
    },

}

# ------------------------
# SPECIAL ITEMS (CUSTOM LOGIC)
# ------------------------

SPECIAL_ITEMS = {

    "icons": {
        "key": "save-icons",
        "save": save_icons,
        "import": import_icons,
    },

    "bookmarks": {
        "key": "save-bookmarks",
        "save": save_bookmarks,
        "import": import_bookmarks,
    },

    "flatpaks": {
        "key": "save-installed-flatpaks",
        "save": create_flatpak_list,
        "import": create_flatpak_autostart,
    },

    "flatpak-data": {
        "key": "save-flatpak-data",
        "save": save_flatpak_data,
        "import": create_flatpak_autostart,
    },

    "desktop": {
        "key": "save-desktop-folder",
        "save": save_desktop_folder,
        "import": import_desktop_folder,
    },

}

# ------------------------
# Save pipeline
# ------------------------

class Save:

    def __init__(self):
        os.makedirs("General", exist_ok=True)
        os.makedirs("DE", exist_ok=True)

        # General dirs
        for item in GENERAL_ITEMS.values():
            if settings[item["key"]]:
                for src, dst in item["dirs"]:
                    safe_copytree(src, os.path.join("General", dst))

        # Special handlers
        for item in SPECIAL_ITEMS.values():
            if settings[item["key"]]:
                item["save"]()

        # Custom dirs
        if settings["enable-custom-dirs"]:
            base_dst = Path("Custom_Dirs")
            base_dst.mkdir(parents=True, exist_ok=True)

            for item in settings["custom-dirs"]:
                # .resolve() converts any relative path to an absolute one
                abs_path = Path(item).resolve()

                # Removes the leading ‘/’, resulting in a relative path
                rel_path = abs_path.relative_to(abs_path.anchor)

                # Now the paths will be combined correctly: Custom_Dirs/path/to/file1
                dst = base_dst / rel_path

                if abs_path.is_dir():
                    safe_copytree(str(abs_path), str(dst))
                elif abs_path.is_file():
                    safe_copy(str(abs_path), str(dst))
                else:
                    print(f"[SKIP] Path not found: {abs_path}")

        # DE configuration
        if environment:
            disable_config_dirs()
            if environment["de_name"] == "KDE Plasma":
                print("Saving KDE Plasma configuration...")
                os.makedirs("DE/xdg-config", exist_ok=True)
                os.makedirs("DE/xdg-data", exist_ok=True)
                self.save_kde_config_data_dirs()
                for src, dst in KDE_DIRS_SAVE:
                    if os.path.isfile(src):
                        safe_copy(src, os.path.join("DE", dst))
                    else:
                        safe_copytree(src, os.path.join("DE", dst))
                remove_kde_config_dir()
            else:
                print(f"Saving environment-specific config for: {environment['de_name']}")
                for src, dst in environment["dirs"]:
                    safe_copytree(src, os.path.join("DE", dst))
        else:
            print(f"[WARN] Unknown DE: {environment_key}")

        self.save_dconf()

    def save_dconf(self):
        if settings["save-system-settings"]:
            with open("./General/dconf-settings.ini", "w") as f:
                subprocess.run(["dconf", "dump", "/"], stdout=f, check=True)
            print("[OK] Saved system settings")

    def save_kde_config_data_dirs(self):
        # Target dirs
        target_base_dir = "./DE"
        mapping = [
            (f"{home}/.config", Path(target_base_dir) / "xdg-config"),
            (f"{home}/.local/share", Path(target_base_dir) / "xdg-data"),
        ]

        for src_dir, dst_path in mapping:
            # Creating destination dir
            dst_path.mkdir(parents=True, exist_ok=True)

            # Find folders begining with 'k' or 'K'
            for path_str in glob.glob(f"{src_dir}/[kK]*"):
                src_path = Path(path_str)

                # Ignore kdeconnect
                if src_path.name.lower() == "kdeconnect":
                    continue

                target = dst_path / src_path.name

                # Copying folders and files
                if src_path.is_dir():
                    if target.exists():
                        shutil.rmtree(target)
                    safe_copytree(str(src_path), str(target))
                else:
                    safe_copy(str(src_path), str(target))

# ------------------------
# Import pipeline
# ------------------------

class Import:

    def __init__(self):
        # General dirs (reverse copy)
        for item in GENERAL_ITEMS.values():
            if settings[item["key"]]:
                for src, dst in item["dirs"]:
                    if os.path.exists("General"):
                        safe_copytree(os.path.join("General", dst), src)
                    else:
                        safe_copytree(dst, src)

        # Special handlers
        for item in SPECIAL_ITEMS.values():
            if settings[item["key"]]:
                item["import"]()

        # Custom dirs
        if settings["enable-custom-dirs"]:

            base_src = Path("Custom_Dirs")

            if settings["custom-dirs"]:
                folders_list = settings["custom-dirs"]
            else:
                folders_list = [item.name for item in base_src.iterdir() if item.is_dir()]

            for item in folders_list:
                old_dst = Path(item)
                dst = Path(re.sub(r"^(/var)?/home/[^/]+", str(home), str(old_dst)))

                old_rel_path = old_dst.relative_to(old_dst.anchor)
                old_src = base_src / old_rel_path

                rel_path = dst.relative_to(dst.anchor)
                src = base_src / rel_path

                # Rename the path with old username to the path with new username
                shutil.move(old_src, src)

                if src.exists():
                    try:
                        if not is_drive_mounted(dst):
                            raise OSError(f"A destination drive {dst} is not mounted!")

                        if src.is_dir():
                            safe_copytree(str(src), str(dst))
                        else:
                            safe_copy(str(src), str(dst))
                    except Exception as e:
                        print(f"[ERR] Restore failed for {src}: {e}")
                        self._create_rec_dir()

                        rec_dst = Path(self.rec_dir) / rel_path

                        if src.is_dir():
                            safe_copytree(str(src), str(rec_dst))
                        else:
                            safe_copy(str(src), str(rec_dst))
                        print(f"[WARN] The {src} custom item was saved in: {self.rec_dir}")
                else:
                    # The backup source does not exist at all (e.g., the user changed the configuration)
                    print(f"[SKIP] Backup source not found: {src}")

        # DE configuration
        if environment:
            disable_config_dirs() # Only if the "save-system-value" from GSettings is FALSE
            if environment["de_name"] == "KDE Plasma":
                print("Importing KDE Plasma configuration...")
                remove_kde_config_dir()
                for src, dst in KDE_DIRS_IMPORT:
                    if os.path.exists("DE"):
                        safe_copytree(os.path.join("DE", src), dst)
                    else:
                        safe_copytree(src, dst)
            else:
                print(f"Importing environment-specific config for: {environment['de_name']}")
                for src, dst in environment["dirs"]:
                    if os.path.exists("DE"):
                        safe_copytree(os.path.join("DE", dst), src)
                    else:
                        safe_copytree(dst, src)
        else:
            print(f"[WARN] Unknown DE: {environment_key}")

        self.import_dconf()

    def _create_rec_dir(self):
        base = Path(download_dir) / f"SaveDesktop/Recovered_Custom_Dirs_{date.today()}"
        self.rec_dir = base
        i = 1
        while self.rec_dir.exists():
            self.rec_dir = Path(f"{base}_{i:02d}")
            i += 1

        self.rec_dir.mkdir(parents=True, exist_ok=True)

    def import_dconf(self):
        if settings["save-system-settings"]:
            path = (
                "./General/dconf-settings.ini"
                if os.path.exists("General")
                else "./dconf-settings.ini"
            )

            if os.path.exists(path):
                env = os.environ.copy()

                if not flatpak:
                    with open("temporary-profile", "w") as profile:
                        profile.write("user-db:user\n")
                    env["DCONF_PROFILE"] = os.path.abspath("temporary-profile")

                with open(path, "rb") as source:
                    subprocess.run(
                        ["dconf", "load", "/"],
                        stdin=source,
                        env=env,
                        check=True
                    )

            print("[OK] Imported system settings")
