import gi, sys, os, subprocess
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Xdp', '1.0')
gi.require_version('XdpGtk4', '1.0')
from gi.repository import Gtk, Adw, Gio, GLib, Pango, Xdp, XdpGtk4
from savedesktop.globals import *
from savedesktop.gui.portal_dialog import open_portal_dialog

# dialog for showing custom dirs
class CustomDirsDialog(Adw.AlertDialog):
    def __init__(self, parent, items_list=None):
        super().__init__()
        self.parent = parent
        self.items_list = items_list if items_list is not None else []
        self.old_settings = settings["custom-dirs"]

        self.set_heading(_("Custom folders and files"))
        self.set_body(_("Select custom folders and files to include in the configuration archive."))
        self.set_body_use_markup(True)

        # add the Cancel button
        self.add_response('cancel', _("Cancel"))
        self.connect('response', self.apply_settings)

        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        self.set_extra_child(self.box)

        resource = self._get_resource()
        if not resource == []:
            self._activate_folders_list()

        if resource:
            self.load_folders()
        self._show_add_section()

    def _get_resource(self):
        if not "Custom_Dirs" in self.items_list:
            return settings.get_strv("custom-dirs")
        else:
            sorted_dirs = sorted(
                item for item in self.items_list if item.startswith("Custom_Dirs")
            )

            result = [
                curr
                for i, curr in enumerate(sorted_dirs)
                if i == len(sorted_dirs) - 1
                or not sorted_dirs[i + 1].startswith(curr.rstrip("/") + "/")
            ]

            return result

    def _activate_folders_list(self):
        # listbox for showing items
        self.flow_box = Gtk.ListBox.new()
        self.flow_box.set_selection_mode(mode=Gtk.SelectionMode.NONE)
        self.flow_box.add_css_class(css_class='boxed-list')
        self.box.append(self.flow_box)

        self.add_response('ok', _("Apply"))
        self.set_response_appearance('ok', Adw.ResponseAppearance.SUGGESTED)

    def _show_add_section(self):
        self.add_box = Gtk.ListBox.new()
        self.add_box.set_selection_mode(mode=Gtk.SelectionMode.NONE)
        self.add_box.add_css_class(css_class='boxed-list')
        self.box.append(self.add_box)

        self.add_folder_button = Gtk.Button.new_from_icon_name("list-add-symbolic")
        self.add_folder_button.add_css_class("suggested-action")
        self.add_folder_button.add_css_class("circular")
        self.add_folder_button.set_valign(Gtk.Align.CENTER)
        self.add_folder_button.set_halign(Gtk.Align.CENTER)
        self.add_folder_button.connect("clicked", self._show_folders_dialog)

        self.add_folder_row = Adw.ActionRow.new()
        self.add_folder_row.set_title(_("Add folder"))
        self.add_folder_row.set_activatable_widget(self.add_folder_button)
        self.add_folder_row.add_suffix(self.add_folder_button)
        self.add_box.append(self.add_folder_row)

        self.add_file_button = Gtk.Button.new_from_icon_name("list-add-symbolic")
        self.add_file_button.add_css_class("circular")
        self.add_file_button.set_valign(Gtk.Align.CENTER)
        self.add_file_button.set_halign(Gtk.Align.CENTER)
        self.add_file_button.connect("clicked", self._show_files_dialog)

        self.add_file_row = Adw.ActionRow.new()
        self.add_file_row.set_title(_("Add file"))
        self.add_file_row.set_activatable_widget(self.add_file_button)
        self.add_file_row.add_suffix(self.add_file_button)
        self.add_box.append(self.add_file_row)

    def _show_folders_dialog(self, w):
        open_portal_dialog(
            parent_window=self.parent,
            title=_("Choose another folder"),
            on_selected_callback=self._add_new_path,
            flags=Xdp.OpenFileFlags.DIRECTORY
        )

    def _show_files_dialog(self, w):
        open_portal_dialog(
            parent_window=self.parent,
            title=_("Choose another folder"),
            on_selected_callback=self._add_new_path,
            flags=Xdp.OpenFileFlags.NONE
        )

    def _add_new_path(self, folder_path):
        del_button = Gtk.Button.new_from_icon_name("user-trash-symbolic")
        del_button.add_css_class("destructive-action")
        del_button.set_tooltip_text(_("Remove"))
        del_button.set_valign(Gtk.Align.CENTER)
        del_button.connect("clicked", self._remove_folder)

        row = Adw.ActionRow.new()
        row.set_title(folder_path)
        row.set_use_markup(True)
        row.add_suffix(del_button)

        try:
            self.flow_box.append(row)
        except AttributeError:
            self._activate_folders_list()
            self.flow_box.append(row)

    def load_folders(self):
        while child := self.flow_box.get_first_child():
            self.flow_box.remove(child)

        folders = self._get_resource()

        for folder in folders:
            folder = folder.removeprefix("Custom_Dirs")

            del_button = Gtk.Button.new_from_icon_name("user-trash-symbolic")
            del_button.add_css_class("destructive-action")
            del_button.set_tooltip_text(_("Remove"))
            del_button.set_valign(Gtk.Align.CENTER)

            del_button.connect("clicked", self._remove_folder)

            row = Adw.ActionRow.new()
            row.set_title(folder)
            row.set_use_markup(True)
            row.set_title_lines(4)
            row.add_suffix(del_button)

            self.flow_box.append(row)

    def _remove_folder(self, button):
        target = button
        while target is not None and not isinstance(target, Gtk.ListBoxRow):
            target = target.get_parent()

        if target:
            self.flow_box.remove(target)
        else:
            print("Error: Couldn't find the parent's Gtk.ListBoxRow")

    def apply_settings(self, w, response):
        if response == "ok":
            new_list = []

            child = self.flow_box.get_first_child()

            while child is not None:
                if isinstance(child, Adw.ActionRow):
                    raw_title = child.get_title()
                    if raw_title:
                        try:
                            _, _, title, _ = Pango.parse_markup(raw_title, -1, '\0')
                        except GLib.Error:
                            title = raw_title

                        new_list.append(title)

                child = child.get_next_sibling()

            print(f"Saving custom-dirs: {new_list}")

            settings.set_strv("custom-dirs", new_list)

        elif response == "cancel":
            settings.set_strv("custom-dirs", self.old_settings)
