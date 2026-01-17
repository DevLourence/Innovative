import customtkinter as ctk
from PIL import Image
import os
import sys

class LandingPage(ctk.CTkFrame):
    def __init__(self, master, on_navigate, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_navigate = on_navigate
        self.setup_ui()
    
    def resource_path(self, relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

    def setup_ui(self):
        # Main container - centered and sized to fit without scrolling
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Logo container
        logo_container = ctk.CTkFrame(container, fg_color="transparent")
        logo_container.pack(pady=(0, 10))
        
        # Logo - smaller for compact window
        logo_path = self.resource_path(os.path.join("image", "logo.png"))
        if os.path.exists(logo_path):
            try:
                logo_image = Image.open(logo_path)
                # Compact size - 200x200px
                logo_image.thumbnail((200, 200), Image.Resampling.LANCZOS)
                logo_ctk = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, 
                                       size=(logo_image.width, logo_image.height))
                logo_label = ctk.CTkLabel(logo_container, image=logo_ctk, text="")
                logo_label.pack()
            except Exception as e:
                # Fallback if logo can't be loaded
                ctk.CTkLabel(logo_container, text="📦", font=("Arial", 50)).pack()
        else:
            # Fallback if logo doesn't exist
            ctk.CTkLabel(logo_container, text="📦", font=("Arial", 50)).pack()
        
        # Welcome text - compact
        welcome_frame = ctk.CTkFrame(container, fg_color="#1E1E2E", corner_radius=8)
        welcome_frame.pack(pady=(0, 10), padx=30)
        
        ctk.CTkLabel(
            welcome_frame, 
            text="INVENTORY MANAGEMENT SYSTEM", 
            font=("Helvetica", 16, "bold"),
            text_color="#D4A373"
        ).pack(pady=(12, 4), padx=25)
        
        ctk.CTkLabel(
            welcome_frame, 
            text="Manage your inventory with precision", 
            font=("Helvetica", 9),
            text_color="#888"
        ).pack(pady=(0, 12), padx=25)
        
        # Quick action buttons - compact
        buttons_frame = ctk.CTkFrame(container, fg_color="transparent")
        buttons_frame.pack(pady=(0, 8))
        
        # Daily Logs button
        ctk.CTkButton(
            buttons_frame,
            text="📊 DAILY LOGS",
            command=lambda: self.on_navigate("daily"),
            width=220,
            height=38,
            font=("Helvetica", 12, "bold"),
            fg_color="#2B6CB0",
            hover_color="#1E5A8E",
            corner_radius=8
        ).pack(pady=4)
        
        # Monthly Reports button
        ctk.CTkButton(
            buttons_frame,
            text="📈 MONTHLY REPORTS",
            command=lambda: self.on_navigate("monthly"),
            width=220,
            height=38,
            font=("Helvetica", 12, "bold"),
            fg_color="#2F855A",
            hover_color="#22543D",
            corner_radius=8
        ).pack(pady=4)
        
        # Settings button
        ctk.CTkButton(
            buttons_frame,
            text="⚙️ SETTINGS",
            command=lambda: self.on_navigate("settings"),
            width=220,
            height=38,
            font=("Helvetica", 12, "bold"),
            fg_color="#4A5568",
            hover_color="#2D3748",
            corner_radius=8
        ).pack(pady=4)
        
        # Footer - minimal
        footer = ctk.CTkLabel(
            container, 
            text="Professional Inventory Management", 
            font=("Helvetica", 7),
            text_color="#555"
        )
        footer.pack(pady=(8, 0))



