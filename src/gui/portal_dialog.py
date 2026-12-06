import gi
gi.require_version('Xdp', '1.0')
gi.require_version('XdpGtk4', '1.0')
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gio, GLib, Gtk, Adw, Xdp, XdpGtk4

# Reuse a single global portal instance across the entire application
_portal = Xdp.Portal()

def open_portal_dialog(
    parent_window: Adw.ApplicationWindow | None,
    title: str,
    on_selected_callback: callable,
    flags: Xdp.OpenFileFlags = Xdp.OpenFileFlags.NONE
):
    """
    Opens a native XDG Portal file or directory chooser dialog.
    Calls `on_selected_callback(folder_path: str)` when a valid item is selected.
    """
    def _on_response(portal, res, data):
        try:
            result = portal.open_file_finish(res)
        except GLib.Error:
            return  # User cancelled selection or an error occurred

        uris_variant = result.lookup_value("uris", GLib.VariantType.new("as"))
        if not uris_variant:
            return

        uris = uris_variant.unpack()
        if uris:
            gfile = Gio.File.new_for_uri(uris[0])
            folder_path = gfile.get_path()

            if folder_path:
                on_selected_callback(folder_path)

    parent = XdpGtk4.parent_new_gtk(parent_window) if parent_window else None

    _portal.open_file(
        parent,
        title,
        None,   # filters
        None,   # current_filter
        None,   # choices
        flags,
        None,   # cancellable
        _on_response,
        None    # user_data
    )

