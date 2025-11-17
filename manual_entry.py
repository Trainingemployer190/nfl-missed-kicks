#!/usr/bin/env python3
"""
Manual entry mode for missed kicks
Use this when PFR data isn't available yet for current season
"""

import csv
from datetime import datetime

def manual_entry():
    """Manually enter missed kicks"""
    print("="*70)
    print("🏈 NFL MISSED KICKS - MANUAL ENTRY MODE")
    print("="*70)
    print("\nUse this to manually record missed kicks you see during games.")
    print("Press Ctrl+C when done.\n")
    
    week = input("Week number: ")
    year = input("Year (2025): ") or "2025"
    
    kicks = []
    
    while True:
        try:
            print(f"\n--- Kick #{len(kicks) + 1} ---")
            kick_type = input("Type (FG/XP): ").upper()
            if kick_type not in ['FG', 'XP']:
                print("Please enter FG or XP")
                continue
            
            kicker = input("Kicker name: ")
            team = input("Team (3-letter abbreviation): ").upper()
            
            if kick_type == 'FG':
                distance = input("Distance (yards): ")
            else:
                distance = "33"  # Standard XP distance
                print(f"  (Using standard XP distance: {distance} yards)")
            
            opponent = input("Opponent: ").upper()
            notes = input("Notes (optional): ")
            
            kicks.append({
                'week': week,
                'type': 'Field Goal' if kick_type == 'FG' else 'Extra Point',
                'distance': distance,
                'kicker': kicker,
                'team': team,
                'opponent': opponent,
                'confidence': 'High',
                'notes': notes or 'Manual entry'
            })
            
            print(f"✓ Added {kick_type} by {kicker}")
            
            more = input("\nAdd another? (y/n): ").lower()
            if more != 'y':
                break
                
        except KeyboardInterrupt:
            print("\n\nSaving...")
            break
    
    if kicks:
        filename = f"week_{week}_missed_kicks_{year}_manual.csv"
        
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['week', 'type', 'distance', 'kicker', 'team', 'opponent', 'confidence', 'notes'])
            writer.writeheader()
            writer.writerows(kicks)
        
        print(f"\n✓ Saved {len(kicks)} kicks to {filename}")
        print("\n📊 Summary:")
        for i, kick in enumerate(kicks, 1):
            print(f"  {i}. {kick['kicker']} ({kick['team']}) - {kick['type']} - {kick['distance']} yards")
        
        print(f"\n🎯 Ready to practice!")
    else:
        print("\nNo kicks entered.")

if __name__ == "__main__":
    manual_entry()
