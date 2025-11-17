#!/usr/bin/env python3
"""
Quick test to find missed kicks using Pro Football Reference
"""

from pfr_scraper import PFRScraper

def main():
    print("🏈 Testing Pro Football Reference for missed kicks...")
    print("=" * 50)
    
    scraper = PFRScraper()
    missed_kicks = scraper.get_current_week_missed_kicks()
    
    if missed_kicks:
        print(f"\nFound {len(missed_kicks)} missed kicks:")
        for i, kick in enumerate(missed_kicks, 1):
            print(f"{i}. {kick['type']} - {kick['kicker']} ({kick['team']}) - {kick['missed_count']} missed")
    else:
        print("\nNo missed kicks found in the games analyzed.")
        print("Note: This is testing a limited sample. The ESPN method might be more current.")

if __name__ == "__main__":
    main()