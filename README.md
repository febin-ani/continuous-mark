<p align="center"><img src="assets/logo.png" width="128" alt="ContinuousMark logo"></p>

<h1 align="center">ContinuousMark Studio</h1>

> Convert Markdown notes and technical documents into **single continuous vector PDFs with zero page breaks**, regardless of document length.

**[Download the latest Windows installer →](https://github.com/febin-ani/continuous-mark/releases/latest)** · [What's new](CHANGELOG.md)

---

## Install & Run

1. Download **`ContinuousMark-Setup-<version>.exe`** from the **[latest release](https://github.com/febin-ani/continuous-mark/releases/latest)**.
2. Run the installer — it sets up everything automatically and adds **ContinuousMark Studio** to your Start Menu (and optionally your Desktop).
3. To open an existing note, right-click any `.md` file → **Open with** → **ContinuousMark Studio**.
4. **Updating:** run the newer installer over the old one. It closes the running app, keeps your install folder and options, and never touches your notes.

## Your Files

- **Opened files are saved in place.** Edits to a file opened via *Open with*, **Open File** (`Ctrl+O`) or **Save As** (`Ctrl+Shift+S`) are written straight back to that `.md` file.
- **New notes are saved automatically** to `Documents\ContinuousMark\`, named after the note's first `# Heading`. Click **New** (`Ctrl+N`) to start one.
- **Export Continuous PDF** (`Ctrl+S`) proposes the same folder and name as the `.md`, so `notes.md` exports to `notes.pdf` beside it.

---

## Features

- **Zero Page-Break Continuous PDF**: Dynamically measures the rendered document height (`1 Continuous Page`) and exports exact-fit vector PDFs with no awkward page splits across code blocks, tables, math, or diagrams.
- **Live Split-Pane Studio**: Edit Markdown on the left and view a pixel-accurate continuous preview on the right (`Ctrl+S` to export; your `.md` autosaves as you type).
- **Rich Markdown Support**: GitHub-Flavored Markdown tables, syntax-highlighted code blocks (with optional line numbers), GitHub callouts (`[!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`), task lists, **KaTeX** LaTeX math, and **Mermaid** diagrams.
- **9 Built-In Themes**: GitHub Light, GitHub Dark, Notion Warm, Academic Paper, Dracula, Nord Frost, Obsidian Slate, Tokyo Night, and Sunset Warm.
- **Full Design Customizer**: Customize font family, font size, heading scale, line height, colors, canvas width (`550px`–`1400px`), padding, border radius, header/footer banners, and custom CSS.
- **Drag-and-Drop & Batch Export**: Drag `.md` files straight into the window, or batch-convert multiple notes into continuous PDFs.

---

## License

[MIT License](LICENSE) © 2026 Febin Ani
