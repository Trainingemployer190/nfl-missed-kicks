#!/usr/bin/env python3
"""
Manual verification tool for missed kicks
Provides URLs to manually check for missed kicks
"""

def main():
    print("🏈 Manual Missed Kick Verification Tool")
    print("=" * 50)
    print()
    print("Since APIs might be incomplete, here are reliable sources to manually check:")
    print()
    
    sources = [
        {
            'name': 'NFL.com Game Center',
            'url': 'https://www.nfl.com/scores/',
            'instructions': 'Click on each game → View Stats → Kicking stats'
        },
        {
            'name': 'ESPN NFL Scoreboard', 
            'url': 'https://www.espn.com/nfl/scoreboard',
            'instructions': 'Click game → Box Score → Team Stats → Kicking'
        },
        {
            'name': 'Pro Football Reference',
            'url': 'https://www.pro-football-reference.com/years/2024/week_5.htm',
            'instructions': 'Click each game → Kicking table (look for FG/XP misses)'
        },
        {
            'name': 'FantasyPros Kicker Stats',
            'url': 'https://www.fantasypros.com/nfl/stats/kickers.php?range=week',
            'instructions': 'Shows weekly kicker performance including misses'
        }
    ]
    
    for i, source in enumerate(sources, 1):
        print(f"{i}. {source['name']}")
        print(f"   URL: {source['url']}")
        print(f"   How: {source['instructions']}")
        print()
    
    print("🎯 What to look for:")
    print("   • Field Goal attempts vs makes (e.g., 2/3 FG means 1 missed)")
    print("   • Extra Point attempts vs makes (e.g., 3/4 XP means 1 missed)")
    print("   • Distance of missed kicks")
    print("   • Kicker names")
    print()
    print("Then add them manually to practice_kicks.txt for your field session!")

if __name__ == "__main__":
    main()