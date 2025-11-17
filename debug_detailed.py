#!/usr/bin/env python3
"""Detailed debug to see what's in ESPN play-by-play data"""

import requests
import json

# Get Week 10 scoreboard
url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
params = {'seasontype': '2', 'week': '10'}

response = requests.get(url, timeout=10)
data = response.json()

games = data.get('events', [])
print(f"Week 10 - Found {len(games)} games\n")

# Pick first completed game
for game in games:
    status = game.get('status', {}).get('type', {}).get('name', '')
    game_id = game.get('id')
    
    teams = game.get('competitions', [{}])[0].get('competitors', [])
    if len(teams) >= 2:
        away = teams[0].get('team', {}).get('abbreviation', 'UNK')
        home = teams[1].get('team', {}).get('abbreviation', 'UNK')
        matchup = f"{away} @ {home}"
    else:
        matchup = "Unknown"
    
    if status == 'STATUS_FINAL':
        print(f"✓ Completed Game: {matchup} (ID: {game_id})")
        
        # Get play-by-play
        pbp_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/playbyplay"
        pbp_response = requests.get(pbp_url, params={'event': game_id}, timeout=10)
        pbp_data = pbp_response.json()
        
        print(f"\nPlay-by-play structure:")
        print(f"  Keys: {list(pbp_data.keys())}")
        
        if 'drives' in pbp_data:
            drives = pbp_data['drives']
            print(f"  Drives keys: {list(drives.keys())}")
            
            if 'previous' in drives:
                prev_drives = drives['previous']
                print(f"  Number of previous drives: {len(prev_drives)}")
                
                if prev_drives:
                    print(f"\nChecking first drive structure:")
                    first_drive = prev_drives[0]
                    print(f"  Drive keys: {list(first_drive.keys())}")
                    
                    if 'plays' in first_drive:
                        plays = first_drive['plays']
                        print(f"  Number of plays in first drive: {len(plays)}")
                        
                        if plays:
                            print(f"\nFirst play structure:")
                            first_play = plays[0]
                            print(f"  Play keys: {list(first_play.keys())}")
                            print(f"  Play text: {first_play.get('text', 'N/A')}")
                            
                            if 'type' in first_play:
                                print(f"  Play type: {first_play['type']}")
                
                # Look for any kick-related plays
                print(f"\n\nSearching for kick-related plays in all drives...")
                kick_plays = []
                for i, drive in enumerate(prev_drives):
                    for j, play in enumerate(drive.get('plays', [])):
                        text = play.get('text', '').lower()
                        play_type = play.get('type', {})
                        
                        if any(word in text for word in ['kick', 'field goal', 'extra point', 'pat']):
                            kick_plays.append({
                                'drive': i,
                                'play': j,
                                'text': play.get('text', '')[:200],
                                'type': play_type
                            })
                
                print(f"Found {len(kick_plays)} kick-related plays")
                for kp in kick_plays[:5]:  # Show first 5
                    print(f"\n  Drive {kp['drive']}, Play {kp['play']}:")
                    print(f"    Type: {kp['type']}")
                    print(f"    Text: {kp['text']}")
        
        break
else:
    print("No completed games found")
