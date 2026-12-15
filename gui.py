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
from documents import DocumentManager, MARKDOWN_EXTENSIONS

WINDOW_TITLE = "ContinuousMark Studio"
MARKDOWN_FILE_TYPES = (
    "Markdown files (" + ";".join("*" + e for e in MARKDOWN_EXTENSIONS) + ")",
    "All files (*.*)",
)


class DesktopApi:
    """Bridge exposed to window.pywebview.api for native file saving."""

    def __init__(self, startup_path=None, documents=None):
        # Leading underscores keep pywebview from exposing/inspecting these attributes.
        self._window = None
        self._documents = documents or DocumentManager()
        self._startup_path = startup_path

    # --- helpers -----------------------------------------------------------

    def _run_dialog(self, dialog_type, directory: str, save_filename: str = "", file_types: tuple = ()):
        """Open a native file dialog on the WinForms UI thread when required to avoid STA deadlocks."""
        result = {"selected": None}

        def _show():
            kwargs = {"directory": directory, "file_types": file_types}
            if save_filename:
                kwargs["save_filename"] = save_filename
            result["selected"] = self._window.create_file_dialog(dialog_type, **kwargs)

        native = getattr(self._window, "native", None)
        if native is not None and getattr(native, "InvokeRequired", False):
            from System import Func, Type
            native.Invoke(Func[Type](_show))
        else:
            _show()

        selected = result["selected"]
        if isinstance(selected, (list, tuple)):
            selected = selected[0] if selected else None
        return selected or None

    def _open_save_dialog(self, downloads_dir: str, default_filename: str, file_types: tuple):
        return self._run_dialog(webview.FileDialog.SAVE, downloads_dir, default_filename, file_types)

    @staticmethod
    def _downloads_dir() -> str:
        downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        return downloads_dir if os.path.isdir(downloads_dir) else os.path.expanduser("~")

    def _update_title(self):
        if not self._window:
            return
        name = os.path.basename(self._documents.path) if self._documents.path else "Untitled"
        try:
            self._window.set_title(f"{name} — {WINDOW_TITLE}")
        except Exception:
            pass

    @staticmethod
    def _error(exc: Exception) -> dict:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    # --- document API (called from static/app.js) --------------------------

    def get_startup_document(self):
        """Return the file passed on the command line ("Open with"), if any."""
        path, self._startup_path = self._startup_path, None
        if not path:
            return {"ok": True, "document": None}
        try:
            doc = self._documents.open(path)
            self._update_title()
            return {"ok": True, "document": doc}
        except Exception as exc:
            return self._error(exc)

    def new_document(self):
        doc = self._documents.new()
        self._update_title()
        return {"ok": True, "document": doc}

    def open_document(self):
        """Show an Open dialog and load the chosen Markdown file."""
        current = self._documents.path
        selected = self._run_dialog(
            webview.FileDialog.OPEN,
            os.path.dirname(current) if current else self._documents.notes_dir,
            file_types=MARKDOWN_FILE_TYPES,
        )
        if not selected:
            return {"ok": False, "cancelled": True}
        try:
            doc = self._documents.open(selected)
            self._update_title()
            return {"ok": True, "document": doc}
        except Exception as exc:
            return self._error(exc)

    def save_document(self, text: str):
        """Autosave: write the editor text to the current .md file (creating one if new)."""
        try:
            doc = self._documents.save(text or "")
            self._update_title()
            return {"ok": True, "document": doc}
        except Exception as exc:
            return self._error(exc)

    def save_document_as(self, text: str):
        """Show a Save As dialog and make the chosen path the current document."""
        current = self._documents.path
        directory = os.path.dirname(current) if current else self._documents.notes_dir
        filename = os.path.basename(current) if current else "Untitled.md"
        selected = self._run_dialog(webview.FileDialog.SAVE, directory, filename, MARKDOWN_FILE_TYPES)
        if not selected:
            return {"ok": False, "cancelled": True}
        try:
            doc = self._documents.save_as(selected, text or "")
            self._update_title()
            return {"ok": True, "document": doc}
        except Exception as exc:
            return self._error(exc)

    # --- export ------------------------------------------------------------

    def save_file(self, base64_data: str, default_filename: str, file_type: str = "pdf"):
        """Prompt a native Save File dialog and write exported bytes to disk.

        PDF exports default to the Markdown file's own folder and name.
        """
        if not self._window:
            return {"saved": False, "error": "Desktop window is not initialized."}

        if file_type == "zip":
            file_types = ("ZIP Archives (*.zip)", "All files (*.*)")
        else:
            file_types = ("PDF Documents (*.pdf)", "All files (*.*)")

        directory = self._downloads_dir()
        if file_type == "pdf" and self._documents.path:
            hint = self._documents.suggested_export(default_filename, ".pdf")
            directory, default_filename = hint["directory"], hint["filename"]

        target_path = self._open_save_dialog(directory, default_filename, file_types)
        if not target_path:
            return {"saved": False, "cancelled": True}

        expected_ext = f".{file_type.lower()}"
        if not target_path.lower().endswith(expected_ext):
            target_path += expected_ext

        raw_bytes = base64.b64decode(base64_data)
        with open(target_path, "wb") as f:
            f.write(raw_bytes)

        return {"saved": True, "path": target_path}


def startup_path_from_argv(argv=None):
    """Return the first existing file argument (Explorer passes the file as argv[1])."""
    for arg in (argv if argv is not None else sys.argv)[1:]:
        if arg.startswith("-"):
            continue
        candidate = os.path.abspath(arg.strip('"'))
        if os.path.isfile(candidate):
            return candidate
    return None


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

    startup_path = startup_path_from_argv()
    api = DesktopApi(startup_path=startup_path)

    # Launch native desktop application window
    window_title = (
        f"{os.path.basename(startup_path)} — {WINDOW_TITLE}" if startup_path
        else f"{WINDOW_TITLE} — Zero-Break Continuous PDF"
    )
    window = webview.create_window(
        title=window_title,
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
