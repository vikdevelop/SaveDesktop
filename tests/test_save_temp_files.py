"""Regression tests for the temporary files created while saving.

The GTK/GNOME glue is stubbed so the save path can run without a desktop
session.
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"

DE_CONFIG = None
ARCHIVE = None
_SAVED_MODULES = {}


def _install_stubs():
    names = (
        "gi", "gi.repository", "savedesktop", "savedesktop.globals",
        "savedesktop.core", "savedesktop.core.password_store",
        "savedesktop.core.de_config",
    )
    for name in names:
        _SAVED_MODULES[name] = sys.modules.get(name)

    gi = types.ModuleType("gi")
    gi_repo = types.ModuleType("gi.repository")

    class GLib:
        class UserDirectory:
            DIRECTORY_DESKTOP = 0

        @staticmethod
        def get_user_special_dir(_which):
            return tempfile.gettempdir()

    gi_repo.GLib = GLib
    gi.repository = gi_repo
    sys.modules["gi"] = gi
    sys.modules["gi.repository"] = gi_repo

    globals_mod = types.ModuleType("savedesktop.globals")
    globals_mod.home = Path.home()
    globals_mod.environment = None
    globals_mod.settings = {}
    globals_mod.CACHE = tempfile.gettempdir()
    globals_mod.DATA = tempfile.gettempdir()
    savedesktop = types.ModuleType("savedesktop")
    savedesktop.__path__ = [str(SRC)]
    savedesktop.globals = globals_mod
    sys.modules["savedesktop"] = savedesktop
    sys.modules["savedesktop.globals"] = globals_mod

    core = types.ModuleType("savedesktop.core")
    core.__path__ = [str(SRC / "core")]
    password_store = types.ModuleType("savedesktop.core.password_store")
    password_store.PasswordStore = None
    sys.modules["savedesktop.core"] = core
    sys.modules["savedesktop.core.password_store"] = password_store


def _load(name):
    spec = importlib.util.spec_from_file_location(
        f"savedesktop.core.{name}", SRC / "core" / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def setUpModule():
    global DE_CONFIG, ARCHIVE
    _install_stubs()
    DE_CONFIG = _load("de_config")
    ARCHIVE = _load("archive")


def tearDownModule():
    for name, module in _SAVED_MODULES.items():
        if module is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = module


class _TempDirTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="savedesktop-save-test-"))
        self._old_cwd = os.getcwd()
        os.chdir(self.tmp)

    def tearDown(self):
        os.chdir(self._old_cwd)
        shutil.rmtree(self.tmp, ignore_errors=True)


class FlatpakDataTarTest(_TempDirTest):
    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.app = self.home / ".var" / "app" / "org.example.App"
        self.app.mkdir(parents=True)
        (self.app / "data").write_text("data" * 1000)
        os.mkdir("Flatpak_Apps")
        patches = (
            mock.patch.object(DE_CONFIG, "home", self.home),
            mock.patch.object(DE_CONFIG, "settings", {"disabled-flatpak-apps-data": []}),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    @unittest.skipUnless(os.path.exists("/dev/full"), "needs /dev/full")
    def test_full_disk_fails_the_save(self):
        os.symlink("/dev/full", "Flatpak_Apps/flatpak-apps-data.tgz")

        with self.assertRaises(OSError):
            DE_CONFIG.save_flatpak_data()

    @unittest.skipIf(
        not hasattr(os, "geteuid") or os.geteuid() == 0,
        "root can read mode-0 files",
    )
    def test_unreadable_file_does_not_fail_the_save(self):
        (self.app / "locked").write_text("busy")
        os.chmod(self.app / "locked", 0)

        DE_CONFIG.save_flatpak_data()

        listing = subprocess.run(
            ["tar", "-tzf", "Flatpak_Apps/flatpak-apps-data.tgz"],
            capture_output=True, text=True, check=True,
        ).stdout
        self.assertIn("app/org.example.App/data", listing)

    def test_data_is_saved_without_the_installed_apps_list(self):
        # create_flatpak_list() does not run when only the app data is saved
        os.rmdir("Flatpak_Apps")

        DE_CONFIG.save_flatpak_data()

        self.assertTrue(os.path.getsize("Flatpak_Apps/flatpak-apps-data.tgz"))

    def test_missing_flatpak_data_dir_is_skipped(self):
        shutil.rmtree(self.home / ".var")

        with mock.patch.object(DE_CONFIG.subprocess, "run") as run:
            DE_CONFIG.save_flatpak_data()

        run.assert_not_called()


class WorkspaceCleanupTest(_TempDirTest):
    def setUp(self):
        super().setUp()
        self.workspace = self.tmp / "workspace"
        patches = (
            mock.patch.object(ARCHIVE, "CACHE", str(self.tmp)),
            mock.patch.object(ARCHIVE, "TEMP_CACHE", str(self.workspace)),
            mock.patch.object(ARCHIVE, "temp_file", str(self.tmp / "temp_file")),
            mock.patch.object(ARCHIVE, "settings", {"enable-encryption": False}),
            mock.patch.object(ARCHIVE, "Save", self._fake_save),
            mock.patch.object(ARCHIVE.subprocess, "run", self._fake_7z),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.returncode = 0

    def _fake_save(self):
        self.save_dir = Path.cwd()
        os.mkdir("Flatpak_Apps")
        Path("Flatpak_Apps/flatpak-apps-data.tgz").write_text("data")

    def _fake_7z(self, cmd, **kwargs):
        (Path(kwargs.get("cwd", ".")) / "cfg.sdar").write_text("archive")
        return subprocess.CompletedProcess(cmd, self.returncode, "", "")

    def test_workspace_is_removed_after_saving(self):
        ARCHIVE.Create(str(self.tmp / "backup.sdar"))

        self.assertEqual((self.tmp / "backup.sdar").read_text(), "archive")
        self.assertFalse(self.save_dir.exists())

    def test_workspace_is_removed_when_7z_fails(self):
        self.returncode = 2

        with self.assertRaises(OSError):
            ARCHIVE.Create(str(self.tmp / "backup.sdar"))

        self.assertFalse((self.tmp / "backup.sdar").exists())
        self.assertFalse(self.save_dir.exists())

    def test_save_preserves_pending_flatpak_restore(self):
        # The installer reads these files on the next login.
        data = self.workspace / "Flatpak_Apps/flatpak-apps-data.tgz"
        installer = self.workspace / "flatpaks_installer.py"
        prefs = self.workspace / "flatpak-prefs.json"

        for status in (0, 2):
            with self.subTest(status=status):
                data.parent.mkdir(parents=True, exist_ok=True)
                data.write_bytes(b"pending restore")
                installer.write_text("installer")
                prefs.write_text("{}")
                self.returncode = status
                output = self.tmp / f"backup-{status}.sdar"
                if status:
                    with self.assertRaises(OSError):
                        ARCHIVE.Create(str(output))
                else:
                    ARCHIVE.Create(str(output))

                self.assertFalse(self.save_dir.exists())
                self.assertEqual(data.read_bytes(), b"pending restore")
                self.assertEqual(installer.read_text(), "installer")
                self.assertEqual(prefs.read_text(), "{}")

    def test_cleanup_when_collecting_files_fails(self):
        def fail_after_writing_data():
            self._fake_save()
            raise OSError("tar failed")

        with mock.patch.object(ARCHIVE, "Save", fail_after_writing_data):
            with self.assertRaisesRegex(OSError, "tar failed"):
                ARCHIVE.Create(str(self.tmp / "backup.sdar"))

        self.assertEqual(Path.cwd(), self.tmp)
        self.assertFalse(self.save_dir.exists())

    def test_relative_archive_is_saved_outside_the_temporary_directory(self):
        ARCHIVE.Create("backup.sdar")
        self.assertEqual((self.tmp / "backup.sdar").read_text(), "archive")
        self.assertFalse(self.save_dir.exists())

    def test_folder_cannot_replace_the_pending_import(self):
        self.workspace.mkdir()
        installer = self.workspace / "flatpaks_installer.py"
        installer.write_text("installer")
        with self.assertRaises(OSError):
            ARCHIVE.Create(str(self.workspace))

        self.assertEqual(installer.read_text(), "installer")
        self.assertFalse(self.save_dir.exists())

    def test_folder_mode_keeps_the_saved_files(self):
        ARCHIVE.Create("Configuration")

        saved = self.tmp / "Configuration" / "Flatpak_Apps/flatpak-apps-data.tgz"
        self.assertEqual(saved.read_text(), "data")
        self.assertFalse(self.save_dir.exists())


if __name__ == "__main__":
    unittest.main()
