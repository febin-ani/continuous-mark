"""
ContinuousMark Desktop GUI Application
Launches ContinuousMark as a native desktop application window with Edge WebView2.
"""

import os
import sys
import time
import base64
import socket
import threading
import uvicorn
import webview
from app import app


class DesktopApi:
    """Bridge exposed to window.pywebview.api for native file saving."""

    def __init__(self):
        # Leading underscore prevents pywebview from recursively inspecting Window/CLR objects.
        self._window = None

    def _open_save_dialog(self, downloads_dir: str, default_filename: str, file_types: tuple):
        """Open the save dialog on the WinForms UI thread when required to avoid STA deadlocks."""
        result = {"selected": None}

        def _show():
            result["selected"] = self._window.create_file_dialog(
                webview.FileDialog.SAVE,
                directory=downloads_dir,
                save_filename=default_filename,
                file_types=file_types,
            )

        native = getattr(self._window, "native", None)
        if native is not None and getattr(native, "InvokeRequired", False):
            from System import Func, Type
            native.Invoke(Func[Type](_show))
        else:
            _show()

        return result["selected"]

    def save_file(self, base64_data: str, default_filename: str, file_type: str = "pdf"):
        """Prompt a native Save File dialog and write exported bytes to disk."""
        if not self._window:
            return {"saved": False, "error": "Desktop window is not initialized."}

        if file_type == "zip":
            file_types = ("ZIP Archives (*.zip)", "All files (*.*)")
        else:
            file_types = ("PDF Documents (*.pdf)", "All files (*.*)")

        downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.isdir(downloads_dir):
            downloads_dir = os.path.expanduser("~")

        selected = self._open_save_dialog(downloads_dir, default_filename, file_types)

        if not selected:
            return {"saved": False, "cancelled": True}

        target_path = selected[0] if isinstance(selected, (list, tuple)) else selected
        if not target_path:
            return {"saved": False, "cancelled": True}

        expected_ext = f".{file_type.lower()}"
        if not target_path.lower().endswith(expected_ext):
            target_path += expected_ext

        raw_bytes = base64.b64decode(base64_data)
        with open(target_path, "wb") as f:
            f.write(raw_bytes)

        return {"saved": True, "path": target_path}


def find_free_port(default_port=8000):
    """Check if default port is free, or find an available one."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(('127.0.0.1', default_port))
        sock.close()
        return default_port
    except OSError:
        sock.close()
        # Find any free port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
        s.close()
        return port


def start_server(port):
    """Run uvicorn in a background thread."""
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="error",
        access_log=False
    )
    server = uvicorn.Server(config)
    server.run()


def _ensure_stdio():
    """Ensure stdout/stderr are valid streams when launched as a windowed frozen executable."""
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")


def main():
    _ensure_stdio()
    port = find_free_port(8000)
    server_thread = threading.Thread(target=start_server, args=(port,), daemon=True)
    server_thread.start()

    # Wait for server to bind
    url = f"http://127.0.0.1:{port}"
    time.sleep(0.6)

    # Allow WebView2 downloads as fallback alongside native save_file API
    webview.settings["ALLOW_DOWNLOADS"] = True

    api = DesktopApi()

    # Launch native desktop application window
    window = webview.create_window(
        title="ContinuousMark Studio — Zero-Break Continuous PDF",
        url=url,
        js_api=api,
        width=1380,
        height=880,
        min_size=(900, 600),
        background_color="#0d1117"
    )
    api._window = window

    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    icon_path = os.path.join(base_dir, "assets", "icon.ico")
    start_kwargs = {"gui": "edgechromium"}
    if os.path.isfile(icon_path):
        start_kwargs["icon"] = icon_path

    webview.start(**start_kwargs)
    sys.exit(0)


if __name__ == "__main__":
    main()
