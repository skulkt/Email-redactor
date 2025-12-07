
from customtkinter import *
from PIL import Image

class App(CTk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.templates_menu_layout = CTkFrame(master=self, width=230)
        self.templates_menu_layout.pack_propagate(False)
        self.templates_menu_layout.pack(pady=(0, 0), fill="y", side="left")
        self.make_html_btn = CTkButton(master=self.templates_menu_layout, text="Make HTML", width=160)
        self.make_html_btn.pack(pady=(0, 10), side="bottom")
        self.add_template_btn = CTkButton(master=self.templates_menu_layout, text="Add template", width=160)
        self.add_template_btn.pack(pady=(0, 5), side="bottom")
        self.template_container = CTkFrame(master=self.templates_menu_layout, height=600, width=210)
        self.template_container.pack_propagate(False)
        self.template_container.pack(pady=(10, 10), expand=1, fill="y")
        self.editor_layout = CTkFrame(master=self)
        self.editor_layout.pack_propagate(False)
        self.editor_layout.pack(pady=(10, 10), expand=1, fill="both", padx=10)
        self.options_continer = CTkFrame(master=self.editor_layout, height=200)
        self.options_continer.pack_propagate(False)
        self.options_continer.pack(pady=(20, 10), expand=1, fill="both", padx=10, side="bottom")
        self.html_key_layout = CTkFrame(master=self.options_continer, height=70, width=0)
        self.html_key_layout.pack_propagate(False)
        self.html_key_layout.pack(pady=(15, 0), fill="x", padx=15)
        self.key_desc_lbl = CTkLabel(master=self.html_key_layout, text="HTML key:", height=28, font=CTkFont(size=14))
        self.key_desc_lbl.pack(padx=(15, 0), side="left")
        self.html_key_lbl = CTkLabel(master=self.html_key_layout, text="key", font=CTkFont(size=14))
        self.html_key_lbl.pack(padx=(10, 0), side="left")
        self.html_key_text = CTkTextbox(master=self.html_key_layout, )
        self.html_key_text.pack(padx=(50, 10), expand=1, fill="x", pady=10, side="left")
        self.key_option_btn = CTkButton(master=self.html_key_layout, text="Options", width=10)
        self.key_option_btn.pack(padx=(0, 10), fill="x", side="left")
        self.save_mode = CTkSwitch(master=self.editor_layout, text="Save preview")
        self.save_mode.pack(pady=(20, 0), padx=(10, 0), side="left")
        self.save_html_btn = CTkButton(master=self.editor_layout, text="Save")
        self.save_html_btn.pack(pady=(20, 0), padx=(20, 0), side="left")
        
set_default_color_theme("green")
root = App()
root.geometry("1200x700")
root.title("Email maker")
root.configure(fg_color=['gray92', 'gray14'])
root.mainloop()
            
