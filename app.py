"""
ContinuousMark Web Application Server
Provides REST endpoints for live preview rendering, continuous PDF generation,
file upload, sample loading, and batch conversion.
"""

import os
import io
import re
import sys
import zipfile
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Response
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from converter import ContinuousPDFConverter
from markdown_engine import MarkdownEngine

app = FastAPI(title="ContinuousMark", description="Markdown to Zero-Break Continuous PDF Studio")

converter = ContinuousPDFConverter()
markdown_engine = MarkdownEngine()

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")
SAMPLES_DIR = os.path.join(STATIC_DIR, "samples")

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class RenderPreviewRequest(BaseModel):
    markdown: str
    theme: str = "github-light"
    width_px: int = Field(850, ge=200, le=4000)
    padding_px: int = Field(40, ge=0, le=400)
    show_header: bool = False
    show_footer: bool = False
    show_line_numbers: bool = False
    title: str = "Continuous Note"
    custom_colors: Optional[dict] = None
    base_font_size: Optional[str] = "15px"
    line_height: Optional[float] = 1.68
    heading_scale: Optional[float] = 1.0
    code_font_size: Optional[str] = "0.88em"
    border_radius: Optional[str] = "8px"
    font_family: Optional[str] = None
    header_title: Optional[str] = None
    footer_text: Optional[str] = "Generated with ContinuousMark"
    custom_css: Optional[str] = ""


class ExportPdfRequest(BaseModel):
    markdown: str
    title: str = "Continuous Note"
    theme: str = "github-light"
    width_px: int = Field(850, ge=200, le=4000)
    padding_px: int = Field(40, ge=0, le=400)
    show_header: bool = False
    show_footer: bool = False
    show_line_numbers: bool = False
    custom_colors: Optional[dict] = None
    base_font_size: Optional[str] = "15px"
    line_height: Optional[float] = 1.68
    heading_scale: Optional[float] = 1.0
    code_font_size: Optional[str] = "0.88em"
    border_radius: Optional[str] = "8px"
    font_family: Optional[str] = None
    header_title: Optional[str] = None
    footer_text: Optional[str] = "Generated with ContinuousMark"
    custom_css: Optional[str] = ""


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_path = os.path.join(STATIC_DIR, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/render-preview")
async def render_preview(req: RenderPreviewRequest):
    """Returns rendered HTML and styling for real-time live preview."""
    try:
        html = converter.render_html_document(
            markdown_text=req.markdown,
            title=req.title,
            theme=req.theme,
            width_px=req.width_px,
            padding_px=req.padding_px,
            show_header=req.show_header,
            show_footer=req.show_footer,
            show_line_numbers=req.show_line_numbers,
            custom_colors=req.custom_colors,
            base_font_size=req.base_font_size,
            line_height=req.line_height,
            heading_scale=req.heading_scale,
            code_font_size=req.code_font_size,
            border_radius=req.border_radius,
            font_family=req.font_family,
            header_title=req.header_title,
            footer_text=req.footer_text,
            custom_css=req.custom_css
        )
        return {
            "success": True,
            "html": html,
            "theme": req.theme,
            "width_px": req.width_px
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/export-pdf")
async def export_pdf(req: ExportPdfRequest):
    """Converts markdown to continuous PDF and triggers instant file download."""
    try:
        clean_title = "".join(
            c for c in req.title if c.isascii() and (c.isalnum() or c in (' ', '_', '-'))
        ).strip() or "continuous_note"
        filename = f"{clean_title.replace(' ', '_')}.pdf"

        pdf_bytes, height = await converter.convert_markdown_to_pdf_async(
            markdown_text=req.markdown,
            title=req.title,
            theme=req.theme,
            width_px=req.width_px,
            padding_px=req.padding_px,
            show_header=req.show_header,
            show_footer=req.show_footer,
            show_line_numbers=req.show_line_numbers,
            custom_colors=req.custom_colors,
            base_font_size=req.base_font_size,
            line_height=req.line_height,
            heading_scale=req.heading_scale,
            code_font_size=req.code_font_size,
            border_radius=req.border_radius,
            font_family=req.font_family,
            header_title=req.header_title,
            footer_text=req.footer_text,
            custom_css=req.custom_css
        )

        headers = {
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Continuous-Height": str(height),
            "X-Continuous-Pages": "1"
        }

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers=headers
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


@app.post("/api/upload-file")
async def upload_file(file: UploadFile = File(...)):
    """Accepts uploaded markdown file and returns its raw text."""
    try:
        content = await file.read()
        text = content.decode("utf-8", errors="replace")
        filename = file.filename or "uploaded_note.md"
        title = os.path.splitext(filename)[0].replace("_", " ").title()
        return {
            "success": True,
            "text": text,
            "filename": filename,
            "title": title
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")


@app.post("/api/batch-export")
async def batch_export(
    files: List[UploadFile] = File(...),
    theme: str = Form("github-light"),
    width_px: int = Form(850, ge=200, le=4000),
    padding_px: int = Form(40, ge=0, le=400),
    show_header: bool = Form(False),
    show_footer: bool = Form(False),
    show_line_numbers: bool = Form(False)
):
    """Converts a batch of markdown files into continuous PDFs and zips them."""
    try:
        zip_buffer = io.BytesIO()
        used_names = set()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for file in files:
                content = await file.read()
                md_text = content.decode("utf-8", errors="replace")
                # Strip any directory components (both separators) so archive entries stay flat
                raw_name = (file.filename or "note").replace("\\", "/").rsplit("/", 1)[-1]
                base_name = os.path.splitext(raw_name)[0].strip(" .") or "note"
                title = base_name.replace("_", " ").title()

                pdf_bytes, _ = await converter.convert_markdown_to_pdf_async(
                    markdown_text=md_text,
                    title=title,
                    theme=theme,
                    width_px=width_px,
                    padding_px=padding_px,
                    show_header=show_header,
                    show_footer=show_footer,
                    show_line_numbers=show_line_numbers
                )

                entry_name = f"{base_name}_continuous.pdf"
                suffix = 2
                while entry_name.lower() in used_names:
                    entry_name = f"{base_name}_continuous_{suffix}.pdf"
                    suffix += 1
                used_names.add(entry_name.lower())
                zip_file.writestr(entry_name, pdf_bytes)

        zip_buffer.seek(0)
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={"Content-Disposition": 'attachment; filename="continuous_notes_bundle.zip"'}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch export failed: {str(e)}")


@app.get("/api/samples/{name}")
async def get_sample(name: str):
    """Returns content of predefined sample markdown documents."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise HTTPException(status_code=404, detail="Sample not found")
    sample_path = os.path.join(SAMPLES_DIR, f"{name}.md")
    if not os.path.exists(sample_path):
        raise HTTPException(status_code=404, detail="Sample not found")
    with open(sample_path, "r", encoding="utf-8") as f:
        return {"name": name, "content": f.read()}


if __name__ == "__main__":
    import uvicorn
    print("Starting ContinuousMark Server at http://127.0.0.1:8000")
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
