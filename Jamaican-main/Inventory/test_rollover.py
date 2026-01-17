"""
Test script for auto-rollover functionality
This script tests the rollover feature without needing the full GUI
"""

import json
import urllib.request
from datetime import datetime, timedelta
from auto_rollover import perform_daily_rollover, check_and_rollover

# Database configuration (same as in inventory_app.py)
BASE_URL = "https://cpitpjkvthdhkvtauypf.supabase.co/rest/v1"
HEADERS = {
    "apikey": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNwaXRwamt2dGhkaGt2dGF1eXBmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njc3NzExMzMsImV4cCI6MjA4MzM0NzEzM30.6JxKNIt22ttDmn06WZkimKCWQ6AOlLm_sbFRoj2OYJk",
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNwaXRwamt2dGhkaGt2dGF1eXBmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njc3NzExMzMsImV4cCI6MjA4MzM0NzEzM30.6JxKNIt22ttDmn06WZkimKCWQ6AOlLm_sbFRoj2OYJk",
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

def test_rollover():
    """Test the rollover functionality"""
    print("=" * 60)
    print("AUTO-ROLLOVER TEST")
    print("=" * 60)
    
    today = datetime.now().strftime("%Y-%m-%d")
    
    print(f"\nToday's Date: {today}")
    
    # Check if today already has records
    print("\n--- Checking Today's Records (Before Rollover) ---")
    try:
        req = urllib.request.Request(
            f"{BASE_URL}/daily_inventory?record_date=eq.{today}",
            headers=HEADERS
        )
        with urllib.request.urlopen(req) as res:
            today_data_before = json.loads(res.read().decode('utf-8'))
        
        print(f"Found {len(today_data_before)} items for today")
        if today_data_before:
            print("Today already has records. Rollover will be skipped.")
    except Exception as e:
        print(f"Error fetching today's data: {e}")
        return
    
    # Perform rollover
    print("\n--- Performing Rollover ---")
    result = perform_daily_rollover(BASE_URL, HEADERS)
    
    print(f"Success: {result['success']}")
    print(f"Message: {result['message']}")
    print(f"Items Created: {result['items_created']}")
    
    if result.get('skipped'):
        print("(Rollover was skipped)")
    
    # Check today's records after rollover
    if result['items_created'] > 0:
        print("\n--- Checking Today's Records (After Rollover) ---")
        try:
            req = urllib.request.Request(
                f"{BASE_URL}/daily_inventory?record_date=eq.{today}",
                headers=HEADERS
            )
            with urllib.request.urlopen(req) as res:
                today_data_after = json.loads(res.read().decode('utf-8'))
            
            print(f"Found {len(today_data_after)} items for today:")
            for item in today_data_after[:5]:  # Show first 5 items
                print(f"  - {item['item_name']}: beginning_qty = {item['beginning_qty']}, end_qty = {item['end_qty']}")
            if len(today_data_after) > 5:
                print(f"  ... and {len(today_data_after) - 5} more items")
                
        except Exception as e:
            print(f"Error verifying rollover: {e}")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    test_rollover()
