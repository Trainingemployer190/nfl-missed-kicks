#!/usr/bin/env python3
"""Debug script to check what ESPN returns for a specific game"""

import requests
import json

# Get current week scoreboard
url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
params = {'seasontype': '2', 'week': '11'}

response = requests.get(url, timeout=10)
data = response.json()

games = data.get('events', [])
print(f"Found {len(games)} games\n")

if games:
    # Get first completed game
    for game in games:
        status = game.get('status', {}).get('type', {}).get('name', '')
        game_id = game.get('id')
        
        # Get game description
        teams = game.get('competitions', [{}])[0].get('competitors', [])
        if len(teams) >= 2:
            away = teams[0].get('team', {}).get('abbreviation', 'UNK')
            home = teams[1].get('team', {}).get('abbreviation', 'UNK')
            matchup = f"{away} @ {home}"
        else:
            matchup = "Unknown"
        
        print(f"Game: {matchup}")
        print(f"  ID: {game_id}")
        print(f"  Status: {status}")
        
        if status == 'STATUS_FINAL':
            print(f"  ✓ Completed game found!")
            
            # Get play-by-play
            pbp_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/playbyplay"
            pbp_response = requests.get(pbp_url, params={'event': game_id}, timeout=10)
            pbp_data = pbp_response.json()
            
            # Look for kick plays
            drives = pbp_data.get('drives', {}).get('previous', [])
            kick_count = 0
            
            for drive in drives:
                plays = drive.get('plays', [])
                for play in plays:
                    play_text = play.get('text', '').lower()
                    if 'kick' in play_text or 'field goal' in play_text or 'extra point' in play_text:
                        kick_count += 1
                        if 'miss' in play_text or 'no good' in play_text:
                            print(f"\n  🎯 MISSED KICK FOUND:")
                            print(f"     {play.get('text', '')[:150]}")
            
            print(f"\n  Total kick-related plays: {kick_count}")
            break
    else:
        print("\nNo completed games found. All games may be scheduled or in progress.")
