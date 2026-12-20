import os
import re
import sys
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import customtkinter as ctk

APP_NAME = "Pawno Glossy"
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def resource_path(relative):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return root / relative


class PawnoGlossy(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1180x760")
        self.minsize(850, 560)
        self.configure(fg_color="#080f1d")
        self.current_file = None
        self._highlight_job = None
        self._build_ui()
        self._set_editor_text("// Добро пожаловать в Pawno Glossy\n// Создайте новый файл или откройте существующий .pwn\n\n#include <a_samp>\n\npublic OnGameModeInit()\n{\n    print(\"Pawno Glossy готов к работе!\");\n    return 1;\n}\n")
        self._refresh_title()

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="#111d31", corner_radius=18, border_width=1, border_color="#29496c")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=14, pady=(14, 9))
        header.grid_columnconfigure(1, weight=1)
        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.grid(row=0, column=0, padx=16, pady=12, sticky="w")
        ctk.CTkLabel(brand, text="◆", text_color="#55c8ff", font=ctk.CTkFont(size=22, weight="bold")).pack(side="left", padx=(0, 9))
        ctk.CTkLabel(brand, text="PAWNO", text_color="#f2f7ff", font=ctk.CTkFont(size=19, weight="bold")).pack(side="left")
        ctk.CTkLabel(brand, text="GLOSSY", text_color="#69caff", font=ctk.CTkFont(size=10, weight="bold")).pack(side="left", padx=(8, 0), pady=(6, 0))
        toolbar = ctk.CTkFrame(header, fg_color="transparent")
        toolbar.grid(row=0, column=1, padx=12, pady=10, sticky="e")
        self._gloss_button(toolbar, "＋  Новый", self.new_file, "#176b9c").pack(side="left", padx=4)
        self._gloss_button(toolbar, "Открыть", self.open_file, "#20547d").pack(side="left", padx=4)
        self._gloss_button(toolbar, "Сохранить", self.save_file, "#20547d").pack(side="left", padx=4)
        self._gloss_button(toolbar, "▶  Compile", self.compile_file, "#087c9c", primary=True).pack(side="left", padx=4)

        sidebar = ctk.CTkFrame(self, fg_color="#101a2b", corner_radius=18, border_width=1, border_color="#233c5a", width=220)
        sidebar.grid(row=1, column=0, sticky="nsw", padx=(14, 8), pady=(0, 14))
        sidebar.grid_propagate(False)
        ctk.CTkLabel(sidebar, text="WORKSPACE", text_color="#6fa8cc", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=16, pady=(17, 8))
        ctk.CTkLabel(sidebar, text="Файлы проекта", text_color="#e4f1ff", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=16, pady=(0, 9))
        self.file_list = tk.Listbox(sidebar, bg="#0c1524", fg="#c9def1", selectbackground="#15577d", selectforeground="#ffffff", relief="flat", highlightthickness=1, highlightbackground="#29415e", activestyle="none", font=("Segoe UI", 10))
        self.file_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.file_list.bind("<Double-Button-1>", self._open_selected)
        ctk.CTkLabel(sidebar, text="PAWN COMPILER", text_color="#6fa8cc", font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=16, pady=(4, 5))
        ctk.CTkLabel(sidebar, text="Оригинальный SA-MP", text_color="#b6cce0", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=16, pady=(0, 14))

        main = ctk.CTkFrame(self, fg_color="#0d1728", corner_radius=18, border_width=1, border_color="#29415e")
        main.grid(row=1, column=1, sticky="nsew", padx=(0, 14), pady=(0, 14))
        main.grid_rowconfigure(1, weight=1)
        main.grid_columnconfigure(0, weight=1)
        tabbar = ctk.CTkFrame(main, fg_color="#14243a", corner_radius=12)
        tabbar.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        self.tab_label = ctk.CTkLabel(tabbar, text="●  untitled.pwn", text_color="#d9efff", font=ctk.CTkFont(size=12, weight="bold"))
        self.tab_label.pack(side="left", padx=14, pady=9)
        ctk.CTkLabel(tabbar, text="PAWN", text_color="#4f9bc8", font=ctk.CTkFont(size=10, weight="bold")).pack(side="right", padx=14)

        editor_shell = ctk.CTkFrame(main, fg_color="#091321", corner_radius=13, border_width=1, border_color="#1f3854")
        editor_shell.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))
        editor_shell.grid_rowconfigure(0, weight=1)
        editor_shell.grid_columnconfigure(0, weight=1)
        self.editor = ctk.CTkTextbox(editor_shell, fg_color="#091321", text_color="#d8e7f5", font=ctk.CTkFont(family="Consolas", size=13), corner_radius=12, border_width=0, wrap="none", undo=True, activate_scrollbars=True)
        self.editor.grid(row=0, column=0, sticky="nsew", padx=7, pady=7)
        self.text = self.editor._textbox
        self.text.configure(insertbackground="#80d8ff", selectbackground="#174e72", padx=12, pady=12, tabs=(32,))
        self.text.bind("<KeyRelease>", self._schedule_highlight)
        self.text.bind("<Control-s>", lambda e: self.save_file())
        self.text.bind("<Control-o>", lambda e: self.open_file())
        self.text.bind("<Control-n>", lambda e: self.new_file())
        self.text.bind("<F5>", lambda e: self.compile_file())
        self._configure_tags()

        output_head = ctk.CTkFrame(main, fg_color="transparent")
        output_head.grid(row=2, column=0, sticky="ew", padx=14)
        ctk.CTkLabel(output_head, text="OUTPUT / COMPILER LOG", text_color="#6fa8cc", font=ctk.CTkFont(size=10, weight="bold")).pack(side="left", pady=(0, 5))
        self.output = ctk.CTkTextbox(main, height=105, fg_color="#08111e", text_color="#a9c5dc", font=ctk.CTkFont(family="Consolas", size=11), corner_radius=12, border_width=1, border_color="#1f3854")
        self.output.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 12))
        self.output.configure(state="disabled")

        self.status = ctk.CTkLabel(self, text="Ready  •  F5 Compile  •  Ctrl+S Save", text_color="#7796b3", font=ctk.CTkFont(size=10))
        self.status.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 7))
        self._populate_files()

    def _gloss_button(self, parent, text, command, color, primary=False):
        return ctk.CTkButton(parent, text=text, command=command, height=36, corner_radius=11,
            fg_color=color, hover_color="#2997c5" if primary else "#2c6e99",
            border_width=1, border_color="#64c9f4" if primary else "#426f94",
            text_color="#ffffff", font=ctk.CTkFont(size=11, weight="bold"))

    def _configure_tags(self):
        self.text.tag_configure("keyword", foreground="#66c8ff")
        self.text.tag_configure("directive", foreground="#d7a6ff")
        self.text.tag_configure("string", foreground="#a8df9b")
        self.text.tag_configure("comment", foreground="#718da5")
        self.text.tag_configure("number", foreground="#ffc477")

    def _set_editor_text(self, value):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", value)
        self._highlight()

    def _schedule_highlight(self, _event=None):
        if self._highlight_job:
            self.after_cancel(self._highlight_job)
        self._highlight_job = self.after(180, self._highlight)

    def _highlight(self):
        self._highlight_job = None
        for tag in ("keyword", "directive", "string", "comment", "number"):
            self.text.tag_remove(tag, "1.0", "end")
        source = self.text.get("1.0", "end-1c")
        patterns = {
            "comment": r"//[^\n]*|/\*[\s\S]*?\*/",
            "string": r'"(?:\\.|[^"\\])*"',
            "directive": r"#\w+",
            "keyword": r"\b(?:public|stock|static|forward|native|new|const|enum|if|else|while|for|do|return|switch|case|break|continue|sizeof|true|false)\b",
            "number": r"\b\d+(?:\.\d+)?\b",
        }
        for tag, pattern in patterns.items():
            for match in re.finditer(pattern, source):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                self.text.tag_add(tag, start, end)

    def _refresh_title(self):
        name = self.current_file.name if self.current_file else "untitled.pwn"
        self.title(f"{name} — {APP_NAME}")
        self.tab_label.configure(text=f"●  {name}")

    def _populate_files(self):
        self.file_list.delete(0, "end")
        root = resource_path("pawno")
        if root.exists():
            for item in sorted(root.glob("*.pwn")):
                self.file_list.insert("end", item.name)

    def _open_selected(self, _event=None):
        selection = self.file_list.curselection()
        if selection:
            self._load_file(resource_path("pawno") / self.file_list.get(selection[0]))

    def new_file(self):
        self.current_file = None
        self._set_editor_text("")
        self._refresh_title()
        self.status.configure(text="Новый файл")

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Pawn source", "*.pwn;*.inc"), ("All files", "*.*")])
        if path:
            self._load_file(Path(path))

    def _load_file(self, path):
        try:
            self._set_editor_text(path.read_text(encoding="utf-8-sig", errors="replace"))
            self.current_file = path
            self._refresh_title()
            self.status.configure(text=f"Открыт: {path}")
        except OSError as exc:
            messagebox.showerror("Pawno Glossy", str(exc))

    def save_file(self):
        if self.current_file is None:
            name = filedialog.asksaveasfilename(defaultextension=".pwn", filetypes=[("Pawn source", "*.pwn"), ("All files", "*.*")])
            if not name:
                return
            self.current_file = Path(name)
        try:
            self.current_file.write_text(self.text.get("1.0", "end-1c"), encoding="utf-8")
            self._refresh_title()
            self.status.configure(text=f"Сохранено: {self.current_file}")
            self._populate_files()
        except OSError as exc:
            messagebox.showerror("Pawno Glossy", str(exc))

    def _append_output(self, value):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", value)
        self.output.configure(state="disabled")

    def compile_file(self):
        if self.current_file is None:
            self.save_file()
        if self.current_file is None or not self.current_file.exists():
            return
        compiler = resource_path("pawno/pawncc.exe")
        includes = resource_path("pawno/include")
        if not compiler.exists():
            self._append_output("ERROR: pawncc.exe не найден в комплекте приложения.")
            return
        command = [str(compiler), str(self.current_file), f"-i{includes}"]
        self.status.configure(text="Компиляция...")
        try:
            result = subprocess.run(command, cwd=str(compiler.parent), capture_output=True, text=True, errors="replace", timeout=90)
            log = (result.stdout or "") + (result.stderr or "")
            if not log.strip():
                log = "Компилятор завершил работу. Проверьте наличие .amx рядом с исходником."
            self._append_output(log.strip())
            self.status.configure(text="Компиляция завершена" if result.returncode == 0 else f"Компиляция завершилась с кодом {result.returncode}")
        except Exception as exc:
            self._append_output(f"Ошибка запуска компилятора: {exc}")
            self.status.configure(text="Ошибка компиляции")


if __name__ == "__main__":
    PawnoGlossy().mainloop()
