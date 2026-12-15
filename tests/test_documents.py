"""Tests for Markdown autosave / Open-with document handling."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from documents import DocumentManager, safe_file_stem, title_from_markdown
from gui import DesktopApi, startup_path_from_argv


def test_new_note_is_created_in_notes_dir_and_follows_heading(tmp_path):
    docs = DocumentManager(notes_dir=str(tmp_path))
    first = docs.save("# Draft")
    assert first["path"] == str(tmp_path / "Draft.md")

    second = docs.save("# Meeting Notes\n\nhello")
    assert second["path"] == str(tmp_path / "Meeting Notes.md")
    assert not (tmp_path / "Draft.md").exists()
    assert (tmp_path / "Meeting Notes.md").read_bytes().replace(b"\r\n", b"\n") == b"# Meeting Notes\n\nhello"


def test_untitled_note_and_name_collisions(tmp_path):
    (tmp_path / "Ideas.md").write_text("existing", encoding="utf-8")
    docs = DocumentManager(notes_dir=str(tmp_path))
    untitled = docs.save("no heading yet")
    assert os.path.basename(untitled["path"]).startswith("Untitled ")
    renamed = docs.save("# Ideas\nmine")
    assert os.path.basename(renamed["path"]) == "Ideas (2).md"
    assert (tmp_path / "Ideas.md").read_text(encoding="utf-8") == "existing"
    # Saving again with the same heading keeps the name stable
    assert docs.save("# Ideas\nmine, edited")["path"] == renamed["path"]


def test_opened_file_is_saved_in_place_preserving_format(tmp_path):
    path = tmp_path / "notes.markdown"
    path.write_bytes("﻿# Notes\r\nline\r\n".encode("utf-8"))
    docs = DocumentManager(notes_dir=str(tmp_path / "other"))
    opened = docs.open(str(path))
    assert opened["text"] == "# Notes\nline\n"

    saved = docs.save("# Renamed heading\nline\nnew\n")
    assert saved["path"] == str(path)  # opened files are never renamed
    assert path.read_bytes() == "﻿# Renamed heading\r\nline\r\nnew\r\n".encode("utf-8")


def test_save_as_switches_target(tmp_path):
    docs = DocumentManager(notes_dir=str(tmp_path))
    docs.save("# A")
    target = tmp_path / "sub" / "chosen"
    info = docs.save_as(str(target), "# A\nbody")
    assert info["path"] == str(target) + ".md"
    assert docs.save("# Other title")["path"] == str(target) + ".md"


def test_helpers():
    assert title_from_markdown("intro\n# Hello World #\n") == "Hello World"
    assert safe_file_stem('a<b>:c/d?') == "abcd"
    assert safe_file_stem("CON") == "Untitled"


def test_startup_path_and_desktop_api(tmp_path):
    md = tmp_path / "From Explorer.md"
    md.write_text("# From Explorer\n", encoding="utf-8")
    assert startup_path_from_argv(["ContinuousMark.exe", str(md)]) == str(md)
    assert startup_path_from_argv(["ContinuousMark.exe", "--flag"]) is None

    api = DesktopApi(startup_path=str(md), documents=DocumentManager(notes_dir=str(tmp_path / "notes")))
    res = api.get_startup_document()
    assert res["ok"] and res["document"]["text"] == "# From Explorer\n"
    assert api.save_document("# From Explorer\nedited")["document"]["path"] == str(md)
    assert "edited" in md.read_text(encoding="utf-8")
    # Startup file is only handed out once
    assert api.get_startup_document()["document"] is None


def test_pdf_export_defaults_to_markdown_location(tmp_path):
    md = tmp_path / "Report.md"
    md.write_text("# Report", encoding="utf-8")
    seen = {}

    class DummyWindow:
        native = None

        def create_file_dialog(self, dialog_type, **kwargs):
            seen.update(kwargs)
            return (os.path.join(kwargs["directory"], kwargs["save_filename"]),)

    api = DesktopApi(startup_path=str(md), documents=DocumentManager(notes_dir=str(tmp_path)))
    api._window = DummyWindow()
    api.get_startup_document()
    res = api.save_file("JVBERi0=", "whatever.pdf", "pdf")
    assert seen["directory"] == str(tmp_path)
    assert seen["save_filename"] == "Report.pdf"
    assert res["path"] == str(tmp_path / "Report.pdf")
