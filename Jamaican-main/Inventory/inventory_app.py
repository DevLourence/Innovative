import customtkinter as ctk
from tkinter import ttk, messagebox
import threading
import json
import urllib.request
import urllib.error

import sys
import os

# Local imports
from daily_view import DailyFrame
from monthly_view import MonthlyFrame
from landing_page import LandingPage
from loading_screen import LoadingScreen
from auto_rollover import check_and_rollover

class InventoryApp(ctk.CTk):
    def resource_path(self, relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def __init__(self):
        super().__init__()

        self.title("Innovative Cuppa Inventory")
        
        # Set window icon
        icon_path = self.resource_path(os.path.join("image", "icon.ico"))
        if os.path.exists(icon_path):
            self.after(200, lambda: self.iconbitmap(icon_path))
        
        # --- WINDOW SETUP - Full Screen / Maximized ---
        self.after(0, lambda: self.state('zoomed'))
        self.minsize(1100, 700) 
        self.configure(fg_color="#111216")

        self.BASE_URL = "https://cpitpjkvthdhkvtauypf.supabase.co/rest/v1"
        self.HEADERS = {
            "apikey": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNwaXRwamt2dGhkaGt2dGF1eXBmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njc3NzExMzMsImV4cCI6MjA4MzM0NzEzM30.6JxKNIt22ttDmn06WZkimKCWQ6AOlLm_sbFRoj2OYJk",
            "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNwaXRwamt2dGhkaGt2dGF1eXBmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njc3NzExMzMsImV4cCI6MjA4MzM0NzEzM30.6JxKNIt22ttDmn06WZkimKCWQ6AOlLm_sbFRoj2OYJk",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }

        # Show Loading Screen
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.loading_screen = LoadingScreen(self, self.start_app)
        self.loading_screen.grid(row=0, column=0, sticky="nsew")

    def start_app(self):
        # Remove loading screen
        self.loading_screen.destroy()
        
        # Setup Main UI Grid
        self.grid_columnconfigure(0, minsize=280, weight=0)  # Sidebar width
        self.grid_columnconfigure(1, weight=1)    
        self.grid_rowconfigure(0, weight=1)

        self.setup_sidebar()

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)

        self.landing_page = LandingPage(self.container, self.navigate_from_landing)
        self.daily_view = DailyFrame(self.container, self.BASE_URL, self.HEADERS)
        self.monthly_view = MonthlyFrame(self.container, self.BASE_URL, self.HEADERS)
        
        # Perform automatic daily rollover
        self.perform_auto_rollover()
        
        self.show_landing()

    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=280, fg_color="#111216", corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(1, weight=1)  # Make content area expandable

        # --- TOP SECTION: Navigation ---
        nav_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_container.pack(fill="x", pady=(0, 10))

        # HOME BUTTON
        ctk.CTkButton(
            nav_container, 
            text="🏠 HOME", 
            command=self.show_landing,
            fg_color="#1E1E2E", 
            hover_color="#2D3748",
            height=42,
            font=("Helvetica", 13, "bold"),
            corner_radius=8
        ).pack(fill="x", padx=15, pady=(15, 8))

        # Separator
        separator1 = ctk.CTkFrame(nav_container, height=2, fg_color="#2D3748")
        separator1.pack(fill="x", padx=25, pady=8)

        # Navigation buttons
        ctk.CTkButton(
            nav_container,
            text="📊 DAILY LOGS",
            command=self.show_daily,
            fg_color="#2B6CB0",
            hover_color="#1E5A8E",
            height=40,
            font=("Helvetica", 12, "bold"),
            corner_radius=8
        ).pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            nav_container,
            text="📈 MONTHLY REPORT",
            command=self.show_monthly,
            fg_color="#2F855A",
            hover_color="#22543D",
            height=40,
            font=("Helvetica", 12, "bold"),
            corner_radius=8
        ).pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            nav_container,
            text="⚙️ SETTINGS",
            command=self.show_settings,
            fg_color="#4A5568",
            hover_color="#2D3748",
            height=40,
            font=("Helvetica", 12, "bold"),
            corner_radius=8
        ).pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(
            nav_container,
            text="🔄 NEW DAY ROLLOVER",
            command=self.manual_rollover,
            fg_color="#9F7AEA",
            hover_color="#805AD5",
            height=40,
            font=("Helvetica", 12, "bold"),
            corner_radius=8
        ).pack(fill="x", padx=15, pady=5)

        # Separator
        separator2 = ctk.CTkFrame(nav_container, height=2, fg_color="#2D3748")
        separator2.pack(fill="x", padx=25, pady=12)

        # --- MIDDLE SECTION: Dynamic Controls Frame ---
        self.controls_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.controls_container.pack(fill="both", expand=True, pady=(5, 0))

        # --- DAILY INPUTS FRAME ---
        self.daily_inputs_frame = ctk.CTkFrame(self.controls_container, fg_color="transparent")
        
        # Section Title
        title_frame = ctk.CTkFrame(self.daily_inputs_frame, fg_color="#1E1E2E", corner_radius=8)
        title_frame.pack(fill="x", padx=15, pady=(5, 10))
        ctk.CTkLabel(
            title_frame,
            text="DAILY OPERATIONS",
            font=("Helvetica", 11, "bold"),
            text_color="#D4A373"
        ).pack(pady=8)

        # Add Quantity Button
        ctk.CTkButton(
            self.daily_inputs_frame,
            text="+ ADD STOCK",
            command=lambda: self.show_action_dialog("add"),
            fg_color="#00D1FF",
            hover_color="#00B4DB",
            height=45,
            font=("Helvetica", 12, "bold"),
            text_color="#000",
            corner_radius=8
        ).pack(fill="x", padx=15, pady=5)

        # Out Quantity Button
        ctk.CTkButton(
            self.daily_inputs_frame,
            text="- REMOVE STOCK",
            command=lambda: self.show_action_dialog("out"),
            fg_color="#FF5F5F",
            hover_color="#E54E4E",
            height=45,
            font=("Helvetica", 12, "bold"),
            text_color="#000",
            corner_radius=8
        ).pack(fill="x", padx=15, pady=5)

        # Manage Products Button
        ctk.CTkButton(
            self.daily_inputs_frame,
            text="📦 PRODUCT MANAGER",
            command=lambda: self.show_action_dialog("manage_hub"),
            fg_color="#ED8936",
            hover_color="#DD6B20",
            height=45,
            font=("Helvetica", 12, "bold"),
            text_color="#000",
            corner_radius=8
        ).pack(fill="x", padx=15, pady=(10, 15))

        # --- MONTHLY TOOLS FRAME ---
        self.monthly_tools_frame = ctk.CTkFrame(self.controls_container, fg_color="transparent")
        
        # Section Title
        title_frame_monthly = ctk.CTkFrame(self.monthly_tools_frame, fg_color="#1E1E2E", corner_radius=8)
        title_frame_monthly.pack(fill="x", padx=15, pady=(5, 10))
        ctk.CTkLabel(
            title_frame_monthly,
            text="EXPORT OPTIONS",
            font=("Helvetica", 11, "bold"),
            text_color="#D4A373"
        ).pack(pady=8)

        # Export buttons container
        export_container = ctk.CTkFrame(self.monthly_tools_frame, fg_color="#222329", corner_radius=8)
        export_container.pack(fill="x", padx=15, pady=(0, 10))
        
        ctk.CTkButton(
            export_container,
            text="📊 EXPORT EXCEL",
            fg_color="#2F855A",
            hover_color="#22543D",
            height=40,
            font=("Helvetica", 11, "bold"),
            command=lambda: self.monthly_view.export_excel()
        ).pack(fill="x", padx=10, pady=(10, 5))
        
        ctk.CTkButton(
            export_container,
            text="📄 EXPORT PDF",
            fg_color="#C53030",
            hover_color="#9B2C2C",
            height=40,
            font=("Helvetica", 11, "bold"),
            command=lambda: self.monthly_view.export_pdf()
        ).pack(fill="x", padx=10, pady=(5, 10))

        # Info text
        ctk.CTkLabel(
            self.monthly_tools_frame,
            text="Generate report first before exporting",
            font=("Helvetica", 9),
            text_color="#666",
            wraplength=220
        ).pack(pady=(5, 10), padx=20)

    def create_group(self, parent, title, color, placeholders, btn_text, cmd):
        box = ctk.CTkFrame(parent, fg_color="#222329", corner_radius=6)
        box.pack(fill="x", padx=10, pady=4)
        ctk.CTkLabel(box, text=title, font=("Helvetica", 9, "bold"), text_color=color).pack(pady=1)
        ents = []
        for p in placeholders:
            e = ctk.CTkEntry(box, placeholder_text=p, height=24); e.pack(pady=1, padx=8, fill="x")
            ents.append(e)
        ctk.CTkButton(box, text=btn_text, command=cmd, fg_color="#3F3F5F", height=24).pack(pady=(2, 4), padx=8, fill="x")
        return ents

    def navigate_from_landing(self, destination):
        """Navigate from landing page to other views"""
        if destination == "daily":
            self.show_daily()
        elif destination == "monthly":
            self.show_monthly()
        elif destination == "settings":
            self.show_settings()
    
    def perform_auto_rollover(self):
        """Perform automatic daily rollover in background"""
        def rollover_task():
            result = check_and_rollover(self.BASE_URL, self.HEADERS, silent=True)
            if result and not result.get('skipped'):
                # Show notification if items were created
                self.after(0, lambda: messagebox.showinfo(
                    "Auto Rollover", 
                    result['message']
                ))
        
        # Run in background thread to avoid blocking app startup
        threading.Thread(target=rollover_task, daemon=True).start()
    
    def manual_rollover(self):
        """Manually trigger rollover with user feedback"""
        def rollover_task():
            result = check_and_rollover(self.BASE_URL, self.HEADERS, silent=False)
            if result:
                if result['success']:
                    self.after(0, lambda: messagebox.showinfo("Rollover Complete", result['message']))
                    # Refresh daily view if it's visible
                    self.after(0, self.daily_view.refresh_data)
                else:
                    self.after(0, lambda: messagebox.showerror("Rollover Failed", result['message']))
        
        threading.Thread(target=rollover_task, daemon=True).start()
    
    def show_action_dialog(self, type):
        """Show a styled dialog for Add, Out, or New Product actions"""
        if type in ["add", "out"]:
            title = "ADD STOCK" if type == "add" else "REMOVE STOCK"
            color = "#00D1FF" if type == "add" else "#FF5F5F"
            
            # Get data for dropdown
            items_map = {r.get('item_name', 'Unknown'): r.get('id') for r in self.daily_view.all_data}
            item_names = sorted(list(items_map.keys()))
            
            if not item_names:
                messagebox.showwarning("No Items", "No products available for today. Please add a product first.")
                return

            dialog = ctk.CTkToplevel(self)
            dialog.title(title)
            dialog.geometry("450x450")
            dialog.transient(self)
            dialog.grab_set()
            
            # Center dialog
            dialog.update_idletasks()
            w, h = 450, 450
            x = (dialog.winfo_screenwidth() // 2) - (w // 2)
            y = (dialog.winfo_screenheight() // 2) - (h // 2)
            dialog.geometry(f"{w}x{h}+{x}+{y}")
            
            ctk.CTkLabel(dialog, text=f"✨ {title}", font=("Helvetica", 24, "bold"), text_color=color).pack(pady=(25, 10))
            
            frame = ctk.CTkFrame(dialog, fg_color="#1E1E2E", corner_radius=12)
            frame.pack(fill="both", expand=True, padx=40, pady=10)
            
            # Product Selection
            ctk.CTkLabel(frame, text="Select Product:", font=("Helvetica", 12, "bold")).pack(pady=(20, 5))
            item_cb = ctk.CTkComboBox(frame, values=item_names, width=300, height=40, font=("Helvetica", 13))
            item_cb.pack(pady=(0, 20))
            
            # Pre-select if something is chosen in the table
            sel = self.daily_view.tree.selection()
            if sel:
                current_name = self.daily_view.tree.item(sel[0], 'values')[0]
                if current_name in item_names:
                    item_cb.set(current_name)

            # Quantity Entry
            ctk.CTkLabel(frame, text="Enter Quantity:", font=("Helvetica", 12, "bold")).pack(pady=(5, 5))
            entry = ctk.CTkEntry(frame, width=300, height=45, font=("Helvetica", 16, "bold"), placeholder_text="0", justify="center")
            entry.pack(pady=(0, 20))
            entry.focus()
            
            def confirm():
                selected_name = item_cb.get()
                val = entry.get().strip()
                
                if not selected_name:
                    messagebox.showwarning("Missing Item", "Please select a product.")
                    return
                if not val:
                    messagebox.showwarning("Missing Value", "Please enter a quantity.")
                    return
                
                try:
                    amount = float(val)
                    if amount <= 0:
                        messagebox.showwarning("Invalid Value", "Quantity must be greater than zero.")
                        return
                    
                    item_id = items_map.get(selected_name)
                    if not item_id:
                        messagebox.showerror("Error", "Could not find item ID.")
                        return
                        
                    threading.Thread(target=self._db_patch, args=(item_id, amount, type), daemon=True).start()
                    dialog.destroy()
                except ValueError:
                    messagebox.showerror("Invalid Input", "Please enter a valid whole number.")
            
            dialog.bind('<Return>', lambda e: confirm())
            
            btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
            btn_frame.pack(pady=20)
            
            ctk.CTkButton(btn_frame, text="✓ CONFIRM", command=confirm, fg_color="#2F855A", width=150, height=40, font=("Helvetica", 12, "bold")).pack(side="left", padx=10)
            ctk.CTkButton(btn_frame, text="CANCEL", command=dialog.destroy, fg_color="transparent", text_color="#888", width=120, height=35).pack(side="left", padx=10)
            
        elif type == "manage_hub":
            dialog = ctk.CTkToplevel(self)
            dialog.title("PRODUCT MANAGER")
            dialog.geometry("550x650")
            dialog.transient(self)
            dialog.grab_set()
            
            # Center dialog
            dialog.update_idletasks()
            w, h = 550, 600
            x = (dialog.winfo_screenwidth() // 2) - (w // 2)
            y = (dialog.winfo_screenheight() // 2) - (h // 2)
            dialog.geometry(f"{w}x{h}+{x}+{y}")
            
            ctk.CTkLabel(dialog, text="📦 PRODUCT MANAGER", font=("Helvetica", 24, "bold"), text_color="#ED8936").pack(pady=(25, 15))
            
            # Tabview for different operations
            tabview = ctk.CTkTabview(dialog, width=480, height=450, segmented_button_selected_color="#ED8936")
            tabview.pack(padx=20, pady=10, fill="both", expand=True)
            
            tab_register = tabview.add("✨ REGISTER NEW")
            tab_rename = tabview.add("✏️ RENAME")
            tab_delete = tabview.add("🗑️ DELETE")
            
            # --- TAB: REGISTER NEW ---
            # Product Name
            ctk.CTkLabel(tab_register, text="Product Name:", font=("Helvetica", 12, "bold")).pack(pady=(30, 5))
            reg_name_entry = ctk.CTkEntry(tab_register, width=350, height=40, font=("Helvetica", 13), placeholder_text="e.g. PREMIUM SUGAR")
            reg_name_entry.pack(pady=(0, 20))
            reg_name_entry.focus()
            
            # Initial Stock
            ctk.CTkLabel(tab_register, text="Initial Stock Quantity:", font=("Helvetica", 12, "bold")).pack(pady=(5, 5))
            reg_stock_entry = ctk.CTkEntry(tab_register, width=350, height=40, font=("Helvetica", 13), placeholder_text="0.00")
            reg_stock_entry.pack(pady=(0, 30))
            
            def do_register():
                try:
                    name = reg_name_entry.get().strip().upper()
                    stock_val = reg_stock_entry.get().strip()
                    
                    if not name or not stock_val:
                        messagebox.showwarning("Incomplete", "Please fill in all fields.")
                        return
                    
                    # Safer duplicate check
                    if self.daily_view.all_data:
                        existing_names = [str(r.get('item_name', '')).upper() for r in self.daily_view.all_data]
                        if name in existing_names:
                            messagebox.showwarning("Duplicate", f"'{name}' already exists in today's list. You can update its quantity in the main table.")
                            return
                    
                    beg_stock = int(float(stock_val))
                    date = self.daily_view.get_selected_date()
                    
                    payload = {
                        "record_date": str(date), 
                        "item_name": str(name), 
                        "beginning_qty": beg_stock, 
                        "added_qty": 0, 
                        "out_qty": 0, 
                        "end_qty": beg_stock
                    }
                    
                    print(f"DEBUG: Registering product {name} for {date}...")
                    self._db_insert(payload)
                    dialog.destroy()
                    
                except ValueError:
                    messagebox.showerror("Invalid Input", "Please enter a valid number for initial stock.")
                except Exception as e:
                    messagebox.showerror("Error", f"An unexpected error occurred: {e}")
            
            ctk.CTkButton(tab_register, text="+ CREATE PRODUCT", command=do_register, fg_color="#2B6CB0", height=45, width=250, font=("Helvetica", 13, "bold")).pack(pady=10)
            
            # --- TAB: RENAME ---
            # Dropdown for current products
            unique_items = sorted(list({r['item_name'] for r in self.daily_view.all_data} | 
                                      set(self.monthly_view.item_filter_cb.cget("values"))))
            if "ALL ITEMS" in unique_items: unique_items.remove("ALL ITEMS")
            
            ctk.CTkLabel(tab_rename, text="Step 1: Select Product", font=("Helvetica", 12, "bold")).pack(pady=(30, 5))
            rename_cb = ctk.CTkComboBox(tab_rename, values=unique_items, width=350, height=40)
            rename_cb.pack(pady=10)
            
            ctk.CTkLabel(tab_rename, text="Step 2: Enter New Name", font=("Helvetica", 12, "bold")).pack(pady=(20, 5))
            rename_entry = ctk.CTkEntry(tab_rename, width=350, height=40, placeholder_text="New product name...")
            rename_entry.pack(pady=10)
            
            def do_rename():
                old_name = rename_cb.get()
                new_name = rename_entry.get().strip().upper()
                if not old_name or not new_name:
                    messagebox.showwarning("Incomplete", "Fields cannot be empty.")
                    return
                if messagebox.askyesno("Confirm Rename", f"Rename '{old_name}' to '{new_name}' across ALL logs?"):
                    def task():
                        try:
                            url = f"{self.BASE_URL}/daily_inventory?item_name=eq.{urllib.parse.quote(old_name)}"
                            req = urllib.request.Request(url, data=json.dumps({"item_name": new_name}).encode(), headers=self.HEADERS, method="PATCH")
                            urllib.request.urlopen(req)
                            self.after(0, lambda: messagebox.showinfo("Success", "Product renamed globally!"))
                            self.after(0, self.daily_view.refresh_data)
                            self.after(0, self.monthly_view.refresh_item_dropdown)
                            self.after(0, dialog.destroy)
                        except Exception as e:
                            self.after(0, lambda: messagebox.showerror("Error", f"Failed: {e}"))
                    threading.Thread(target=task, daemon=True).start()
            
            ctk.CTkButton(tab_rename, text="RENAME GLOBALLY", command=do_rename, fg_color="#2B6CB0", height=45, width=250, font=("Helvetica", 13, "bold")).pack(pady=20)
            
            # --- TAB: DELETE ---
            ctk.CTkLabel(tab_delete, text="DANGER ZONE", font=("Helvetica", 14, "bold"), text_color="#FF5F5F").pack(pady=(30, 5))
            ctk.CTkLabel(tab_delete, text="Select product to remove completely:", font=("Helvetica", 11)).pack(pady=5)
            
            delete_cb = ctk.CTkComboBox(tab_delete, values=unique_items, width=350, height=40)
            delete_cb.pack(pady=10)
            
            ctk.CTkLabel(tab_delete, text="This will erase all historical data for this item.", font=("Helvetica", 10), text_color="#888").pack(pady=10)
            
            def do_delete():
                name = delete_cb.get()
                if not name: return
                if messagebox.askyesno("FINAL WARNING", f"Delete '{name}' and ALL history forever?"):
                    def task():
                        try:
                            url = f"{self.BASE_URL}/daily_inventory?item_name=eq.{urllib.parse.quote(name)}"
                            req = urllib.request.Request(url, headers=self.HEADERS, method="DELETE")
                            urllib.request.urlopen(req)
                            self.after(0, lambda: messagebox.showinfo("Success", "Product erased."))
                            self.after(0, self.daily_view.refresh_data)
                            self.after(0, self.monthly_view.refresh_item_dropdown)
                            self.after(0, dialog.destroy)
                        except Exception as e:
                            self.after(0, lambda: messagebox.showerror("Error", f"Failed: {e}"))
                    threading.Thread(target=task, daemon=True).start()
            
            ctk.CTkButton(tab_delete, text="DELETE FOREVER", command=do_delete, fg_color="#C53030", hover_color="#9B2C2C", height=45, width=250, font=("Helvetica", 13, "bold")).pack(pady=20)
            
            ctk.CTkButton(dialog, text="CLOSE", command=dialog.destroy, fg_color="transparent", text_color="#888").pack(pady=10)

    def hide_sidebar(self):
        """Hide the sidebar"""
        self.sidebar.grid_forget()
        self.grid_columnconfigure(0, minsize=0, weight=0)
    
    def show_sidebar(self):
        """Show the sidebar"""
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, minsize=280, weight=0)
    
    def show_landing(self):
        """Show landing page (full screen, no sidebar)"""
        self.daily_view.pack_forget()
        self.monthly_view.pack_forget()
        self.daily_inputs_frame.pack_forget()
        self.monthly_tools_frame.pack_forget()
        self.hide_sidebar()
        self.landing_page.pack(fill="both", expand=True)
    
    def show_daily(self):
        self.landing_page.pack_forget()
        self.monthly_view.pack_forget()
        self.show_sidebar()
        self.monthly_tools_frame.pack_forget()
        self.daily_inputs_frame.pack(fill="x")
        self.daily_view.pack(fill="both", expand=True)

    def show_monthly(self):
        self.landing_page.pack_forget()
        self.daily_view.pack_forget()
        self.show_sidebar()
        self.daily_inputs_frame.pack_forget()
        self.monthly_tools_frame.pack(fill="x")
        self.monthly_view.pack(fill="both", expand=True)
        self.monthly_view.refresh_item_dropdown()

    def _db_patch(self, row_id, amount, mode):
        """Update inventory in database"""
        try:
            req = urllib.request.Request(f"{self.BASE_URL}/daily_inventory?id=eq.{row_id}", headers=self.HEADERS)
            with urllib.request.urlopen(req) as res:
                r = json.loads(res.read().decode('utf-8'))[0]
            
            beg, add, out = float(r['beginning_qty']), float(r['added_qty']), float(r['out_qty'])
            
            if mode == "add":
                add += amount
            else:
                out += amount
            
            end_qty = beg + add - out
            
            # Warn if stock will go negative
            if end_qty < 0:
                self.after(0, lambda: messagebox.showwarning(
                    "Negative Stock Warning",
                    f"This operation will result in negative stock ({end_qty:.2f}).\n"
                    "Please verify the quantities."
                ))
            
            payload = {
                "added_qty": int(add), 
                "out_qty": int(out), 
                "end_qty": int(end_qty)
            }
            req_p = urllib.request.Request(
                f"{self.BASE_URL}/daily_inventory?id=eq.{row_id}", 
                data=json.dumps(payload).encode(), 
                headers=self.HEADERS, 
                method="PATCH"
            )
            urllib.request.urlopen(req_p)
            self.after(0, self.daily_view.refresh_data)
            self.after(0, lambda: messagebox.showinfo("Success", f"Inventory updated successfully!"))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Failed to update inventory:\n{str(e)}"))

    def _db_insert(self, payload):
        """Insert new item into database"""
        def task():
            try:
                req = urllib.request.Request(
                    f"{self.BASE_URL}/daily_inventory", 
                    data=json.dumps(payload).encode(), 
                    headers=self.HEADERS, 
                    method="POST"
                )
                urllib.request.urlopen(req)
                self.after(0, self.daily_view.refresh_data)
                self.after(0, self.monthly_view.refresh_item_dropdown)
                self.after(0, lambda: messagebox.showinfo(
                    "Supabase Sync", 
                    f"SUCCESS: '{payload['item_name']}' has been permanently saved to Supabase!"
                ))
            except urllib.error.HTTPError as e:
                error_msg = e.read().decode()
                try:
                    # Try to parse Supabase JSON error
                    msg = json.loads(error_msg).get('message', error_msg)
                except:
                    msg = error_msg
                self.after(0, lambda: messagebox.showerror("Error", f"Database Error: {msg}"))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Failed to create item: {str(e)}"))
        
        threading.Thread(target=task, daemon=True).start()
    
    def show_settings(self):
        """Show settings dialog for configuring low stock threshold"""
        settings_window = ctk.CTkToplevel(self)
        settings_window.title("Inventory Settings")
        settings_window.geometry("400x250")
        settings_window.transient(self)
        settings_window.grab_set()
        
        # Center window
        settings_window.update_idletasks()
        x = (settings_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (settings_window.winfo_screenheight() // 2) - (250 // 2)
        settings_window.geometry(f"400x250+{x}+{y}")
        
        # Settings content
        ctk.CTkLabel(
            settings_window, 
            text="⚙️ INVENTORY SETTINGS", 
            font=("Helvetica", 18, "bold")
        ).pack(pady=20)
        
        # Low stock threshold setting
        frame = ctk.CTkFrame(settings_window, fg_color="#1E1E2E")
        frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            frame, 
            text="Low Stock Alert Threshold:", 
            font=("Helvetica", 12)
        ).pack(pady=(10, 5))
        
        ctk.CTkLabel(
            frame, 
            text="Items with stock at or below this value will be highlighted", 
            font=("Helvetica", 9), 
            text_color="#888"
        ).pack(pady=(0, 5))
        
        threshold_entry = ctk.CTkEntry(
            frame, 
            width=150, 
            placeholder_text="Enter threshold"
        )
        threshold_entry.insert(0, str(self.daily_view.low_stock_threshold))
        threshold_entry.pack(pady=10)
        
        def save_settings():
            try:
                new_threshold = float(threshold_entry.get())
                if new_threshold < 0:
                    messagebox.showerror("Invalid", "Threshold must be 0 or greater.")
                    return
                
                self.daily_view.low_stock_threshold = new_threshold
                self.daily_view.refresh_data()
                messagebox.showinfo("Success", "Settings saved successfully!")
                settings_window.destroy()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number.")
        
        # Buttons
        btn_frame = ctk.CTkFrame(settings_window, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        ctk.CTkButton(
            btn_frame, 
            text="SAVE", 
            command=save_settings, 
            fg_color="#2F855A", 
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame, 
            text="CANCEL", 
            command=settings_window.destroy, 
            fg_color="#4A5568", 
            width=120
        ).pack(side="left", padx=5)

if __name__ == "__main__":
    app = InventoryApp()
    app.mainloop()