# Auto-Rollover Feature

## Overview
The automatic daily rollover feature ensures smooth transitions between inventory days by automatically carrying forward yesterday's ending quantities to today's beginning quantities.

## How It Works

### Automatic Rollover (On App Startup)
When you start the Inventory Management System, it automatically:

1. **Checks Today's Date**: Determines if records already exist for the current date
2. **Retrieves Yesterday's Data**: Fetches all inventory items from yesterday
3. **Creates New Records**: If today has no records, it creates new entries where:
   - `beginning_qty` = yesterday's `end_qty`
   - `added_qty` = 0
   - `out_qty` = 0
   - `end_qty` = yesterday's `end_qty`

### Manual Rollover Button
You can also manually trigger the rollover process:

1. Click the **🔄 NEW DAY ROLLOVER** button in the sidebar
2. The system will:
   - Check if today already has records (won't duplicate)
   - Create new records from yesterday's data
   - Show a confirmation message
   - Automatically refresh the daily view

## Benefits

✅ **No Data Loss**: Yesterday's final inventory automatically becomes today's starting point

✅ **Consistency**: Ensures inventory tracking continuity across days

✅ **Time-Saving**: No manual entry of beginning quantities each day

✅ **Accuracy**: Eliminates human error in transferring quantities

## Database Logic

```sql
-- Yesterday's record
record_date: 2026-01-15
item_name: FLOUR
end_qty: 50

-- Automatically creates today's record
record_date: 2026-01-16
item_name: FLOUR
beginning_qty: 50  ← From yesterday's end_qty
added_qty: 0
out_qty: 0
end_qty: 50
```

## Usage Examples

### Scenario 1: Normal Daily Operations
1. **Day 1 (Jan 15)**: You start with 100 units, add 20, use 30
   - End quantity: 90 units

2. **Day 2 (Jan 16)**: App automatically creates record:
   - Beginning quantity: 90 units (from yesterday)
   - Ready for new transactions

### Scenario 2: Manual Rollover
If you need to manually create today's records:
1. Navigate to any view
2. Click **🔄 NEW DAY ROLLOVER**
3. System validates and creates records
4. Confirmation message appears

## Error Handling

- **No Yesterday Records**: Shows message that no data exists to rollover
- **Records Already Exist**: Skips creation to avoid duplicates
- **Database Errors**: Shows detailed error message

## Technical Details

### Files
- `auto_rollover.py`: Core rollover logic
- `inventory_app.py`: Integration and UI controls

### Functions
- `perform_daily_rollover()`: Main rollover logic
- `check_and_rollover()`: Wrapper with silent mode option
- `perform_auto_rollover()`: Auto-runs on app startup
- `manual_rollover()`: Triggered by button click

## Best Practices

1. **Run App Daily**: Start the app each day to trigger automatic rollover
2. **Verify Data**: Check that today's beginning quantities match yesterday's ending
3. **Backup**: Keep regular database backups
4. **Time Zone**: Ensure system time is correct for accurate date detection

## Troubleshooting

**Q: Rollover didn't create records**
- Check if yesterday had any inventory records
- Verify today's records don't already exist

**Q: Duplicate records created**
- The system prevents duplicates automatically
- If this occurs, delete duplicate records manually

**Q: Wrong quantities carried forward**
- Verify yesterday's ending quantities are correct
- Correct yesterday's data and delete today's records
- Run manual rollover again
