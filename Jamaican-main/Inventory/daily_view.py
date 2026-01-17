import customtkinter as ctk
from tkinter import ttk, messagebox
import threading
import json
import urllib.request
from datetime import datetime

class DailyFrame(ctk.CTkFrame):
    def __init__(self, master, base_url, headers, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.BASE_URL, self.HEADERS = base_url, headers
        self.all_data = []  # Store all data for search filtering
        self.low_stock_threshold = 10  # Configure low stock threshold
        self.setup_ui()
        self.refresh_data()

    def get_selected_date(self):
        month_names = ["January", "February", "March", "April", "May", "June", 
                       "July", "August", "September", "October", "November", "December"]
        month_num = month_names.index(self.combo_month.get()) + 1
        return f"{self.combo_year.get()}-{month_num:02d}-{self.combo_day.get()}"

    def setup_ui(self):
        # --- TOP CONTROL BAR ---
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 5))

        # Date selectors
        month_names = ["January", "February", "March", "April", "May", "June", 
                       "July", "August", "September", "October", "November", "December"]
        self.combo_month = ctk.CTkComboBox(top, values=month_names, width=120)
        self.combo_month.set(month_names[int(datetime.now().strftime("%m"))-1])
        self.combo_month.pack(side="left", padx=2)
        
        self.combo_day = ctk.CTkComboBox(top, values=[f"{i:02d}" for i in range(1, 32)], width=70)
        self.combo_day.set(datetime.now().strftime("%d"))
        self.combo_day.pack(side="left", padx=2)
        
        years = [str(y) for y in range(2025, 2036)]
        self.combo_year = ctk.CTkComboBox(top, values=years, width=90)
        self.combo_year.set(datetime.now().strftime("%Y"))
        self.combo_year.pack(side="left", padx=2)

        # Refresh button
        ctk.CTkButton(top, text="REFRESH", width=90, height=28, 
                     command=self.refresh_data, fg_color="#3F3F5F").pack(side="left", padx=5)
        
        # Search box
        self.search_var = ctk.StringVar()
        self.search_var.trace('w', self.on_search)
        self.search_entry = ctk.CTkEntry(top, placeholder_text="🔍 Search items...", 
                                         textvariable=self.search_var, width=200, height=28)
        self.search_entry.pack(side="left", padx=10)
        
        # Delete button
        ctk.CTkButton(top, text="DELETE", width=80, height=28, 
                     command=self.delete_item, fg_color="#C53030", 
                     hover_color="#9B2C2C").pack(side="left", padx=2)
        
        # Status indicator
        self.status = ctk.CTkLabel(top, text="●", text_color="gray", font=("Arial", 16))
        self.status.pack(side="right", padx=10)
        
        # Status text
        self.status_text = ctk.CTkLabel(top, text="Ready", text_color="gray", font=("Arial", 10))
        self.status_text.pack(side="right", padx=5)

        # --- STATS BAR ---
        stats_frame = ctk.CTkFrame(self, fg_color="#1E1E2E", height=60, corner_radius=8)
        stats_frame.pack(fill="x", pady=5)
        stats_frame.pack_propagate(False)
        
        self.total_items_label = self.create_stat_card(stats_frame, "Total Items", "0", "#00D1FF")
        self.low_stock_label = self.create_stat_card(stats_frame, "Low Stock", "0", "#FF5F5F")
        self.good_status_label = self.create_stat_card(stats_frame, "Good Status", "0", "#A2FF86")

        # --- GRID STYLING ---
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background="#1a1a1a", 
                       foreground="white", 
                       fieldbackground="#1a1a1a", 
                       rowheight=35, 
                       font=("Helvetica", 11, "bold"),
                       borderwidth=1, 
                       gridcolor="#333")
        style.configure("Treeview.Heading", 
                       background="#333", 
                       foreground="white", 
                       font=("Helvetica", 12, "bold"))
        
        # Configure tag colors for low stock warning
        style.map('Treeview', background=[('selected', '#2B6CB0')])

        # Table container
        table_frame = ctk.CTkFrame(self, fg_color="transparent")
        table_frame.pack(fill="both", expand=True)

        cols = ("ITEM", "BEGINNING", "ADD", "OUT", "END", "STATUS")
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        
        # Configure columns
        self.tree.heading("ITEM", text="ITEM NAME")
        self.tree.heading("BEGINNING", text="BEGINNING QTY")
        self.tree.heading("ADD", text="ADDED")
        self.tree.heading("OUT", text="OUT")
        self.tree.heading("END", text="END QTY")
        self.tree.heading("STATUS", text="STATUS")
        
        self.tree.column("ITEM", anchor="w", width=200)
        self.tree.column("BEGINNING", anchor="center", width=120)
        self.tree.column("ADD", anchor="center", width=100)
        self.tree.column("OUT", anchor="center", width=100)
        self.tree.column("END", anchor="center", width=120)
        self.tree.column("STATUS", anchor="center", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Configure tags for visual alerts
        self.tree.tag_configure('low_stock', background='#4A0E0E', foreground='#FF6B6B')
        self.tree.tag_configure('normal', background='#1a1a1a', foreground='white')

    def create_stat_card(self, parent, label, value, color):
        """Create a statistics card"""
        card = ctk.CTkFrame(parent, fg_color="transparent")
        card.pack(side="left", expand=True, padx=10, pady=10)
        
        value_label = ctk.CTkLabel(card, text=value, font=("Helvetica", 20, "bold"), 
                                   text_color=color)
        value_label.pack()
        
        ctk.CTkLabel(card, text=label, font=("Helvetica", 9), 
                    text_color="#888").pack()
        
        return value_label

    def on_search(self, *args):
        """Filter items based on search query"""
        query = self.search_var.get().lower()
        if query:
            filtered_data = [r for r in self.all_data if query in str(r.get('item_name', '')).lower()]
        else:
            filtered_data = self.all_data
        self._update_tree(filtered_data, is_filtered=True)

    def refresh_data(self):
        """Refresh data from database and clear search"""
        self.search_var.set("")  # Clear search to show everything including new items
        self.status.configure(text_color="orange")
        self.status_text.configure(text="Loading...")
        threading.Thread(target=self._sync, daemon=True).start()

    def _sync(self):
        """Sync data from database"""
        date = self.get_selected_date()
        req = urllib.request.Request(
            f"{self.BASE_URL}/daily_inventory?record_date=eq.{date}", 
            headers=self.HEADERS
        )
        try:
            with urllib.request.urlopen(req) as res:
                data = json.loads(res.read().decode('utf-8'))
                self.all_data = data
                self.after(0, lambda: self._update_tree(data))
                self.after(0, lambda: self.status_text.configure(text=f"Loaded {len(data)} items"))
        except Exception as e:
            self.after(0, lambda: self.show_error(f"Failed to load data: {str(e)}"))
            self.after(0, lambda: self.status.configure(text_color="red"))
            self.after(0, lambda: self.status_text.configure(text="Error"))

    def _update_tree(self, data, is_filtered=False):
        """Update tree with data including visual alerts"""
        # Clear tree
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        # Stats initialization
        total_items = len(self.all_data) if is_filtered else len(data)
        low_stock_count = 0
        good_status_count = 0
        
        # Safely sort data (filtering out None item names)
        safe_data = [r for r in data if r.get('item_name')]
        
        # Insert sorted data
        for r in sorted(safe_data, key=lambda x: str(x['item_name'])):
            try:
                end_qty = float(r.get('end_qty', 0))
                
                # Determine status and tag
                if end_qty <= self.low_stock_threshold:
                    status = "⚠️ LOW"
                    tag = 'low_stock'
                    low_stock_count += 1
                else:
                    status = "✓ OK"
                    tag = 'normal'
                    good_status_count += 1
                
                self.tree.insert("", "end", iid=r['id'], 
                               values=(r.get('item_name', 'UNKNOWN'), 
                                     int(float(r.get('beginning_qty', 0))), 
                                     int(float(r.get('added_qty', 0))), 
                                     int(float(r.get('out_qty', 0))), 
                                     int(float(r.get('end_qty', 0))), status),
                               tags=(tag,))
            except Exception as e:
                print(f"Error rendering row: {e}")
        
        # Update stats (only update global counts if not looking at search results)
        if not is_filtered:
            self.total_items_label.configure(text=str(total_items))
            self.low_stock_label.configure(text=str(low_stock_count))
            self.good_status_label.configure(text=str(good_status_count))
        
        self.status.configure(text_color="green")

    def delete_item(self):
        """Delete selected item with confirmation"""
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select an item to delete.")
            return
        
        item_id = sel[0]
        item_values = self.tree.item(item_id, 'values')
        item_name = item_values[0]
        
        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Delete", 
            f"Are you sure you want to delete '{item_name}'?\n\nThis action cannot be undone."
        )
        
        if confirm:
            threading.Thread(target=self._db_delete, args=(item_id,), daemon=True).start()
            self.status_text.configure(text="Deleting...")

    def _db_delete(self, item_id):
        """Delete item from database"""
        try:
            req = urllib.request.Request(
                f"{self.BASE_URL}/daily_inventory?id=eq.{item_id}", 
                headers=self.HEADERS, 
                method="DELETE"
            )
            urllib.request.urlopen(req)
            self.after(0, self.refresh_data)
            self.after(0, lambda: messagebox.showinfo("Success", "Item deleted successfully!"))
        except Exception as e:
            self.after(0, lambda: self.show_error(f"Failed to delete item: {str(e)}"))

    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
        self.status.configure(text_color="red")
        self.status_text.configure(text="Error")