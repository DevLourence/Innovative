import customtkinter as ctk
from PIL import Image
import os
import sys

class LoadingScreen(ctk.CTkFrame):
    def __init__(self, master, on_complete, **kwargs):
        super().__init__(master, fg_color="#111216", **kwargs)
        self.on_complete = on_complete
        self.progress = 0
        self.setup_ui()
        self.animate()

    def resource_path(self, relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def setup_ui(self):
        # Center container
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        logo_path = self.resource_path(os.path.join("image", "icon.png"))
        if os.path.exists(logo_path):
            try:
                logo_image = Image.open(logo_path)
                logo_image.thumbnail((150, 150), Image.Resampling.LANCZOS)
                logo_ctk = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, 
                                       size=(logo_image.width, logo_image.height))
                self.logo_label = ctk.CTkLabel(self.container, image=logo_ctk, text="")
                self.logo_label.pack(pady=(0, 30))
            except:
                pass

        # App Name
        ctk.CTkLabel(
            self.container, 
            text="INNOVATIVE CUPPA", 
            font=("Helvetica", 24, "bold"),
            text_color="#D4A373"
        ).pack(pady=(0, 5))
        
        ctk.CTkLabel(
            self.container, 
            text="Initializing System...", 
            font=("Helvetica", 12),
            text_color="#666"
        ).pack(pady=(0, 40))

        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(
            self.container, 
            width=300, 
            height=4,
            fg_color="#1E1E2E",
            progress_color="#D4A373",
            corner_radius=2
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10)

        # Percentage label
        self.percent_label = ctk.CTkLabel(
            self.container, 
            text="0%", 
            font=("Helvetica", 10),
            text_color="#888"
        )
        self.percent_label.pack()

    def animate(self):
        if self.progress < 1.0:
            self.progress += 0.02
            self.progress_bar.set(self.progress)
            self.percent_label.configure(text=f"{int(self.progress * 100)}%")
            # Vary speed for a more "realistic" feel (Faster now)
            delay = 10 if self.progress < 0.3 else 20 if self.progress < 0.7 else 8
            self.after(delay, self.animate)
        else:
            self.after(500, self.on_complete)
