import customtkinter as ctk
from tkinter import ttk, filedialog
import json
import urllib.request
import csv
from datetime import datetime
import threading
import urllib.parse

class MonthlyFrame(ctk.CTkFrame):
    def __init__(self, master, base_url, headers, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.BASE_URL, self.HEADERS = base_url, headers
        self._data = []
        self.setup_ui()

    def setup_ui(self):
        # --- CONTROL BAR ---
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0, 5))

        # Month Selection
        self.month_names = ["January", "February", "March", "April", "May", "June", 
                           "July", "August", "September", "October", "November", "December"]
        self.m_cb = ctk.CTkComboBox(top, values=self.month_names, width=120)
        self.m_cb.set(self.month_names[int(datetime.now().strftime("%m"))-1])
        self.m_cb.pack(side="left", padx=2)
        
        # Year Selection (Until 2035)
        years = [str(y) for y in range(2025, 2036)]
        self.y_cb = ctk.CTkComboBox(top, values=years, width=95)
        self.y_cb.set(datetime.now().strftime("%Y"))
        self.y_cb.pack(side="left", padx=2)

        # Item Selection
        self.item_filter_cb = ctk.CTkComboBox(top, values=["ALL ITEMS"], width=200)
        self.item_filter_cb.set("ALL ITEMS")
        self.item_filter_cb.pack(side="left", padx=10)

        # Generate Button
        self.generate_btn = ctk.CTkButton(top, text="GENERATE", command=self.load_report, 
                      fg_color="#D69E2E", text_color="black", width=120, 
                      font=("Helvetica", 12, "bold"))
        self.generate_btn.pack(side="left", padx=5)

        # --- DYNAMIC TITLE LABEL (Updated via Generate) ---
        self.report_title = ctk.CTkLabel(self, text="READY TO GENERATE", 
                                        font=("Helvetica", 15, "bold"), 
                                        text_color="#D4A373")
        self.report_title.pack(pady=15)

        # --- TABLE SETUP ---
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                        background="#1a1a1a", 
                        foreground="white", 
                        fieldbackground="#1a1a1a", 
                        rowheight=35, 
                        font=("Helvetica", 11, "bold"),
                        borderwidth=0)
        style.configure("Treeview.Heading", 
                        background="#333", 
                        foreground="white", 
                        font=("Helvetica", 12, "bold"))

        cols = ("DATE", "ITEM", "BEGINNING", "ADD", "OUT", "END")
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center")
        self.tree.pack(fill="both", expand=True)

    def refresh_item_dropdown(self):
        def fetch():
            try:
                req = urllib.request.Request(f"{self.BASE_URL}/daily_inventory?select=item_name", headers=self.HEADERS)
                with urllib.request.urlopen(req) as res:
                    items = json.loads(res.read().decode('utf-8'))
                    unique = sorted(list({i['item_name'] for i in items if i.get('item_name')}))
                    self.after(0, lambda: self.item_filter_cb.configure(values=["ALL ITEMS"] + unique))
            except: pass
        threading.Thread(target=fetch, daemon=True).start()

    def load_report(self):
        self.generate_btn.configure(state="disabled", text="LOADING...")
        month_name = self.m_cb.get()
        month_num = f"{self.month_names.index(month_name) + 1:02d}"
        year_val = self.y_cb.get()
        item_val = self.item_filter_cb.get()
        
        # Transform "ALL ITEMS" for better readability in the label
        clean_item_name = item_val if item_val != "ALL ITEMS" else "ALL INVENTORY"
        
        # --- UPDATE THE LABEL TO USER SELECTION ---
        self.report_title.configure(text=f"MONTH: {month_name} {year_val}  |  ITEM: {clean_item_name}")

        # Construct API URL
        url = f"{self.BASE_URL}/daily_inventory?record_date=gte.{year_val}-{month_num}-01&record_date=lte.{year_val}-{month_num}-31"
        if item_val != "ALL ITEMS":
            url += f"&item_name=eq.{urllib.parse.quote(item_val)}"
        
        def run():
            try:
                req = urllib.request.Request(url, headers=self.HEADERS)
                with urllib.request.urlopen(req) as res:
                    self._data = json.loads(res.read().decode('utf-8'))
                    self.after(0, self._render)
            except Exception as e:
                print(f"Error loading report: {e}")
                self.after(0, lambda: self.generate_btn.configure(state="normal", text="GENERATE"))
        
        threading.Thread(target=run, daemon=True).start()

    def _render(self):
        self.generate_btn.configure(state="normal", text="GENERATE")
        for i in self.tree.get_children(): 
            self.tree.delete(i)
        
        sorted_data = sorted(self._data, key=lambda x: x['record_date'])
        for r in sorted_data:
            # Ensure values are treated as integers
            d_beg = int(float(r['beginning_qty']))
            d_add = int(float(r['added_qty']))
            d_out = int(float(r['out_qty']))
            d_end = int(float(r['end_qty']))
            
            self.tree.insert("", "end", values=(
                r['record_date'], 
                r.get('item_name', 'N/A'),
                d_beg, 
                d_add, 
                d_out, 
                d_end
            ))

    def export_excel(self):
        """Export monthly report to Excel with formatting"""
        if not self._data:
            from tkinter import messagebox
            messagebox.showwarning("No Data", "Please generate a report first before exporting.")
            return
        
        try:
            from tkinter import messagebox
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            
            path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"Report_{self.m_cb.get()}_{self.y_cb.get()}.xlsx"
            )
            
            if path:
                # Create workbook
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = f"Report {self.m_cb.get()}-{self.y_cb.get()}"
                
                # Add title
                ws.merge_cells('A1:F1')
                title_cell = ws['A1']
                title_cell.value = f"INVENTORY REPORT - {self.m_cb.get()} {self.y_cb.get()}"
                title_cell.font = Font(size=14, bold=True, color="FFFFFF")
                title_cell.fill = PatternFill(start_color="2B6CB0", end_color="2B6CB0", fill_type="solid")
                title_cell.alignment = Alignment(horizontal="center", vertical="center")
                ws.row_dimensions[1].height = 30
                
                # Add headers
                headers = ["DATE", "ITEM NAME", "BEGINNING", "ADDED", "OUT", "ENDING"]
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(row=2, column=col)
                    cell.value = header
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill(start_color="4A5568", end_color="4A5568", fill_type="solid")
                    cell.alignment = Alignment(horizontal="center")
                    cell.border = Border(
                        left=Side(style='thin'),
                        right=Side(style='thin'),
                        top=Side(style='thin'),
                        bottom=Side(style='thin')
                    )
                
                # Sort by Item Name first, then by Date
                sorted_data = sorted(self._data, key=lambda x: (x.get('item_name', ''), x['record_date']))
                
                current_row = 3
                last_item = None
                
                for record in sorted_data:
                    item_name = record.get('item_name', 'N/A')
                    
                    # If item changes, add a separator/header row (only if more than one item exists)
                    if last_item is not None and item_name != last_item:
                        # Add a clean separator row
                        ws.merge_cells(f'A{current_row}:F{current_row}')
                        sep_cell = ws.cell(row=current_row, column=1)
                        sep_cell.fill = PatternFill(start_color="EDF2F7", end_color="EDF2F7", fill_type="solid")
                        current_row += 1
                    
                    # Add item group header if it's the start of a new item
                    if item_name != last_item:
                        ws.merge_cells(f'A{current_row}:F{current_row}')
                        group_cell = ws.cell(row=current_row, column=1)
                        group_cell.value = f"PRODUCT: {item_name}"
                        group_cell.font = Font(bold=True, color="2D3748")
                        group_cell.fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
                        group_cell.alignment = Alignment(horizontal="left")
                        current_row += 1
                        last_item = item_name

                    data_row = [
                        record['record_date'],
                        item_name,
                        int(float(record['beginning_qty'])),
                        int(float(record['added_qty'])),
                        int(float(record['out_qty'])),
                        int(float(record['end_qty']))
                    ]
                    
                    for col_idx, value in enumerate(data_row, 1):
                        cell = ws.cell(row=current_row, column=col_idx)
                        cell.value = value
                        cell.alignment = Alignment(horizontal="center")
                        cell.border = Border(
                            left=Side(style='thin'),
                            right=Side(style='thin'),
                            top=Side(style='thin'),
                            bottom=Side(style='thin')
                        )
                    current_row += 1
                
                # Adjust column widths
                ws.column_dimensions['A'].width = 15
                ws.column_dimensions['B'].width = 25
                ws.column_dimensions['C'].width = 15
                ws.column_dimensions['D'].width = 15
                ws.column_dimensions['E'].width = 15
                ws.column_dimensions['F'].width = 15
                
                wb.save(path)
                messagebox.showinfo("Success", f"Report exported successfully to:\n{path}")
                
        except ImportError:
            from tkinter import messagebox
            messagebox.showerror("Missing Library", 
                               "openpyxl library is required for Excel export.\n\n"
                               "Install it using: pip install openpyxl")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Export Error", f"Failed to export Excel file:\n{str(e)}")

    def export_pdf(self):
        """Export monthly report to PDF"""
        if not self._data:
            from tkinter import messagebox
            messagebox.showwarning("No Data", "Please generate a report first before exporting.")
            return
        
        try:
            from tkinter import messagebox
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            
            path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Report_{self.m_cb.get()}_{self.y_cb.get()}.pdf"
            )
            
            if path:
                # Create PDF
                doc = SimpleDocTemplate(path, pagesize=letter)
                elements = []
                
                # Styles
                styles = getSampleStyleSheet()
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=18,
                    textColor=colors.HexColor('#2B6CB0'),
                    spaceAfter=30,
                    alignment=1  # Center
                )
                
                # Title
                title_text = f"INVENTORY REPORT - {self.m_cb.get()} {self.y_cb.get()}"
                title = Paragraph(title_text, title_style)
                elements.append(title)
                elements.append(Spacer(1, 12))
                
                # Prepare table data
                table_data = [['DATE', 'ITEM', 'BEGINNING', 'ADDED', 'OUT', 'ENDING']]
                # Sort by Item Name first, then by Date
                sorted_data = sorted(self._data, key=lambda x: (x.get('item_name', ''), x['record_date']))
                
                last_item = None
                for record in sorted_data:
                    item_name = record.get('item_name', 'N/A')
                    
                    # Add a category header row if item name changes
                    if item_name != last_item:
                        table_data.append([f"PRODUCT: {item_name}", "", "", "", "", ""])
                        last_item = item_name
                        
                    table_data.append([
                        record['record_date'],
                        item_name,
                        str(int(float(record['beginning_qty']))),
                        str(int(float(record['added_qty']))),
                        str(int(float(record['out_qty']))),
                        str(int(float(record['end_qty'])))
                    ])
                
                # Create table
                # colWidths: total approx 7.5 inches for letter
                table = Table(table_data, colWidths=[1.0*inch, 1.8*inch, 1.0*inch, 0.9*inch, 0.9*inch, 0.9*inch])
                
                # Style table
                style_commands = [
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2B6CB0')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ]
                
                # Add special styling for the "PRODUCT: ..." header rows
                for i, row in enumerate(table_data):
                    if row[0].startswith("PRODUCT:"):
                        style_commands.append(('SPAN', (0, i), (-1, i))) # Merge all columns
                        style_commands.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor('#E2E8F0')))
                        style_commands.append(('ALIGN', (0, i), (-1, i), 'LEFT'))
                        style_commands.append(('FONTNAME', (0, i), (-1, i), 'Helvetica-Bold'))
                        style_commands.append(('TEXTCOLOR', (0, i), (-1, i), colors.HexColor('#2D3748')))

                table.setStyle(TableStyle(style_commands))
                
                elements.append(table)
                doc.build(elements)
                
                messagebox.showinfo("Success", f"Report exported successfully to:\n{path}")
                
        except ImportError:
            from tkinter import messagebox
            messagebox.showerror("Missing Library", 
                               "reportlab library is required for PDF export.\n\n"
                               "Install it using: pip install reportlab")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Export Error", f"Failed to export PDF file:\n{str(e)}")