# ContinuousMark Studio — Zero-Break Continuous PDF Software

> Convert Markdown notes and technical documents into **single continuous vector PDFs with zero page breaks**, regardless of document length.

**[Download Latest Windows `.exe` Release →](https://github.com/febin-ani/continuous-mark/releases/latest)**

---

## Download & Install (Windows)

Go to the **[Releases](https://github.com/febin-ani/continuous-mark/releases)** tab and choose one of the signed `.exe` builds:

| File | Description |
| :--- | :--- |
| **`ContinuousMark-Setup-1.0.0.exe`** | **Windows Installer** — Installs ContinuousMark Studio (`ContinuousMark.exe`) and the CLI (`continuousmark-cli.exe`), creates Start Menu & optional Desktop shortcuts, optionally adds `continuousmark-cli` to `PATH`, and includes a standard Windows Uninstaller. |
| **`ContinuousMark-Portable-1.0.0.exe`** | **Portable Standalone `.exe`** — Single executable with no installation required. Double-click to launch ContinuousMark Studio directly. |

### System Requirements
- **Windows 10 / 11 (x64)** with Microsoft Edge WebView2 Runtime (pre-installed on Windows 11 and modern Windows 10)
- **Google Chrome** or **Microsoft Edge** installed (used headlessly via Chrome DevTools Protocol to measure exact continuous height and render vector PDFs)

---

## Key Features

- **Zero Page-Break Continuous PDF**: Dynamically measures the rendered document height (`1 Continuous Page`) and prints exact-fit vector PDFs with no awkward page splits across code blocks, tables, math, or diagrams.
- **Live Split-Pane Desktop Studio**: Edit Markdown on the left and view a pixel-accurate continuous preview on the right (`Ctrl+S` to export).
- **Rich Markdown Support**: GitHub-Flavored Markdown tables, syntax-highlighted code blocks (with optional line numbers), GitHub callouts (`[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`), task lists, **KaTeX** LaTeX math, and **Mermaid** diagrams.
- **9 Curated Themes**: GitHub Light, GitHub Dark, Notion Warm, Academic Paper, Dracula, Nord Frost, Obsidian Slate, Tokyo Night, and Sunset Warm.
- **Deep Design Customizer**:
  - **Typography**: Font family, base font size (`12px`–`22px`), heading scale (`0.8x`–`1.5x`), line height (`1.3`–`2.2`), and code font size.
  - **Colors**: Override paper background, outer canvas, body text, headings, accent, links, borders, code blocks, and table headers/striping.
  - **Layout & Custom CSS**: Canvas width (`550px`–`1400px`), padding, border radius, optional document header/footer banners, and custom CSS injection.
- **Drag-and-Drop & Batch Export**: Drop `.md` files straight into the editor, or batch-convert multiple Markdown notes into continuous PDFs packaged as a `.zip`.

---

## Command-Line Interface (`continuousmark-cli.exe`)

When installed via `ContinuousMark-Setup-1.0.0.exe` (with the *"Add continuousmark-cli to user PATH"* option checked), you can also automate exports from any terminal:

```bash
# Convert a single note (outputs my_note_continuous.pdf)
continuousmark-cli my_note.md

# Custom theme, width, and output path
continuousmark-cli my_note.md -o output.pdf --theme tokyo-night --width 900

# Batch convert a folder of Markdown files
continuousmark-cli ./notes/ -o ./pdfs/ --theme notion

# Watch mode: auto-rebuild PDF on every save
continuousmark-cli my_note.md --watch
```

---

## Code Signing & Verification

All `.exe` releases are signed with an Authenticode **SHA-256** code-signing signature (`CN=Febin Ani`) and timestamped via DigiCert (`http://timestamp.digicert.com`).

Verify any downloaded `.exe` in PowerShell:
```powershell
Get-AuthenticodeSignature .\ContinuousMark-Setup-1.0.0.exe
```

> **Note on Self-Signed Certificates & Windows SmartScreen:**  
> Current releases are signed with a self-signed publisher certificate (`CN=Febin Ani`). The file carries a valid SHA-256 Authenticode signature and timestamp, but Windows SmartScreen may display an *"Unknown publisher"* warning until a publicly trusted CA / Azure Trusted Signing certificate is configured in GitHub Actions Secrets (`WINDOWS_SIGNING_CERT_PFX` and `WINDOWS_SIGNING_CERT_PASSWORD`).

---

## Running from Source & Building `.exe` Releases

### Run from Source
```bash
pip install -r requirements.txt

# Launch Desktop Studio
python gui.py

# Or launch Web Studio at http://127.0.0.1:8000
python app.py

# Or run CLI
python cli.py static/samples/cheatsheet.md
```

### Build & Sign `.exe` Artifacts Locally
1. Install runtime and build dependencies:
   ```bash
   pip install -r requirements-build.txt
   ```
2. Install [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`).
3. Run the release script (outputs signed `.exe` files into `release/`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File packaging\build_release.ps1 -Version "1.0.0"
   ```

### Automated GitHub Releases
Pushing a version tag (`v*`) triggers [`.github/workflows/release.yml`](.github/workflows/release.yml) on `windows-latest` to build and publish `ContinuousMark-Setup-<version>.exe` and `ContinuousMark-Portable-<version>.exe` to the **Releases** tab.

---

## Project Structure

```
continuous-mark/
├── .github/workflows/          # CI tests & automated Windows .exe release pipeline
├── assets/                     # Application icon (icon.ico)
├── packaging/                  # PyInstaller specs, Inno Setup script, build_release.ps1
├── static/                     # Desktop/Web Studio UI & sample Markdown notes
├── templates/                  # Continuous HTML/CSS PDF template
├── tests/                      # Smoke & integration tests
├── app.py                      # FastAPI server & REST API
├── cli.py                      # Command-line converter (single, batch, watch)
├── converter.py                # Headless Chrome CDP continuous PDF engine
├── gui.py                      # Native Windows Desktop GUI (Edge WebView2)
├── markdown_engine.py          # Markdown + Pygments + KaTeX + Callouts + Mermaid
├── version.py                  # App version & release metadata
├── requirements.txt            # Runtime dependencies
├── requirements-build.txt      # Build & packaging dependencies
└── LICENSE                     # MIT License
```

---

## License

[MIT License](LICENSE) © 2026 Febin Ani
