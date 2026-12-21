# Changelog

## 1.1.1

### New
- **Images** — insert them with the new toolbar button, drag and drop them onto the editor, or paste them. Each image goes in at the cursor on its own line and fits the page width. Images are stored inside the note, so the `.md` file and the exported PDF stay self-contained.
- **Crop images** — click an image in the preview to crop it, or remove it.

### Fixed
- The live preview no longer flickers or jumps while you type.

## 1.1.0

### New
- **New logo and look** — a new app icon (designed in Canva) on the app window, taskbar, installer and Start Menu, with a matching violet interface.
- **Right-click → Open with → ContinuousMark Studio** for `.md` / `.markdown` files (optional during setup; your default Markdown app is not changed).
- **Autosave to Markdown** — edits are saved straight back to the file you opened; new notes are saved automatically to `Documents\ContinuousMark\`, named after their first `# Heading`.
- **Open** (`Ctrl+O`), **Save As** (`Ctrl+Shift+S`) and **New** (`Ctrl+N`), plus a save-status indicator in the toolbar.
- **Export Continuous PDF** now suggests the Markdown file's own folder and name (`notes.md` → `notes.pdf`).
- The preview scales to fit the window; the header and toolbar adapt to narrow windows.

### Fixed
- `$` inside code blocks and prices such as "$5 and $10" are no longer rendered as math.
- Markdown formatting inside callouts (`> [!NOTE]`) now renders.
- Obsidian Slate, Tokyo Night and Sunset Warm now have matching code and diagram colours.
- More reliable PDF export: waits for the page to finish loading and no longer risks hanging while starting the browser.
- Document titles and header/footer text are escaped; template text typed in notes stays literal.
- Batch ZIP: safe, de-duplicated file names; dropping files on the batch dialog no longer replaces the editor contents.
- Upgrading while ContinuousMark is running now closes it automatically instead of failing.
- Keyboard focus is visible everywhere; Escape closes dialogs; controls are labelled for screen readers.
- Releases published from the GitHub website now get the installer, checksum and release notes attached automatically.

## 1.0.0

- Initial release.
