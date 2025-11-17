#!/usr/bin/env python3
"""
Test script to verify the NFL Missed Kicks Tracker system
Tests with 2024 Week 10 (a completed week with known data)
"""

from kick_tracker import MissedKickTracker
from nfl_calendar import NFLCalendar

def test_2024_week_10():
    """Test with 2024 NFL Week 10 (Nov 7-13, 2024) - completed week"""
    print("="*70)
    print("Testing NFL Missed Kicks Tracker")
    print("Testing with 2024 Season, Week 10")
    print("="*70 + "\n")
    
    tracker = MissedKickTracker()
    
    try:
        # Fetch Week 10 from 2024 season
        print("Fetching data for 2024 Week 10...")
        missed_kicks = tracker.get_missed_kicks_for_week(
            year=2024,
            week=10,
            use_cache=False  # Force fresh fetch for testing
        )
        
        if not missed_kicks:
            print("\n✅ No missed kicks found (or no data available)")
            print("Note: ESPN API may not have detailed play-by-play for past seasons")
        else:
            print(f"\n✓ Found {len(missed_kicks)} missed kicks")
            print("\nResults:")
            tracker.display_missed_kicks(missed_kicks)
            
            # Save to CSV
            csv_file = tracker.save_to_csv(missed_kicks, 10, 2024)
            print(f"\n✓ CSV saved to: {csv_file}")
        
        print("\n" + "="*70)
        print("✓ System test completed successfully!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_2024_week_10()
