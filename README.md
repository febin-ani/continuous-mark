# ContinuousMark Studio — Zero-Break Continuous PDF Software

> Convert Markdown notes and technical documents into **single continuous vector PDFs with zero page breaks**, regardless of document length.

**[Download Installer (`ContinuousMark-Setup-1.0.0.exe`) →](https://github.com/febin-ani/continuous-mark/releases/latest)**

---

## Installation (Windows)

1. Download **`ContinuousMark-Setup-1.0.0.exe`** from the **[Releases](https://github.com/febin-ani/continuous-mark/releases)** tab.
2. Run the installer and follow the standard setup wizard (creates a Start Menu shortcut, optional Desktop shortcut, and Windows Uninstaller).
3. Launch **ContinuousMark Studio** from the Start Menu or Desktop.

> **Note:** Built for **Windows 10 / 11 (x64)** with Microsoft Edge / Edge WebView2 (pre-installed on Windows) or Google Chrome.

---

## Features

- **Zero Page-Break Continuous PDF**: Dynamically measures the rendered document height (`1 Continuous Page`) and exports exact-fit vector PDFs with no awkward page splits across code blocks, tables, math, or diagrams.
- **Live Split-Pane Studio**: Write Markdown on the left and see a pixel-accurate continuous preview on the right (`Ctrl+S` to export).
- **Rich Markdown Support**: GitHub-Flavored Markdown tables, syntax-highlighted code blocks (with optional line numbers), GitHub callouts (`[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`), task lists, **KaTeX** LaTeX math, and **Mermaid** diagrams.
- **9 Built-In Themes**: GitHub Light, GitHub Dark, Notion Warm, Academic Paper, Dracula, Nord Frost, Obsidian Slate, Tokyo Night, and Sunset Warm.
- **Full Design Customizer**: Customize font family, font size, heading scale, line height, colors, canvas width (`550px`–`1400px`), padding, border radius, header/footer banners, and custom CSS.
- **Drag-and-Drop & Batch Export**: Drag `.md` files directly into the window, or batch-convert multiple notes into continuous PDFs.

---

## Code Signing

`ContinuousMark-Setup-1.0.0.exe` and the installed `ContinuousMark.exe` are Authenticode **SHA-256** signed (`CN=Febin Ani`) and timestamped via DigiCert (`http://timestamp.digicert.com`).

Verify locally in PowerShell:
```powershell
Get-AuthenticodeSignature .\ContinuousMark-Setup-1.0.0.exe
```

> Because the current release uses a self-signed certificate (`CN=Febin Ani`), Windows SmartScreen may show an *"Unknown publisher"* prompt until a publicly trusted CA / Azure Trusted Signing certificate is configured via GitHub Actions Secrets (`WINDOWS_SIGNING_CERT_PFX` and `WINDOWS_SIGNING_CERT_PASSWORD`).

---

## Development & Building the Installer

All runtime and packaging dependencies are unified in a single `requirements.txt`:

```bash
pip install -r requirements.txt
python gui.py
```

To build and sign `ContinuousMark-Setup-1.0.0.exe` locally (requires [Inno Setup 6](https://jrsoftware.org/isinfo.php)):
```powershell
powershell -ExecutionPolicy Bypass -File packaging\build_release.ps1 -Version "1.0.0"
```

---

## License

[MIT License](LICENSE) © 2026 Febin Ani
