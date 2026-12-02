"""Smoke and integration tests for ContinuousMark."""

import base64
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

from app import app
from gui import DesktopApi
from markdown_engine import MarkdownEngine


def test_markdown_engine_features():
    engine = MarkdownEngine()
    md = (
        "# Sample Title\n\n"
        "> [!NOTE]\n> Callout content\n\n"
        "- [x] Done\n- [ ] Todo\n\n"
        "Inline math $E=mc^2$ and block:\n\n"
        "$$\na^2 + b^2 = c^2\n$$\n\n"
        "```python\nprint('hi')\n```\n"
    )
    html = engine.render_to_html(md, theme="github-light", show_line_numbers=True)
    assert "callout-note" in html
    assert "katex-inline-math" in html
    assert "katex-display-math" in html
    assert "task-checkbox" in html
    assert "codehilite" in html


def test_web_routes_and_pdf_export():
    client = TestClient(app)

    res_index = client.get("/")
    assert res_index.status_code == 200
    assert "ContinuousMark" in res_index.text

    res_sample = client.get("/api/samples/cheatsheet")
    assert res_sample.status_code == 200
    sample_md = res_sample.json()["content"]

    res_preview = client.post("/api/render-preview", json={"markdown": sample_md, "theme": "github-dark"})
    assert res_preview.status_code == 200
    assert res_preview.json()["success"] is True

    res_pdf = client.post(
        "/api/export-pdf",
        json={"markdown": sample_md, "title": "Café Test — α", "theme": "github-light"},
    )
    assert res_pdf.status_code == 200
    assert res_pdf.content.startswith(b"%PDF-")
    assert "filename=" in res_pdf.headers.get("content-disposition", "")


def test_batch_export_zip():
    client = TestClient(app)
    res = client.post(
        "/api/batch-export",
        files=[("files", ("note.md", b"# Batch Note\n\nHello!", "text/markdown"))],
        data={"theme": "github-light", "width_px": "850", "padding_px": "40"},
    )
    assert res.status_code == 200
    assert res.content.startswith(b"PK")


def test_desktop_api_save_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "exported_note")

        class DummyWindow:
            native = None

            def create_file_dialog(self, *args, **kwargs):
                return (out_path,)

        api = DesktopApi()
        api._window = DummyWindow()
        payload = b"%PDF-1.4\nsample"
        res = api.save_file(base64.b64encode(payload).decode("ascii"), "exported_note.pdf", "pdf")
        assert res["saved"] is True
        assert res["path"].endswith(".pdf")
        with open(res["path"], "rb") as f:
            assert f.read() == payload
