#!/usr/bin/env python3
"""
NFL Missed Kicks Tracker
Main application entry point with week selection and validation
"""

from kick_tracker import MissedKickTracker
from nfl_calendar import NFLCalendar
from google_drive_uploader import GoogleDriveUploader
from datetime import datetime
import argparse
import sys

def display_week_banner(week_info):
    """Display week information banner"""
    print("\n" + "="*70)
    print(f"🏈 NFL MISSED KICKS TRACKER")
    print("="*70)
    print(f"Week {week_info['week_number']} - {week_info['season_year']} Season")
    print(f"Date Range: {week_info['date_range']}")
    
    if not week_info['is_complete']:
        print("\n⚠️  WARNING: This week is still in progress!")
        print("    Results may be incomplete. Some games may not have finished yet.")
    
    print("="*70 + "\n")

def main():
    """Main function to run the missed kicks tracker"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Track missed NFL kicks for practice sessions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s              # Get current week's missed kicks
  %(prog)s -w -1        # Get last week's missed kicks
  %(prog)s -w -2        # Get missed kicks from 2 weeks ago
  %(prog)s --list       # List available weeks
  %(prog)s --no-cache   # Fetch fresh data (ignore cache)
        """
    )
    
    parser.add_argument(
        '-w', '--week-offset',
        type=int,
        default=0,
        help='Week offset: 0=current week, -1=last week, -2=two weeks ago, -3=three weeks ago (default: 0)'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List available weeks and exit'
    )
    
    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Fetch fresh data instead of using cache'
    )
    
    parser.add_argument(
        '--csv',
        action='store_true',
        help='Save results to CSV file (default: True)',
        default=True
    )
    
    parser.add_argument(
        '--upload-drive',
        action='store_true',
        help='Upload CSV files to Google Drive after generation'
    )
    
    args = parser.parse_args()
    
    # List available weeks if requested
    if args.list:
        print("\n🏈 Available Weeks:\n")
        print("-" * 70)
        for i, week in enumerate(NFLCalendar.get_available_weeks()):
            offset_str = f"(--week-offset {i * -1})" if i > 0 else "(current)"
            print(f"{NFLCalendar.format_week_display(week)} {offset_str}")
        print("-" * 70)
        return
    
    # Validate week offset
    if args.week_offset > 0:
        print("Error: Week offset must be 0 or negative (e.g., -1 for last week)")
        sys.exit(1)
    
    if args.week_offset < -3:
        print("Error: This tool supports up to 3 weeks back (--week-offset -3)")
        sys.exit(1)
    
    # Get week information
    week_info = NFLCalendar.get_week_info(args.week_offset)
    
    # Display banner
    display_week_banner(week_info)
    
    # Create tracker
    tracker = MissedKickTracker()
    
    try:
        # Get missed kicks for the specified week
        use_cache = not args.no_cache
        missed_kicks = tracker.get_missed_kicks_for_week(
            week_info['season_year'],
            week_info['week_number'],
            use_cache=use_cache
        )
        
        if not missed_kicks:
            print("\n✅ No missed kicks found for this week! Perfect kicking! 🎉\n")
            return
        
        print(f"\n📊 Found {len(missed_kicks)} missed kicks:\n")
        
        # Display results
        tracker.display_missed_kicks(missed_kicks)
        
        # Save to CSV
        if args.csv:
            print()
            csv_file = tracker.save_to_csv(
                missed_kicks,
                week_info['week_number'],
                week_info['season_year']
            )
            
            # Upload to Google Drive if requested
            if args.upload_drive:
                print("\n📤 Uploading to Google Drive...")
                uploader = GoogleDriveUploader()
                if uploader.authenticate():
                    uploader.get_or_create_folder()
                    uploader.upload_file(csv_file)
            
            # Count kicks needing verification
            low_confidence = [k for k in missed_kicks if k.get('overall_confidence') == 'Low']
            if low_confidence:
                print(f"\n⚠️  {len(low_confidence)} kick(s) flagged for manual verification")
                print("   Check the 'Verification URL' column in the CSV file")
        
        print("\n" + "="*70)
        print("🎯 Ready to practice! Use the CSV file for your practice session.")
        print("="*70 + "\n")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Please check your internet connection and try again.\n")
        sys.exit(1)

if __name__ == "__main__":
    main()