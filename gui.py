
# Custom Mini Program Interpreter
# Step 36: Complete GUI with Reliable Unsaved-File Detection

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re
import io
from pathlib import Path
from contextlib import redirect_stdout

from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer
from interpreter import Interpreter
from ast_viewer import format_ast


class MiniInterpreterGUI:

    def __init__(self, root):
        self.root = root
        self.current_file = None
        self.saved_content = ""
        self.is_dirty = False

        self.root.geometry("1150x800")
        self.root.minsize(850, 600)
        self.root.configure(bg="#1e1e1e")

        self.create_styles()
        self.create_header()
        self.create_editor()
        self.create_output_area()
        self.create_status_bar()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

        self.update_title()

    # ---------------------------------
    # STYLES
    # ---------------------------------

    def create_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background="#1e1e1e",
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background="#333333",
            foreground="white",
            padding=[15, 7]
        )

        style.map(
            "TNotebook.Tab",
            background=[("selected", "#007acc")],
            foreground=[("selected", "white")]
        )

    # ---------------------------------
    # HEADER
    # ---------------------------------

    def create_header(self):
        header = tk.Frame(
            self.root,
            bg="#252526",
            height=65
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="MINI INTERPRETER",
            bg="#252526",
            fg="white",
            font=("Segoe UI", 18, "bold")
        ).pack(side="left", padx=15, pady=15)

        self.create_button(header, "NEW", "#555555", self.new_file)
        self.create_button(header, "OPEN", "#555555", self.open_file)
        self.create_button(header, "SAVE", "#555555", self.save_file)
        self.create_button(header, "SAVE AS", "#555555", self.save_as_file)
        self.create_button(header, "CLEAR", "#444444", self.clear_editor)
        self.create_button(header, "▶ RUN", "#16825d", self.run_program)

    def create_button(self, parent, text, color, command):
        tk.Button(
            parent,
            text=text,
            bg=color,
            fg="white",
            activebackground="#007acc",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=7,
            command=command
        ).pack(side="right", padx=3, pady=15)

    # ---------------------------------
    # EDITOR
    # ---------------------------------

    def create_editor(self):
        editor_frame = tk.Frame(
            self.root,
            bg="#1e1e1e"
        )
        editor_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        tk.Label(
            editor_frame,
            text="SOURCE CODE EDITOR",
            bg="#1e1e1e",
            fg="#4fc1ff",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=5)

        code_frame = tk.Frame(
            editor_frame,
            bg="#252526"
        )
        code_frame.pack(fill="both", expand=True)

        self.line_numbers = tk.Text(
            code_frame,
            width=5,
            padx=8,
            pady=12,
            bg="#1e1e1e",
            fg="#858585",
            font=("Consolas", 12),
            relief="flat",
            state="disabled",
            takefocus=0,
            wrap="none"
        )
        self.line_numbers.pack(side="left", fill="y")

        self.editor = tk.Text(
            code_frame,
            height=15,
            bg="#252526",
            fg="#d4d4d4",
            insertbackground="white",
            font=("Consolas", 12),
            relief="flat",
            padx=12,
            pady=12,
            undo=True,
            wrap="none",
            tabs=("4c",)
        )
        self.editor.pack(side="left", fill="both", expand=True)

        self.scrollbar = ttk.Scrollbar(
            code_frame,
            orient="vertical",
            command=self.scroll_editor
        )
        self.scrollbar.pack(side="right", fill="y")

        self.editor.configure(
            yscrollcommand=self.on_editor_scroll
        )

        # Detect every text insertion or deletion.
        self.editor.bind(
            "<KeyRelease>",
            self.on_editor_change
        )

        self.editor.bind(
            "<<Paste>>",
            self.schedule_editor_update
        )

        self.editor.bind(
            "<<Cut>>",
            self.schedule_editor_update
        )

        self.editor.bind(
            "<ButtonRelease-1>",
            self.update_line_numbers
        )

        self.editor.bind(
            "<MouseWheel>",
            self.on_mouse_wheel
        )

        self.editor.bind(
            "<Configure>",
            self.update_line_numbers
        )

        # Syntax highlighting
        self.editor.tag_configure(
            "keyword", foreground="#569cd6"
        )
        self.editor.tag_configure(
            "number", foreground="#b5cea8"
        )
        self.editor.tag_configure(
            "string", foreground="#ce9178"
        )
        self.editor.tag_configure(
            "comment", foreground="#6a9955"
        )
        self.editor.tag_configure(
            "operator", foreground="#d4d4d4"
        )

        sample_code = '''// Mini Interpreter Demo

LET name = "Student";
LET marks = 85;

PRINT "Welcome to Mini Interpreter";
PRINT name;
PRINT marks;

IF marks >= 40 {
    PRINT "Result: PASS";
} ELSE {
    PRINT "Result: FAIL";
}

LET x = 1;

WHILE x <= 3 {
    PRINT x;
    LET x = x + 1;
}
'''

        self.editor.insert("1.0", sample_code)

        self.saved_content = sample_code
        self.is_dirty = False

        self.update_line_numbers()
        self.highlight_syntax()

    # ---------------------------------
    # UNSAVED CHANGE DETECTION
    # ---------------------------------

    def check_unsaved_changes(self):
        current_content = self.editor.get(
            "1.0",
            "end-1c"
        )

        self.is_dirty = (
            current_content != self.saved_content
        )

        self.update_title()

    def on_editor_change(self, event=None):
        self.update_line_numbers()
        self.highlight_syntax()
        self.check_unsaved_changes()

    def schedule_editor_update(self, event=None):
        self.root.after_idle(self.on_editor_change)

    def mark_as_saved(self):
        self.saved_content = self.editor.get(
            "1.0",
            "end-1c"
        )

        self.is_dirty = False
        self.update_title()

    def confirm_unsaved_changes(self):
        self.check_unsaved_changes()

        if not self.is_dirty:
            return True

        answer = messagebox.askyesnocancel(
            "Unsaved Changes",
            "Your program has unsaved changes.\n\n"
            "Do you want to save them?"
        )

        if answer is None:
            return False

        if answer is True:
            return self.save_file()

        return True

    # ---------------------------------
    # WINDOW TITLE
    # ---------------------------------

    def update_title(self):
        if self.current_file:
            filename = Path(self.current_file).name
        else:
            filename = "Untitled"

        if self.is_dirty:
            filename = "*" + filename

        self.root.title(
            f"{filename} - Mini Interpreter - Compiler Design Project"
        )

    # ---------------------------------
    # LINE NUMBERS
    # ---------------------------------

    def update_line_numbers(self, event=None):
        line_count = int(
            self.editor.index("end-1c").split(".")[0]
        )

        numbers = "\n".join(
            str(number)
            for number in range(1, line_count + 1)
        )

        self.line_numbers.config(state="normal")
        self.line_numbers.delete("1.0", "end")
        self.line_numbers.insert("1.0", numbers)
        self.line_numbers.config(state="disabled")

        self.line_numbers.yview_moveto(
            self.editor.yview()[0]
        )

    def on_editor_scroll(self, first, last):
        self.line_numbers.yview_moveto(float(first))
        self.scrollbar.set(first, last)

    def scroll_editor(self, *args):
        self.editor.yview(*args)
        self.line_numbers.yview_moveto(
            self.editor.yview()[0]
        )

    def on_mouse_wheel(self, event):
        self.root.after_idle(self.update_line_numbers)

    # ---------------------------------
    # SYNTAX HIGHLIGHTING
    # ---------------------------------

    def highlight_syntax(self):
        source = self.editor.get("1.0", "end-1c")

        for tag in (
            "keyword", "number", "string",
            "comment", "operator"
        ):
            self.editor.tag_remove(tag, "1.0", "end")

        patterns = {
            "keyword": r"\b(?:LET|PRINT|IF|ELSE|WHILE)\b",
            "number": r"\b\d+\b",
            "string": r'"(?:\\.|[^"\\])*"',
            "comment": r"//[^\n]*",
            "operator": r"==|!=|<=|>=|[+\-*/=<>!]"
        }

        matches = []

        for tag, pattern in patterns.items():
            for match in re.finditer(pattern, source):
                matches.append(
                    (match.start(), match.end(), tag)
                )

        protected = [
            (start, end)
            for start, end, tag in matches
            if tag in ("string", "comment")
        ]

        for start, end, tag in matches:
            if tag not in ("string", "comment"):
                overlaps = any(
                    start < protected_end
                    and end > protected_start
                    for protected_start, protected_end in protected
                )

                if overlaps:
                    continue

            self.editor.tag_add(
                tag,
                f"1.0 + {start} chars",
                f"1.0 + {end} chars"
            )

    # ---------------------------------
    # FILE MANAGEMENT
    # ---------------------------------

    def new_file(self):
        if not self.confirm_unsaved_changes():
            return

        self.editor.delete("1.0", "end")
        self.current_file = None

        self.clear_outputs()
        self.mark_as_saved()
        self.update_line_numbers()
        self.highlight_syntax()

    def open_file(self):
        if not self.confirm_unsaved_changes():
            return

        filename = filedialog.askopenfilename(
            title="Open Mini Program",
            filetypes=[
                ("Mini Program", "*.mini"),
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )

        if not filename:
            return

        try:
            source = Path(filename).read_text(
                encoding="utf-8"
            )

            self.editor.delete("1.0", "end")
            self.editor.insert("1.0", source)

            self.current_file = filename

            self.mark_as_saved()
            self.clear_outputs()
            self.update_line_numbers()
            self.highlight_syntax()

            messagebox.showinfo(
                "File Opened",
                f"Successfully opened:\n{filename}"
            )

        except OSError as error:
            messagebox.showerror(
                "Open Error",
                str(error)
            )

    def save_file(self):
        if self.current_file is None:
            return self.save_as_file()

        try:
            source = self.editor.get(
                "1.0",
                "end-1c"
            )

            Path(self.current_file).write_text(
                source,
                encoding="utf-8"
            )

            self.mark_as_saved()

            messagebox.showinfo(
                "Saved",
                "File saved successfully!"
            )

            return True

        except OSError as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )
            return False

    def save_as_file(self):
        filename = filedialog.asksaveasfilename(
            title="Save Mini Program",
            defaultextension=".mini",
            filetypes=[
                ("Mini Program", "*.mini"),
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )

        if not filename:
            return False

        previous_file = self.current_file
        self.current_file = filename

        if self.save_file():
            return True

        self.current_file = previous_file
        self.update_title()
        return False

    # ---------------------------------
    # OUTPUT AREA
    # ---------------------------------

    def create_output_area(self):
        output_frame = tk.Frame(
            self.root,
            bg="#1e1e1e"
        )

        output_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=5
        )

        tk.Label(
            output_frame,
            text="COMPILER OUTPUT",
            bg="#1e1e1e",
            fg="#4fc1ff",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=5)

        self.tabs = ttk.Notebook(output_frame)
        self.tabs.pack(fill="both", expand=True)

        self.output_tab = self.create_tab("Output")
        self.ast_tab = self.create_tab("AST Viewer")
        self.symbol_tab = self.create_tab("Symbol Table")
        self.error_tab = self.create_tab("Errors")

    def create_tab(self, name):
        frame = tk.Frame(
            self.tabs,
            bg="#252526"
        )

        self.tabs.add(frame, text=name)

        text_widget = tk.Text(
            frame,
            bg="#252526",
            fg="#d4d4d4",
            font=("Consolas", 11),
            relief="flat",
            padx=10,
            pady=10,
            wrap="word",
            state="disabled"
        )

        text_widget.pack(
            fill="both",
            expand=True
        )

        return text_widget

    def write_text(self, widget, content):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.config(state="disabled")

    def clear_outputs(self):
        self.write_text(self.output_tab, "")
        self.write_text(self.ast_tab, "")
        self.write_text(self.symbol_tab, "")
        self.write_text(self.error_tab, "")

    # ---------------------------------
    # RUN PROGRAM
    # ---------------------------------

    def run_program(self):
        source = self.editor.get(
            "1.0",
            "end-1c"
        )

        self.clear_outputs()

        try:
            # Phase 1: Lexical Analysis
            tokens = tokenize(source)

            # Phase 2: Syntax Analysis
            parser = Parser(tokens)
            ast = parser.parse_program()

            # Phase 3: Semantic Analysis
            analyzer = SemanticAnalyzer()
            analyzer.analyze(ast)

            # Phase 4: Execution
            interpreter = Interpreter()

            output = io.StringIO()

            with redirect_stdout(output):
                interpreter.execute(ast)

            result = output.getvalue()

            if not result:
                result = "Program executed successfully.\n"

            self.write_text(self.output_tab, result)
            self.write_text(self.ast_tab, format_ast(ast))

            symbol_data = (
                "VARIABLE".ljust(25)
                + "VALUE\n"
                + "-" * 45
                + "\n"
            )

            for name, value in interpreter.variables.items():
                symbol_data += (
                    str(name).ljust(25)
                    + str(value)
                    + "\n"
                )

            if not interpreter.variables:
                symbol_data = "No variables declared."

            self.write_text(self.symbol_tab, symbol_data)

            self.write_text(
                self.error_tab,
                "No errors found.\nCompilation successful!"
            )

            self.tabs.select(self.output_tab)

        except (
            SyntaxError,
            NameError,
            ValueError,
            TypeError,
            ZeroDivisionError
        ) as error:

            self.write_text(
                self.error_tab,
                f"COMPILER ERROR:\n\n{error}"
            )

            self.tabs.select(self.error_tab)

    # ---------------------------------
    # CLEAR EDITOR
    # ---------------------------------

    def clear_editor(self):
        if not self.confirm_unsaved_changes():
            return

        self.editor.delete("1.0", "end")
        self.current_file = None

        self.clear_outputs()
        self.mark_as_saved()
        self.update_line_numbers()
        self.highlight_syntax()

    # ---------------------------------
    # CLOSE APPLICATION
    # ---------------------------------

    def close_application(self):
        if self.confirm_unsaved_changes():
            self.root.destroy()

    # ---------------------------------
    # STATUS BAR
    # ---------------------------------

    def create_status_bar(self):
        status = tk.Label(
            self.root,
            text="Mini Interpreter | Python | Compiler Design Project",
            bg="#007acc",
            fg="white",
            font=("Segoe UI", 9),
            anchor="w",
            padx=10
        )

        status.pack(fill="x", side="bottom")


# ---------------------------------
# START APPLICATION
# ---------------------------------

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniInterpreterGUI(root)
    root.mainloop()
