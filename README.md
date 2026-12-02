# ContinuousMark — Zero-Break Continuous PDF Studio & VS Code Extension

> Convert Markdown notes and files into **single continuous PDFs with zero page breaks**, regardless of document length. Complete with an **advanced Desktop GUI Studio**, **Customization Engine**, and a dedicated **VS Code Extension**.

---

## 🚀 Three Ways to Use ContinuousMark

### 1. In VS Code (Extension Installed)
ContinuousMark is now installed in your VS Code (`continuousmark.continuous-mark-vscode`):
- **1-Click Export**: Open any Markdown (`.md`) file, then click the **PDF icon** `$(file-pdf)` at the top right of the editor title bar.
- **Context Menu**: Right-click any file in VS Code's Explorer or right-click inside the editor -> select **"Export to Continuous PDF (Zero Breaks)"**.
- **Quick Theme / Width Picker**: Open Command Palette (`Ctrl+Shift+P`) -> run `ContinuousMark: Export with Custom Theme & Width...` to choose from 9 themes on the fly.
- **Live Studio in VS Code**: Run `ContinuousMark: Open Live Studio & Customizer` to open the full interactive studio in a side tab next to your code!

---

### 2. Standalone Desktop GUI Application
Double-click **`ContinuousMark-Desktop.bat`** or run:
```bash
python gui.py
```
This opens a native Windows desktop application window (powered by Edge WebView2, zero browser tabs required) with:
- **Live Split-Pane**: Edit on the left, instant continuous preview on the right.
- **Deep Design Customizer**: Slide out the customizer drawer to fine-tune colors, fonts, margins, and custom CSS.
- **Dynamic Height Badge**: Shows live pixel height (e.g. `Height: 3,878 px • 1 Continuous Page`).
- **Drag-and-Drop**: Drag any `.md` file directly into the window.
- **Batch Export**: Convert dozens of markdown files at once into a `.zip` package.

---

### 3. Command Line (CLI) & Automation
```bash
# Basic conversion (auto-saves to my_note_continuous.pdf)
python cli.py my_note.md

# Custom theme, width, and destination
python cli.py my_note.md -o output.pdf --theme tokyo-night --width 900

# Batch convert a whole folder of notes
python cli.py ./my_notes_folder/ -o ./pdf_output/ --theme notion

# Watch mode: auto-rebuilds PDF every time you save in your editor
python cli.py my_note.md --watch
```

---

## 🎨 Advanced Customization Studio

Click the **"Customizer"** button in the Desktop or Web GUI to customize:

### 1. Typography & Text Sizes
- **Base Font Size**: Slider from `12px` to `22px`.
- **Heading Scale**: Slider from `0.8x` to `1.5x` to control H1–H6 proportions.
- **Line Height**: Slider from `1.3` to `2.2` for compact or airy reading.
- **Code Font Size**: Slider from `0.75em` to `1.15em`.
- **Font Families**: Inter, Plus Jakarta Sans, Outfit, Merriweather Serif, JetBrains Mono, or Native System.

### 2. Full Color Palette Control
- Paper Background & Outer Canvas Background
- Body Text & Heading Colors
- Accent / Highlight & Link Colors
- Border & Separator Line Colors
- Code Block & Inline Code Pill Backgrounds
- Table Header & Zebra Striping Colors
- *Or choose from 9 curated presets*: GitHub Light, GitHub Dark, Notion Warm, Academic Paper, Dracula, Nord Frost, Obsidian Slate, Tokyo Night, Sunset Warm.

### 3. Layout & Geometry
- **Canvas Width**: `550px` to `1400px` (or quick presets: 720px, 850px, 1000px, 1200px).
- **Document Padding**: `16px` to `80px`.
- **Border Radius**: `0px` to `20px` for tables, callouts, and code blocks.
- **Metadata Banners**: Toggle custom header title and footer timestamps.

### 4. Custom CSS Drawer
Inject any custom CSS rules directly into the continuous renderer for unlimited styling control.

---

## 📦 Packaging, Code Signing & Releases

### Windows Installer & Portable Builds
Pre-built Windows releases include:
- `ContinuousMark-Setup-<version>.exe` — Windows installer (Start Menu shortcut, optional Desktop shortcut, optional `continuousmark-cli` in `PATH`, and Uninstaller)
- `ContinuousMark-Portable-<version>.exe` — Single-file portable Desktop Studio
- `ContinuousMark-Portable-<version>-win64.zip` — Portable ZIP with `ContinuousMark.exe` + `continuousmark-cli.exe`
- `SHA256SUMS.txt` — SHA-256 checksums for all release files
- `ContinuousMark-Publisher-Public.cer` — Public code-signing certificate (public key only)

### Build & Sign Locally
1. Install runtime + build dependencies:
   ```bash
   pip install -r requirements-build.txt
   ```
2. Install [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`).
3. Run the build & Authenticode signing script:
   ```powershell
   powershell -ExecutionPolicy Bypass -File packaging\build_release.ps1 -Version "1.0.0"
   ```
   All outputs are placed in `release/`. Verify signatures and checksums with:
   ```powershell
   Get-AuthenticodeSignature release\*.exe
   Get-FileHash release\*.exe, release\*.zip -Algorithm SHA256
   ```

> **Note on Self-Signed Certificates & SmartScreen:**  
> Releases signed with a self-signed certificate (`CN=Febin Ani`) embed a valid Authenticode SHA-256 signature and timestamp, and can be verified against `ContinuousMark-Publisher-Public.cer` + `SHA256SUMS.txt`. Because a self-signed certificate is not issued by a public Certificate Authority, Windows SmartScreen or other PCs will show an untrusted-publisher prompt unless the public `.cer` is imported into `Trusted Root Certification Authorities` / `Trusted Publishers`, or a CA-issued / Azure Trusted Signing certificate is configured via `WINDOWS_SIGNING_CERT_PFX` and `WINDOWS_SIGNING_CERT_PASSWORD` in GitHub Actions Secrets.

### Automated GitHub Releases
Tagging a commit (`v*`) triggers `.github/workflows/release.yml` on `windows-latest` to build the EXEs, installer, checksums, and publish a GitHub Release.

---

## 📁 Project Structure

```
continuous-mark/
├── .github/workflows/          # CI tests & automated Windows release pipeline
├── assets/                     # App icon (.ico)
├── packaging/                  # PyInstaller specs, Inno Setup script, build_release.ps1
├── tests/                      # Smoke & integration tests
├── ContinuousMark-Desktop.bat  # 1-Click Desktop GUI Launcher (from source)
├── run.bat                     # 1-Click Local Web Studio Launcher (from source)
├── gui.py                      # Desktop GUI window runner (Edge WebView2)
├── app.py                      # FastAPI server & REST API
├── cli.py                      # CLI tool with watch and batch modes
├── converter.py                # CDP continuous single-page engine
├── markdown_engine.py          # Markdown + Pygments + KaTeX + Callouts + Tables
├── version.py                  # App version & metadata
├── requirements.txt            # Runtime dependencies
├── requirements-build.txt      # Packaging dependencies
├── LICENSE                     # MIT License
├── templates/
│   └── pdf_template.html       # Continuous HTML/CSS template
└── static/
    ├── index.html              # Studio web UI
    ├── style.css               # Studio stylesheet & customizer drawer
    ├── app.js                  # Frontend controller & live preview sync
    └── samples/                # Rich markdown showcase notes
```
