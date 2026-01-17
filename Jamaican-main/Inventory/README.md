# 📦 INNOVATIVE Inventory Management System

A modern, feature-rich inventory management system built with Python and CustomTkinter. This application provides daily tracking, monthly reporting, and comprehensive stock management capabilities.

## ✨ Features

### 🔷 Daily View
- **Real-time Inventory Tracking** - View and manage daily inventory with live updates
- **Auto-Rollover** - Automatically carries yesterday's ending quantities to today's beginning (See [ROLLOVER_QUICK_REFERENCE.md](ROLLOVER_QUICK_REFERENCE.md))
- **Smart Search** - Filter items instantly with real-time search functionality
- **Stock Alerts** - Visual warnings for low stock items (configurable threshold)
- **Statistics Dashboard** - Quick overview showing:
  - Total items count
  - Low stock item count
  - Total stock quantity
- **Add/Remove Quantities** - Easy quantity adjustments with validation
- **Create New Items** - Quick item registration with initial stock
- **Delete Items** - Safe deletion with confirmation dialogs
- **Status Indicators** - Color-coded status showing:
  - ✓ OK - Stock is sufficient
  - ⚠️ LOW - Stock is at or below threshold
- **Date Selection** - View inventory for any date

### 🔷 Monthly View
- **Monthly Reports** - Generate comprehensive monthly inventory reports
- **Item Filtering** - View reports for specific items or all inventory
- **Excel Export** - Export beautifully formatted Excel spreadsheets with:
  - Professional styling
  - Color-coded headers
  - Auto-adjusted column widths
- **PDF Export** - Generate PDF reports with:
  - Professional layouts
  - Clean table formatting
  - Branded headers

### 🔷 Settings
- **Configurable Thresholds** - Set custom low stock alert levels
- **User-Friendly Interface** - Easy-to-use settings dialog

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download
Download the inventory system files to your computer.

### Step 2: Install Dependencies
Open a terminal/command prompt in the Inventory folder and run:

```bash
pip install -r requirements.txt
```

This will install:
- `customtkinter` - Modern UI framework
- `openpyxl` - Excel file generation
- `reportlab` - PDF file generation

### Step 3: Configure Database
The application is pre-configured to connect to a Supabase database. If you need to use a different database:

1. Open `inventory_app.py`
2. Update the `BASE_URL` and `HEADERS` in the `__init__` method
3. Ensure your database has a table named `daily_inventory` with these columns:
   - `id` (primary key)
   - `record_date` (date)
   - `item_name` (text)
   - `beginning_qty` (numeric)
   - `added_qty` (numeric)
   - `out_qty` (numeric)
   - `end_qty` (numeric)

## 🎯 Usage

### Running the Application
```bash
python inventory_app.py
```

### Daily Operations

#### 0. Auto-Rollover (Automatic)
**Good news!** When you start the app each day, it automatically:
- Checks if today has inventory records
- If not, creates them from yesterday's ending quantities
- Shows a notification if new records were created

**Manual Rollover:**
- Click **🔄 NEW DAY ROLLOVER** button in the sidebar
- System validates and creates today's records
- Prevents duplicates automatically

📖 **See [ROLLOVER_QUICK_REFERENCE.md](ROLLOVER_QUICK_REFERENCE.md) for full details**

#### 1. View Inventory
- Select date using the dropdowns (Month/Day/Year)
- Click **REFRESH** to load data

#### 2. Search for Items
- Type in the search box to filter items in real-time
- Search is case-insensitive

#### 3. Add Stock
1. Select an item from the list
2. Enter amount in the "ADD QUANTITY" field
3. Click **CONFIRM**
4. Confirmation dialog will appear

#### 4. Remove Stock
1. Select an item from the list
2. Enter amount in the "OUT QUANTITY" field
3. Click **CONFIRM**
4. If stock goes negative, you'll see a warning

#### 5. Create New Item
1. Enter item name in "Name" field
2. Enter initial stock in "Stock" field
3. Click **CREATE**
4. Item will be added to the selected date

#### 6. Delete Item
1. Select an item from the list
2. Click **DELETE** button
3. Confirm deletion in the dialog
4. Item will be permanently removed

### Monthly Reports

#### 1. Generate Report
1. Click **MONTHLY REPORT** in sidebar
2. Select month and year
3. Choose specific item or "ALL ITEMS"
4. Click **GENERATE**

#### 2. Export to Excel
1. Generate a report first
2. Click **EXPORT EXCEL**
3. Choose save location
4. Excel file will be created with professional formatting

#### 3. Export to PDF
1. Generate a report first
2. Click **EXPORT PDF**
3. Choose save location
4. PDF file will be created

### Settings

#### Configure Low Stock Threshold
1. Click **⚙️ SETTINGS** in sidebar
2. Enter your desired threshold value
3. Click **SAVE**
4. Items at or below this value will show ⚠️ LOW status

## 🎨 UI Color Guide

- **Blue (#2B6CB0)** - Daily Logs section
- **Green (#2F855A)** - Monthly Reports section
- **Purple (#9F7AEA)** - Auto-rollover feature
- **Cyan (#00D1FF)** - Add quantity operations
- **Red (#FF5F5F)** - Out quantity operations and low stock warnings
- **Light Green (#A2FF86)** - New product creation
- **Gray (#4A5568)** - Settings and utility functions
- **Gold (#D4A373)** - Branding and highlights

## 📊 Statistics Dashboard

The daily view displays three key metrics:

1. **Total Items** (Cyan) - Number of different items in inventory
2. **Low Stock** (Red) - Count of items at or below threshold
3. **Total Stock** (Green) - Sum of all ending quantities

## ⚠️ Important Notes

### Data Validation
- All numeric inputs are validated
- Negative stock operations show warnings
- Empty fields are not accepted
- Non-numeric values are rejected

### Error Handling
- Database connection errors are caught and displayed
- Failed operations show error messages
- All destructive actions require confirmation

### Best Practices
1. **Regular Backups** - Export reports regularly
2. **Check Low Stock** - Monitor the low stock counter daily
3. **Verify Quantities** - Double-check before confirming OUT operations
4. **Use Search** - Utilize search for quick item access in large inventories

## 🔧 Troubleshooting

### "Missing Library" Error
If you see errors about missing libraries:
```bash
pip install openpyxl reportlab
```

### Database Connection Issues
- Verify internet connection
- Check that BASE_URL and API keys are correct
- Ensure Supabase project is active

### Excel/PDF Export Not Working
- Make sure to generate a report first
- Check that you have write permissions in the save location
- Verify openpyxl/reportlab are installed

## 📝 Database Schema

```sql
CREATE TABLE daily_inventory (
    id SERIAL PRIMARY KEY,
    record_date DATE NOT NULL,
    item_name TEXT NOT NULL,
    beginning_qty NUMERIC DEFAULT 0,
    added_qty NUMERIC DEFAULT 0,
    out_qty NUMERIC DEFAULT 0,
    end_qty NUMERIC DEFAULT 0
);
```

## 🤝 Support

For issues or questions:
1. Check this README first
2. Verify all dependencies are installed
3. Check error messages in dialogs
4. Ensure database schema matches requirements

## 📄 License

This inventory management system is provided as-is for business use.

## 🔄 Version History

### Version 2.1 (Current - Jan 2026)
- ✅ **Auto-Rollover Feature** - Automatically carries yesterday's ending to today's beginning
- ✅ Manual rollover button for user control
- ✅ Smart duplicate prevention
- ✅ Background threading for smooth operation
- ✅ Comprehensive rollover documentation

### Version 2.0
- ✅ Added search functionality
- ✅ Implemented low stock alerts
- ✅ Added statistics dashboard
- ✅ Enhanced error handling
- ✅ Added input validation
- ✅ Implemented delete functionality
- ✅ Added Excel export with formatting
- ✅ Added PDF export functionality
- ✅ Created settings dialog
- ✅ Improved user notifications
- ✅ Added confirmation dialogs
- ✅ Enhanced UI with status indicators

### Version 1.0
- Basic inventory tracking
- Daily view
- Monthly view
- Simple CSV export

---

**Built with ❤️ using Python & CustomTkinter**
