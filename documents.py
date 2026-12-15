"""
ContinuousMark document storage.

Keeps track of the Markdown file currently being edited and writes it to disk
safely (atomic replace, original encoding/newline style preserved).

* A file opened from Explorer ("Open with"), the Open dialog or Save As is
  saved back to that exact path.
* A new note is auto-created in ``Documents/ContinuousMark`` the first time the
  user types, and its file name follows the note's first ``# Heading`` until the
  user picks a location with Save As.
"""

import os
import re
import tempfile
import datetime
import threading
from typing import Optional, Dict, Any

MARKDOWN_EXTENSIONS = (".md", ".markdown", ".mdown", ".mkd", ".txt")


def default_notes_dir() -> str:
    """Return (and create) the folder where new notes are stored."""
    home = os.path.expanduser("~")
    documents = os.path.join(home, "Documents")
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes

            buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            # CSIDL_PERSONAL = 5 (Documents, honours OneDrive/folder redirection)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                documents = buf.value
        except Exception:
            pass
    if not os.path.isdir(documents):
        documents = home
    notes_dir = os.path.join(documents, "ContinuousMark")
    os.makedirs(notes_dir, exist_ok=True)
    return notes_dir


def title_from_markdown(text: str) -> str:
    match = re.search(r"^#\s+(.+?)\s*#*\s*$", text or "", flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def safe_file_stem(title: str, fallback: str = "Untitled") -> str:
    """Turn a heading into a Windows-safe file name stem."""
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", title or "")
    stem = re.sub(r"\s+", " ", stem).strip(" .")[:80].rstrip(" .")
    if not stem or stem.upper() in {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10)),
    }:
        return fallback
    return stem


def read_text_file(path: str) -> Dict[str, Any]:
    """Read a text file, detecting UTF-8 (with/without BOM) or falling back to cp1252."""
    with open(path, "rb") as f:
        raw = f.read()
    encoding = "utf-8"
    if raw.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError:
        encoding = "cp1252"
        text = raw.decode(encoding, errors="replace")
    newline = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return {"text": text, "encoding": encoding, "newline": newline}


def atomic_write_text(path: str, text: str, encoding: str = "utf-8", newline: str = "\n") -> None:
    """Write text to a temp file next to ``path`` then atomically replace it."""
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    data = text.replace("\r\n", "\n")
    if newline != "\n":
        data = data.replace("\n", newline)
    fd, tmp_path = tempfile.mkstemp(prefix=".cm-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding=encoding, errors="replace", newline="") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise


def unique_path(directory: str, stem: str, ext: str = ".md", ignore: Optional[str] = None) -> str:
    candidate = os.path.join(directory, f"{stem}{ext}")
    n = 2
    while os.path.exists(candidate) and not _same_path(candidate, ignore):
        candidate = os.path.join(directory, f"{stem} ({n}){ext}")
        n += 1
    return candidate


def _same_path(a: Optional[str], b: Optional[str]) -> bool:
    if not a or not b:
        return False
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


class DocumentManager:
    """Tracks the open document and persists edits."""

    def __init__(self, notes_dir: Optional[str] = None):
        self._notes_dir = notes_dir
        self._lock = threading.Lock()
        self.path: Optional[str] = None
        self.encoding = "utf-8"
        self.newline = "\r\n" if os.name == "nt" else "\n"
        # True while the file is an auto-created note whose name follows its heading
        self.auto_named = False

    @property
    def notes_dir(self) -> str:
        if not self._notes_dir:
            self._notes_dir = default_notes_dir()
        os.makedirs(self._notes_dir, exist_ok=True)
        return self._notes_dir

    def info(self, text: Optional[str] = None) -> Dict[str, Any]:
        return {
            "path": self.path,
            "name": os.path.basename(self.path) if self.path else None,
            "directory": os.path.dirname(self.path) if self.path else None,
            "auto_named": self.auto_named,
            **({"text": text} if text is not None else {}),
        }

    def new(self) -> Dict[str, Any]:
        with self._lock:
            self.path = None
            self.auto_named = False
            self.encoding = "utf-8"
            self.newline = "\r\n" if os.name == "nt" else "\n"
            return self.info()

    def open(self, path: str) -> Dict[str, Any]:
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        data = read_text_file(path)
        with self._lock:
            self.path = path
            self.encoding = "utf-8" if data["encoding"] == "cp1252" else data["encoding"]
            self.newline = data["newline"]
            self.auto_named = False
            return self.info(data["text"])

    def save(self, text: str) -> Dict[str, Any]:
        """Save ``text`` to the current document, creating a new note if needed."""
        with self._lock:
            title_stem = safe_file_stem(title_from_markdown(text), fallback="")
            if self.path is None:
                stem = title_stem or "Untitled " + datetime.datetime.now().strftime("%Y-%m-%d %H%M%S")
                self.path = unique_path(self.notes_dir, stem)
                self.auto_named = True
            elif self.auto_named and title_stem:
                current_stem = os.path.splitext(os.path.basename(self.path))[0]
                if not re.fullmatch(re.escape(title_stem) + r"( \(\d+\))?", current_stem):
                    target = unique_path(os.path.dirname(self.path), title_stem, ignore=self.path)
                    if os.path.exists(self.path):
                        os.replace(self.path, target)
                    self.path = target
            atomic_write_text(self.path, text, self.encoding, self.newline)
            return self.info()

    def save_as(self, path: str, text: str) -> Dict[str, Any]:
        path = os.path.abspath(path)
        if not os.path.splitext(path)[1]:
            path += ".md"
        with self._lock:
            atomic_write_text(path, text, self.encoding, self.newline)
            self.path = path
            self.auto_named = False
            return self.info()

    def suggested_export(self, fallback_title: str, ext: str = ".pdf") -> Dict[str, str]:
        """Folder and file name to propose for an export of the current document."""
        if self.path:
            stem = os.path.splitext(os.path.basename(self.path))[0]
            return {"directory": os.path.dirname(self.path), "filename": stem + ext}
        return {"directory": "", "filename": safe_file_stem(fallback_title, "continuous_note") + ext}
