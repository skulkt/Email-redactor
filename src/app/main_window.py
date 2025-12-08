import re
import openpyxl
import requests

from customtkinter import *
from customtkinter import CTkScrollableFrame
from tkinter import messagebox
from htmlmin import minify

from persistance import (
    save_template_to_db,
    save_options_to_db,
    get_template_options_from_db,
    get_template_keys_from_db,
    get_templates,
)

from dto import *

APP_NAME = "Email Redactor"


class App(CTk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        window_width = 1200
        window_height = 700

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)

        self.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.title(APP_NAME)
        self.configure(fg_color=["gray92", "gray14"])

        # Template menu
        self.templates_menu_layout = CTkFrame(master=self, width=230)
        self.templates_menu_layout.pack_propagate(False)
        self.templates_menu_layout.pack(pady=(0, 0), fill="y", side="left")

        self.make_html_btn = CTkButton(
            master=self.templates_menu_layout,
            text="Собрать HTML",
            width=160,
            command=self.make_html_clicked,
        )
        self.make_html_btn.pack(pady=(0, 10), side="bottom")

        self.add_template_btn = CTkButton(
            master=self.templates_menu_layout,
            text="Добавить шаблон",
            width=160,
            command=self.add_template_clicked,
        )
        self.add_template_btn.pack(pady=(0, 5), side="bottom")

        self.template_container = CTkScrollableFrame(
            master=self.templates_menu_layout, height=600, width=210
        )
        self.template_container.pack(pady=(10, 10), expand=1, fill="y")

        # Editor menu
        self.editor_layout = CTkFrame(master=self)
        self.editor_layout.pack_propagate(False)
        self.editor_layout.pack(pady=(10, 10), expand=1, fill="both", padx=10)

        self.options_container = CTkScrollableFrame(
            master=self.editor_layout, height=200
        )
        self.options_container.pack(
            pady=(20, 10), expand=1, fill="both", padx=10, side="bottom"
        )

        self.save_mode = CTkSwitch(
            master=self.editor_layout, text="Сохранить в виде HTML", state="disabled"
        )
        self.save_mode.pack(pady=(20, 0), padx=(10, 0), side="left")

        self.phishing_switch = CTkSwitch(
            master=self.editor_layout, text="Фишинг", state="disabled"
        )
        self.phishing_switch.pack(pady=(20, 0), padx=(10, 0), side="left")

        self.save_html_btn = CTkButton(
            master=self.editor_layout,
            text="Сохранить",
            state="disabled",
            command=self.save_html_clicked,
        )
        self.save_html_btn.pack(pady=(20, 0), padx=(20, 0), side="left")

        self.add_template_options_btn = CTkButton(
            master=self.editor_layout,
            text="Добавить варианты",
            width=100,
            command=self.add_template_options_clicked,
            state="disabled",
        )
        self.add_template_options_btn.pack(pady=(20, 0), padx=(0, 20), side="right")

        self.selected_template_id = None
        self.template_options = None
        self.template_keys = None
        self.template_html = None
        self.template_name = None

        self.render_templates()

    def add_template_clicked(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("HTML files", "*.html")], title="Select HTML template"
        )

        if not file_path:
            return

        name = os.path.splitext(os.path.basename(file_path))[0]

        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()

        keys = self._extract_keys(html)

        save_template_to_db(name, html, keys)
        self.render_templates()

    def _extract_keys(self, html: str) -> str:
        found = re.findall(r"\{\{\s*(.*?)\s*\}\}", html)
        return ",".join(found)

    def render_templates(self):
        for widget in self.template_container.winfo_children():
            widget.destroy()

        templates = get_templates()

        for tid, name, html in templates:
            btn = CTkButton(
                master=self.template_container,
                text=name,
                anchor="w",
                command=lambda t_id=tid: self.on_template_selected(t_id, name, html),
            )
            btn.pack(
                fill="x",
                pady=5,
                padx=10,
            )

    def make_html_clicked(self):
        if (
            not hasattr(self, "selected_template_id")
            or self.selected_template_id is None
        ):
            messagebox.showerror(title="Ошибка", message="Не выбран шаблон")
            return

        if not isinstance(self.template_keys, list):
            messagebox.showerror(title="Ошибка", message="Проблема с ключами шаблона")
            return

        for widget in self.options_container.winfo_children():
            widget.destroy()

        for key in self.template_keys:
            html_key_layout = CTkFrame(
                master=self.options_container, height=70, width=0
            )
            html_key_layout.pack_propagate(False)
            html_key_layout.pack(pady=(15, 0), fill="x", padx=15)

            key_desc_lbl = CTkLabel(
                master=html_key_layout,
                text="Ключ шаблона:",
                height=28,
                font=CTkFont(size=14),
            )
            key_desc_lbl.pack(padx=(15, 0), side="left")

            html_key_lbl = CTkLabel(
                master=html_key_layout, text=key, font=CTkFont(size=14)
            )
            html_key_lbl.pack(padx=(10, 0), side="left")

            html_key_text = CTkTextbox(
                master=html_key_layout,
            )
            html_key_text.pack(padx=(50, 10), expand=1, fill="x", pady=10, side="left")

            key_option_btn = CTkButton(
                master=html_key_layout,
                text="Варианты текста",
                width=10,
                command=lambda txt_widget=html_key_text: self.open_option_window(
                    txt_widget
                ),
            )
            key_option_btn.pack(padx=(0, 10), fill="x", side="left")

        self.save_html_btn.configure(state="normal")
        self.save_mode.configure(state="normal")
        self.add_template_options_btn.configure(state="normal")
        self.phishing_switch.configure(state="normal")

    def on_template_selected(self, template_id, name, html):
        self.selected_template_id = template_id
        self.template_options = get_template_options_from_db(template_id)
        self.template_keys = get_template_keys_from_db(template_id)
        self.template_html = html
        self.template_name = name

        self.title(f"{APP_NAME} - выбран шаблон: {self.template_name}")

    def add_template_options_clicked(self):
        if (
            not hasattr(self, "selected_template_id")
            or self.selected_template_id is None
        ):
            messagebox.showerror(title="Ошибка", message="Не выбран шаблон")
            return

        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx")], title="Select Excel file"
        )

        if not file_path:
            return

        wb = openpyxl.load_workbook(file_path)
        sheet = wb.active

        options = []
        for row in sheet.iter_rows(values_only=True):
            options.append(row[0] if row[0] is not None else "")

        save_options_to_db(options, self.selected_template_id)

        self.template_options = get_template_options_from_db(self.selected_template_id)

    def open_option_window(self, html_key_text):
        if not hasattr(self, "template_options") or not self.template_options:
            messagebox.showerror(title="Ошибка", message="Нет вариантов для выбора")
            return

        option_window = CTkToplevel(self)
        option_window.title("Выбор варианта")

        option_window.transient(self)
        option_window.grab_set()
        option_window.focus()

        window_width = 800
        window_height = 600

        screen_width = option_window.winfo_screenwidth()
        screen_height = option_window.winfo_screenheight()

        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)

        option_window.geometry(f"{window_width}x{window_height}+{x}+{y}")

        scroll_container = CTkScrollableFrame(option_window)
        scroll_container.pack(expand=1, fill="both", padx=10, pady=10)

        for option_text in self.template_options:
            row_frame = CTkFrame(scroll_container)
            row_frame.pack(fill="x", pady=5)

            lbl = CTkLabel(row_frame, text=option_text, anchor="w")
            lbl.pack(side="left", expand=1, fill="x")

            btn = CTkButton(
                row_frame,
                text="Выбрать",
                width=80,
                command=lambda text=option_text: self.select_option(
                    text, html_key_text, option_window
                ),
            )
            btn.pack(side="right")

    def select_option(self, text, html_key_text_widget, window):
        html_key_text_widget.delete("1.0", "end")
        html_key_text_widget.insert("1.0", text)
        window.destroy()

    def save_html_clicked(self):
        if (
            not hasattr(self, "selected_template_id")
            or self.selected_template_id is None
        ):
            messagebox.showerror(title="Ошибка", message="Не выбран шаблон")
            return

        is_html_save: bool = bool(self.save_mode.get())

        if is_html_save:
            templates_path = "rendered_templates"
            os.makedirs(templates_path, exist_ok=True)

            rendered_html = self._render_html()

            save_path = os.path.join(templates_path, f"{self.template_name}.html")
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(rendered_html)

            messagebox.showinfo(title="Готово", message=f"Файл сохранён:\n{save_path}")
        else:
            url = f"http://localhost:8052/api/v1/lessons/content/"
            items = [{
                "is_phishing": bool(self.phishing_switch.get()),
                "html": minify(self._render_html(), remove_comments=True, remove_empty_space=True)
            }]

            options = ContentOptions(options=items)

            game_content = GameContentDto(data=options, type="PHISHING")

            result = requests.post(url=url ,data=game_content.model_dump_json(), headers={"Content-Type": "application/json"})

            try:
                result.raise_for_status()
            except requests.exceptions.HTTPError:
                messagebox.showerror(title="Ошибка", message=f"Код: {result.status_code}")


            messagebox.showinfo(title="Успех", message="Контент сохранён")


    def _render_html(self):
        key_value_dict = {}

        for html_key_layout in self.options_container.winfo_children():
            labels = [
                w
                for w in html_key_layout.winfo_children()
                if isinstance(w, CTkLabel)
            ]
            textboxes = [
                w
                for w in html_key_layout.winfo_children()
                if isinstance(w, CTkTextbox)
            ]

            if labels and textboxes:
                key_text = labels[1].cget("text")
                value_text = textboxes[0].get("1.0", "end").strip()
                key_value_dict[key_text] = value_text

        rendered_html = self.template_html

        for key, value in key_value_dict.items():
            pattern = r"\{\{\s*" + re.escape(key) + r"\s*\}\}"
            rendered_html = re.sub(pattern, value, rendered_html)

        return rendered_html


set_default_color_theme("green")
