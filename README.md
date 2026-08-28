<p align="center">
  <img src="images/quartz-banner.svg" alt="QUARTZ banner" width="100%">
</p>

# QUARTZ

A lightweight, PyQt6-based IDE for the Crystal programming language.

## Features
- Top menu bar (File, Edit, View, Theme, Help)
- Toolbar with Run/Build/Spec mode picker and a Clear Console button
- Left file browser with bookmarks (shown by folder name, not full path; right-click to remove) and a right-click New File/New Folder/Rename/Delete menu on the tree
- Tabbed editor area with line numbers, current-line highlight, and Crystal syntax highlighting
  (keywords, types, strings with interpolation, symbols, instance/class variables, comments, numbers, operators)
- Full Edit menu: Undo, Redo, Cut, Copy, Paste, Find/Replace (Ctrl+F), Indent/Dedent Selection,
  Comment Selection, and Preferences (Ctrl+,) for editor, console, and theme settings
- Console/terminal panel that runs your code through the real `crystal` compiler and streams
  output back live, with stdin forwarded to the running program
- Status bar with cursor position
- Generic open/save workflow with error dialogs on failure
- Documentation pane (View → Toggle Documentation) for reference docs staged in `docs/`, and 16 built-in themes (Theme menu or Preferences → Theme)
- Window size, splitter layout, and theme persisted across restarts

## Requirements
- Python 3.9+
- [Crystal](https://crystal-lang.org/install/) installed and on your `PATH` (`crystal version` should
  work in a terminal). QUARTZ shells out to the `crystal` command for Run/Build/Spec — it doesn't
  bundle a Crystal toolchain of its own.

## Run
```bash
./run.sh
```
`run.sh` creates `venv/` and installs requirements automatically (via
`setup.sh`) on first run, then launches the app. Run `./setup.sh` directly
if you just want to (re)provision the environment without launching.

## Using QUARTZ
Open or create a `.cr` file, pick a mode from the toolbar dropdown, and hit **Run**:

- **crystal run** — compiles and runs your file immediately, streaming stdout/stderr to the
  console. Type into the console's input line to send stdin to a running program.
- **crystal build** — compiles to a temporary binary without running it; useful for a quick
  "does this compile?" check.
- **crystal spec** — runs the buffer through `crystal spec`, so you can paste in a
  `require "spec"` file with `describe`/`it` blocks and see the results.

Each run happens in a disposable temp directory, so nothing touches your real project files.
See [examples/hello.cr](examples/hello.cr) for a starter file that exercises stdin, and
[examples/hello_spec.cr](examples/hello_spec.cr) for a spec you can run with the Spec mode.

## Build a standalone binary
```bash
source venv/bin/activate
python build.py
```
Produces a self-contained app in `dist/QUARTZ/` via PyInstaller, bundling
`quartz-icon.svg` and `quartz-banner.svg` (from `images/`) alongside the executable.

## Documentation pane
A tabbed, "DOCUMENTATION"-labeled reader sits at the far right of the
window, always full height, independently resizable, toggled from
**View → Toggle Documentation**. It loads every plain text, Markdown, or
HTML file already staged in `docs/` automatically the first time it's
shown, so there's nothing to hunt for; double-clicking a specific one in
the file browser opens (or focuses) just that tab instead of an editor
tab. If `docs/` is empty, a dialog says so instead of opening a blank
panel.

## Themes
Themes are JSON files in `themes/`, picked from the Theme menu or Edit →
Preferences → Theme. Drop your own `<name>.json` into
`~/.config/quartz_ide/themes/` to add a custom one — any color field you
don't specify falls back to the Dark theme's value.

## Project layout
- `app/main_window.py` — the IDE shell (menus, toolbar, panels, theming, window state)
- `app/crystal_language.py` — `CrystalLanguageProvider`: Crystal syntax highlighting and `crystal` compiler execution
- `app/editor.py`, `app/syntax.py` — editor widget and the regex-rule highlighter base class
- `app/file_browser.py`, `app/find_replace.py`, `app/terminal.py`, `app/themes.py` — supporting panels

## License
MIT — see [LICENSE](LICENSE).
