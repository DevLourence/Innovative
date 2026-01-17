# Quick Reference: Auto-Rollover Feature

## Visual Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    DAILY INVENTORY ROLLOVER                         │
└─────────────────────────────────────────────────────────────────────┘

   YESTERDAY (Jan 15)              ROLLOVER              TODAY (Jan 16)
   ═════════════════              ═══════════           ═══════════════
   
   ┌──────────────┐                                     ┌──────────────┐
   │   FLOUR      │                                     │   FLOUR      │
   │ End: 50 kg   │ ─────────────────────────────────> │ Begin: 50 kg │
   └──────────────┘         Auto-copy on new day       │ Added: 0     │
                                                        │ Out: 0       │
   ┌──────────────┐                                     │ End: 50 kg   │
   │   SUGAR      │                                     └──────────────┘
   │ End: 75 kg   │ ─────────────────────────────────>  
   └──────────────┘         🔄 Automatic               ┌──────────────┐
                                                        │   SUGAR      │
   ┌──────────────┐                                     │ Begin: 75 kg │
   │   RICE       │                                     │ Added: 0     │
   │ End: 120 kg  │ ─────────────────────────────────> │ Out: 0       │
   └──────────────┘                                     │ End: 75 kg   │
                                                        └──────────────┘
                                                        
                                                        ┌──────────────┐
                                                        │   RICE       │
                                                        │ Begin: 120 kg│
                                                        │ Added: 0     │
                                                        │ Out: 0       │
                                                        │ End: 120 kg  │
                                                        └──────────────┘
```

## How to Use

### Automatic (Recommended)
1. **Just open the app each day** ✨
   - Rollover happens automatically
   - You'll see a notification if new records were created
   - No manual work needed!

### Manual (If Needed)
1. Click **🔄 NEW DAY ROLLOVER** button in sidebar
2. Wait for confirmation message
3. Check daily view to verify

## When Rollover Happens

✅ **Rollover WILL happen when:**
- Today has NO inventory records
- Yesterday HAS inventory records
- You open the app OR click the rollover button

❌ **Rollover will NOT happen when:**
- Today already has records (prevents duplicates)
- Yesterday has no records (nothing to copy)

## Button Location

```
┌─────────────────────┐
│  SIDEBAR            │
├─────────────────────┤
│ 🏠 HOME             │
│─────────────────────│
│ 📊 DAILY LOGS       │
│ 📈 MONTHLY REPORT   │
│ ⚙️ SETTINGS         │
│ 🔄 NEW DAY ROLLOVER │ ← Click here for manual rollover
└─────────────────────┘
```

## Example Day-to-Day

### Monday (Jan 15)
- Start: 100 units
- Add: 20 units
- Out: 30 units
- **End: 90 units**

### Tuesday (Jan 16) - App Startup
🔄 **Auto-rollover runs automatically!**
- **Begin: 90 units** (from Monday's end)
- Add: 15 units
- Out: 25 units
- **End: 80 units**

### Wednesday (Jan 17) - App Startup
🔄 **Auto-rollover runs automatically!**
- **Begin: 80 units** (from Tuesday's end)
- Ready for new transactions!

## Notifications You'll See

### Success Messages
- ✅ "Successfully created X items for YYYY-MM-DD"
- ℹ️ "Today (YYYY-MM-DD) already has X records" (skipped)

### Info Messages
- ℹ️ "No records found for yesterday (YYYY-MM-DD)"

### Error Messages (Rare)
- ❌ "Failed to perform rollover: [error details]"

## Tips

💡 **Best Practice**: Open the app at the start of each business day

💡 **Verification**: After rollover, check that today's beginning quantities match yesterday's ending quantities

💡 **Manual Control**: Use the button if you need to re-run rollover for any reason

## Troubleshooting

**Q: I don't see today's records after opening the app**
- Check if yesterday had any inventory
- Click "🔄 NEW DAY ROLLOVER" manually
- Check the date selectors are set to today

**Q: The rollover button does nothing**
- Today's records may already exist
- Check the notification message for details

**Q: Quantities don't match**
- Verify yesterday's ending quantities were correct
- If needed, delete today's records and run rollover again

## Quick Test

Want to test the feature?
```bash
python test_rollover.py
```

This shows exactly what will happen when rollover runs!

---

**That's it!** The feature is designed to work automatically in the background. 
Just open your app each day and your inventory will be ready to go! 🎉
