"""Crystal language support: syntax highlighting and `crystal` compiler execution.

Runs the active editor's contents through the real `crystal` compiler
(`crystal run`, `crystal build`, or `crystal spec`, picked via the toolbar
dropdown) from a temp file, streaming output back to the console
asynchronously via QProcess so the UI never blocks on a compile.
"""

from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, List, Optional

from PyQt6.QtCore import QProcess
from PyQt6.QtGui import QSyntaxHighlighter, QTextDocument
from PyQt6.QtWidgets import QComboBox, QWidget

from app.language import LanguageProvider
from app.syntax import HighlightRule, RuleBasedHighlighter, keyword_rule
from app.themes import SyntaxColors

if TYPE_CHECKING:
    from app.terminal import TerminalPane

KEYWORDS = [
    "abstract", "alias", "as", "as?", "asm", "begin", "break", "case", "class",
    "def", "do", "else", "elsif", "end", "ensure", "enum", "extend", "for",
    "fun", "if", "in", "include", "instance_sizeof", "is_a?", "lib", "macro",
    "module", "next", "nil?", "of", "offsetof", "out", "pointerof",
    "previous_def", "private", "protected", "require", "rescue", "responds_to?",
    "return", "select", "self", "sizeof", "struct", "super", "then", "typeof",
    "uninitialized", "union", "unless", "until", "when", "while", "with", "yield",
]

BUILTINS = [
    "Int8", "Int16", "Int32", "Int64", "Int128", "UInt8", "UInt16", "UInt32",
    "UInt64", "UInt128", "Float32", "Float64", "String", "Char", "Bool",
    "Symbol", "Array", "Hash", "Set", "Range", "Proc", "Tuple", "NamedTuple",
    "Nil", "Object", "Void", "Pointer", "Number", "Comparable", "Enumerable",
    "Iterable", "Reference", "Class", "Exception", "puts", "print", "p", "pp",
    "raise", "gets", "sleep", "rand", "exit", "spawn", "loop",
]

LITERALS = ["true", "false", "nil"]

RUN_MODES = ["crystal run", "crystal build", "crystal spec"]


def _crystal_rules() -> List[HighlightRule]:
    return [
        keyword_rule(KEYWORDS, "keyword"),
        keyword_rule(BUILTINS, "builtin"),
        keyword_rule(LITERALS, "literal"),
        HighlightRule(pattern=re.compile(r"@{1,2}[a-zA-Z_]\w*"), color_attr="literal"),
        HighlightRule(pattern=re.compile(r"\B:(?:[a-zA-Z_]\w*[?!]?|\"(?:[^\"\\]|\\.)*\")"), color_attr="literal"),
        HighlightRule(pattern=re.compile(r'"(?:[^"\\]|\\.)*"'), color_attr="string"),
        HighlightRule(pattern=re.compile(r"'(?:[^'\\]|\\.)*'"), color_attr="string"),
        HighlightRule(pattern=re.compile(r"#[^\n]*"), color_attr="comment"),
        HighlightRule(
            pattern=re.compile(r"\b0[xX][0-9a-fA-F_]+\b|\b0[bB][01_]+\b|\b\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?(?:_?[iuf](?:8|16|32|64|128))?\b"),
            color_attr="number",
        ),
        HighlightRule(pattern=re.compile(r"[+\-*/%&|^!=<>~?:]+"), color_attr="operator"),
    ]


class CrystalHighlighter(RuleBasedHighlighter):
    def __init__(self, document: QTextDocument, syntax_colors: SyntaxColors):
        super().__init__(document, syntax_colors, _crystal_rules())


class CrystalLanguageProvider(LanguageProvider):
    """Executes editor contents with the real `crystal` compiler via QProcess."""

    def __init__(self) -> None:
        self._process: Optional[QProcess] = None
        self._temp_dir: Optional[tempfile.TemporaryDirectory] = None
        self._mode_box: Optional[QComboBox] = None

    @property
    def name(self) -> str:
        return "Crystal"

    @property
    def file_extensions(self) -> List[str]:
        return [".cr"]

    def create_highlighter(
        self, document: QTextDocument, syntax_colors: SyntaxColors
    ) -> Optional[QSyntaxHighlighter]:
        return CrystalHighlighter(document, syntax_colors)

    def create_toolbar_widget(self, parent: QWidget) -> Optional[QWidget]:
        box = QComboBox(parent)
        box.addItems(RUN_MODES)
        box.setToolTip("Command used by Run")
        self._mode_box = box
        return box

    def run(self, source: str, terminal: "TerminalPane") -> None:
        if shutil.which("crystal") is None:
            terminal.write("Crystal compiler not found on PATH. Install Crystal from https://crystal-lang.org/install/ and try again.")
            return

        if self._process is not None and self._process.state() != QProcess.ProcessState.NotRunning:
            terminal.write("A Crystal command is already running — wait for it to finish.")
            return

        mode = self._mode_box.currentText() if self._mode_box is not None else "crystal run"

        self._temp_dir = tempfile.TemporaryDirectory(prefix="quartz_")
        work_dir = Path(self._temp_dir.name)

        source_name = "scratch_spec.cr" if mode == "crystal spec" else "main.cr"
        source_path = work_dir / source_name
        source_path.write_text(source, encoding="utf-8")

        args_by_mode = {
            "crystal run": ["run", str(source_path), "--no-color"],
            "crystal build": ["build", str(source_path), "-o", str(work_dir / "quartz_scratch_bin"), "--no-color"],
            "crystal spec": ["spec", str(source_path), "--no-color"],
        }
        args = args_by_mode.get(mode, args_by_mode["crystal run"])

        process = QProcess()
        process.setWorkingDirectory(str(work_dir))
        process.readyReadStandardOutput.connect(lambda: self._flush_stdout(process, terminal))
        process.readyReadStandardError.connect(lambda: self._flush_stderr(process, terminal))
        process.finished.connect(lambda code, status: self._on_finished(code, terminal))
        process.errorOccurred.connect(lambda err: self._on_error_occurred(err, terminal))

        self._process = process
        terminal.write(f"$ crystal {' '.join(args)}")
        process.start("crystal", args)

    def _flush_stdout(self, process: QProcess, terminal: "TerminalPane") -> None:
        data = bytes(process.readAllStandardOutput()).decode("utf-8", errors="replace")
        if data:
            terminal.write(data.rstrip("\n"))

    def _flush_stderr(self, process: QProcess, terminal: "TerminalPane") -> None:
        data = bytes(process.readAllStandardError()).decode("utf-8", errors="replace")
        if data:
            terminal.write(data.rstrip("\n"))

    def _on_finished(self, exit_code: int, terminal: "TerminalPane") -> None:
        terminal.write(f"[exited with code {exit_code}]")
        self._process = None
        self._temp_dir = None

    def _on_error_occurred(self, error: QProcess.ProcessError, terminal: "TerminalPane") -> None:
        terminal.write(f"[process error: {error.name}]")

    def handle_input(self, text: str, terminal: "TerminalPane") -> None:
        if self._process is not None and self._process.state() == QProcess.ProcessState.Running:
            self._process.write((text + "\n").encode("utf-8"))
        else:
            terminal.write(f"> {text}")
