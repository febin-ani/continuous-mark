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


def test_math_is_not_applied_inside_code_or_prices():
    engine = MarkdownEngine()
    html = engine.render_to_html(
        "```bash\necho $HOME $PATH\n```\n\nCosts $5 and $10. Inline `$x$` and math $a<b$.\n"
    )
    assert "katex-inline-math\">$HOME" not in html
    assert "Costs $5 and $10." in html
    assert "<code>$x$</code>" in html
    assert '<span class="katex-inline-math">$a&lt;b$</span>' in html


def test_callout_body_renders_markdown():
    html = MarkdownEngine().render_to_html("> [!TIP]\n> Use **bold** and `code`\n")
    assert "<strong>bold</strong>" in html
    assert "<code>code</code>" in html


def test_template_escapes_metadata_and_ignores_placeholders_in_content():
    from converter import ContinuousPDFConverter

    html = ContinuousPDFConverter().render_html_document(
        "Literal {{ timestamp }} and {% if show_header %}kept{% endif %}",
        title="<script>alert(1)</script>",
        show_header=True,
    )
    assert "<title>&lt;script&gt;alert(1)&lt;/script&gt;</title>" in html
    assert "Literal {{ timestamp }}" in html
    assert "{% if show_header %}kept{% endif %}" in html


def test_sample_name_validation_and_size_limits():
    client = TestClient(app)
    assert client.get("/api/samples/..%5C..%5Capp").status_code == 404
    res = client.post("/api/render-preview", json={"markdown": "# x", "width_px": 0})
    assert res.status_code == 422
