"""
Alternative NFL Data Fetcher using SportsData.io API
More comprehensive data including detailed play information
"""

import requests
from datetime import datetime
import os

class SportsDataFetcher:
    """Fetches NFL data from SportsData.io API"""
    
    def __init__(self, api_key=None):
        # Free tier available at https://sportsdata.io/
        # Sign up for free API key
        self.api_key = api_key or os.getenv('SPORTSDATA_API_KEY')
        self.base_url = "https://api.sportsdata.io/v3/nfl"
        
        if not self.api_key:
            print("⚠️  No SportsData.io API key found.")
            print("   Sign up for free at: https://sportsdata.io/")
            print("   Then set: export SPORTSDATA_API_KEY='your_key'")
    
    def get_current_week_games(self):
        """Get current week games with detailed stats"""
        if not self.api_key:
            return []
            
        try:
            # Get current season and week
            url = f"{self.base_url}/scores/json/CurrentWeek"
            headers = {"Ocp-Apim-Subscription-Key": self.api_key}
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            current_week = response.json()
            season = current_week.get('Season', 2024)
            week = current_week.get('Week', 1)
            
            # Get games for current week
            games_url = f"{self.base_url}/scores/json/ScoresByWeek/{season}/{week}"
            games_response = requests.get(games_url, headers=headers, timeout=10)
            games_response.raise_for_status()
            
            return games_response.json()
            
        except requests.RequestException as e:
            print(f"Error fetching from SportsData.io: {e}")
            return []
    
    def get_play_by_play(self, game_id):
        """Get detailed play-by-play including kicking plays"""
        if not self.api_key:
            return None
            
        try:
            url = f"{self.base_url}/pbp/json/PlayByPlayDelta/{game_id}"
            headers = {"Ocp-Apim-Subscription-Key": self.api_key}
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            print(f"Warning: Could not fetch play-by-play for game {game_id}: {e}")
            return None