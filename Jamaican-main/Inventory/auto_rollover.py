"""
Auto Rollover Module
Automatically carries forward yesterday's ending quantities to today's beginning quantities
"""

import json
import urllib.request
from datetime import datetime, timedelta


def perform_daily_rollover(base_url, headers):
    """
    Automatically create today's inventory records with yesterday's ending quantities.
    
    Args:
        base_url: Supabase API base URL
        headers: API headers with authentication
        
    Returns:
        dict: Status with 'success', 'message', and 'items_created' count
    """
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Step 1: Check if today's records already exist
        check_req = urllib.request.Request(
            f"{base_url}/daily_inventory?record_date=eq.{today}",
            headers=headers
        )
        
        with urllib.request.urlopen(check_req) as res:
            today_records = json.loads(res.read().decode('utf-8'))
        
        # If records exist for today, skip rollover
        if today_records:
            return {
                'success': True,
                'message': f'Today ({today}) already has {len(today_records)} records',
                'items_created': 0,
                'skipped': True
            }
        
        # Step 2: Find the most recent date BEFORE today that has records
        # We query for records with date < today, ordered by date descending, limit 1
        latest_date_req = urllib.request.Request(
            f"{base_url}/daily_inventory?record_date=lt.{today}&order=record_date.desc&limit=1",
            headers=headers
        )
        
        with urllib.request.urlopen(latest_date_req) as res:
            latest_record_sample = json.loads(res.read().decode('utf-8'))
        
        if not latest_record_sample:
            return {
                'success': True,
                'message': 'No previous records found to rollover',
                'items_created': 0,
                'skipped': True
            }
        
        last_recorded_date = latest_record_sample[0]['record_date']
        
        # Step 3: Get all records from that last recorded date
        yesterday_req = urllib.request.Request(
            f"{base_url}/daily_inventory?record_date=eq.{last_recorded_date}",
            headers=headers
        )
        
        with urllib.request.urlopen(yesterday_req) as res:
            last_day_records = json.loads(res.read().decode('utf-8'))
        
        # Step 3: Create today's records with yesterday's ending quantities
        items_created = 0
        for item in last_day_records:
            new_record = {
                'record_date': today,
                'item_name': item['item_name'],
                'beginning_qty': int(float(item['end_qty'])), 
                'added_qty': 0,
                'out_qty': 0,
                'end_qty': int(float(item['end_qty']))
            }
            
            # Insert the new record
            insert_req = urllib.request.Request(
                f"{base_url}/daily_inventory",
                data=json.dumps(new_record).encode(),
                headers=headers,
                method="POST"
            )
            
            urllib.request.urlopen(insert_req)
            items_created += 1
        
        return {
            'success': True,
            'message': f'Successfully created {items_created} items for {today}',
            'items_created': items_created,
            'skipped': False
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Failed to perform rollover: {str(e)}',
            'items_created': 0,
            'error': str(e)
        }


def check_and_rollover(base_url, headers, silent=False):
    """
    Check if rollover is needed and perform it.
    
    Args:
        base_url: Supabase API base URL
        headers: API headers with authentication
        silent: If True, don't return detailed messages
        
    Returns:
        dict: Rollover status
    """
    result = perform_daily_rollover(base_url, headers)
    
    if silent and result.get('skipped'):
        # Don't report if records already exist and we're in silent mode
        return None
    
    return result
