"""
NFL Data Fetcher
Handles fetching and parsing NFL game data with enhanced distance extraction
"""

import requests
from datetime import datetime, timedelta
import json
import re

class NFLDataFetcher:
    """Fetches NFL data from various sources"""
    
    def __init__(self):
        self.base_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Comprehensive regex patterns for distance extraction
        self.distance_patterns = [
            r'(\d+)[-\s]yard',           # "45-yard" or "45 yard"
            r'(\d+)[-\s]yd',             # "45-yd" or "45 yd"
            r'(\d+)\s*yard',             # "45yard" or "45 yard"
            r'from\s+(\d+)',             # "from 45"
            r'(\d+)\s*yd\s*field\s*goal', # "45 yd field goal"
            r'(\d+)\s*yarder',           # "45 yarder"
            r'at\s+(\d+)\s*yard',        # "at 45 yard"
        ]
    
    def get_current_week_games(self, year=None, week=None):
        """Get games from a specific NFL week"""
        try:
            # Get scoreboard - ESPN API returns current/recent games by default
            url = f"{self.base_url}/scoreboard"
            params = {}
            
            # If specific week requested, try to get those games
            # ESPN API uses dates, not week numbers directly
            if year and week:
                from nfl_calendar import NFLCalendar
                # Calculate the week info
                season_year, current_week, _ = NFLCalendar.get_current_nfl_week()
                offset = week - current_week
                week_info = NFLCalendar.get_week_info(offset)
                
                # Try using the week parameter (ESPN sometimes supports this)
                params = {
                    'seasontype': '2',  # Regular season
                    'week': str(week)
                }
            
            print(f"  Fetching from ESPN API: {url} with params: {params}")
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Also get game URL for verification links
            games = data.get('events', [])
            for game in games:
                game_id = game.get('id')
                if game_id:
                    game['verification_url'] = f"https://www.espn.com/nfl/game/_/gameId/{game_id}"
            
            print(f"  Found {len(games)} games from ESPN")
            return games
            
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch NFL data: {e}")
    
    def get_game_details(self, game_id):
        """Get detailed information for a specific game"""
        try:
            url = f"{self.base_url}/summary"
            params = {'event': game_id}
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            print(f"Warning: Could not fetch details for game {game_id}: {e}")
            return None
    
    def get_missed_kicks_from_summary(self, game_id, game_info):
        """
        Extract missed kicks WITH DISTANCES from ESPN's game summary
        Uses drive plays which have full text descriptions including distances
        """
        try:
            summary = self.get_game_details(game_id)
            if not summary:
                return []
            
            missed_kicks = []
            
            # Get team mappings from game info
            competition = game_info.get('competitions', [{}])[0]
            competitors = competition.get('competitors', [])
            teams = {}
            opponent_map = {}
            
            for comp in competitors:
                team = comp.get('team', {})
                team_id = str(team.get('id', ''))  # Convert to string for consistent matching
                team_abbr = team.get('abbreviation')
                if team_id and team_abbr:
                    teams[team_id] = team_abbr
                    # Map each team to its opponent
                    for other_comp in competitors:
                        other_team = other_comp.get('team', {})
                        other_id = str(other_team.get('id', ''))
                        if other_id and other_id != team_id:
                            opponent_map[team_id] = other_team.get('abbreviation', 'UNK')
            
            # Check all drives for missed kicks with play descriptions
            drives = summary.get('drives', {}).get('previous', [])
            for drive in drives:
                plays = drive.get('plays', [])
                for play in plays:
                    play_text = play.get('text', '')
                    if not play_text:
                        continue
                    
                    # Skip plays that were negated by penalties
                    if 'No Play' in play_text or 'no play' in play_text.lower():
                        continue
                    
                    play_text_lower = play_text.lower()
                    
                    # Extract team ID from teamParticipants (the offense team is the kicking team)
                    team_id = ''
                    team_participants = play.get('teamParticipants', [])
                    for participant in team_participants:
                        if participant.get('type') == 'offense':
                            team_id = str(participant.get('id', ''))
                            break
                    
                    # Look for missed field goals
                    if 'field goal' in play_text_lower:
                        if any(word in play_text_lower for word in ['miss', 'no good', 'wide', 'short', 'blocked']):
                            distance, dist_conf = self.extract_distance_with_confidence(play_text, 'Field Goal')
                            kicker, kick_conf = self.extract_kicker_name(play_text, None)
                            
                            # Calculate overall confidence
                            conf_map = {'High': 3, 'Medium': 2, 'Low': 1}
                            avg_conf = (conf_map.get(dist_conf, 1) + conf_map.get(kick_conf, 1)) / 2
                            overall_conf = 'High' if avg_conf >= 2.5 else 'Medium' if avg_conf >= 1.5 else 'Low'
                            
                            kick_data = {
                                'type': 'Field Goal',
                                'distance': distance,
                                'distance_confidence': dist_conf,
                                'kicker': kicker or 'Unknown Kicker',
                                'kicker_confidence': kick_conf,
                                'overall_confidence': overall_conf,
                                'team': teams.get(team_id, 'UNK'),
                                'opponent': opponent_map.get(team_id, 'UNK'),
                                'description': play_text,
                                'verification_url': f"https://www.espn.com/nfl/game/_/gameId/{game_id}",
                                'source': 'ESPN'
                            }
                            
                            # Avoid duplicates based on description
                            if not any(k.get('description') == play_text for k in missed_kicks):
                                missed_kicks.append(kick_data)
                    
                    # Look for missed extra points
                    elif 'extra point' in play_text_lower or 'pat' in play_text_lower:
                        if any(word in play_text_lower for word in ['miss', 'no good', 'fail', 'blocked', 'unsuccessful']):
                            kicker, kick_conf = self.extract_kicker_name(play_text, None)
                            
                            kick_data = {
                                'type': 'Extra Point',
                                'distance': 33,
                                'distance_confidence': 'High',
                                'kicker': kicker or 'Unknown Kicker',
                                'kicker_confidence': kick_conf,
                                'overall_confidence': 'High' if kicker else 'Medium',
                                'team': teams.get(team_id, 'UNK'),
                                'opponent': opponent_map.get(team_id, 'UNK'),
                                'description': play_text,
                                'verification_url': f"https://www.espn.com/nfl/game/_/gameId/{game_id}",
                                'source': 'ESPN'
                            }
                            
                            if not any(k.get('description') == play_text for k in missed_kicks):
                                missed_kicks.append(kick_data)
            
            return missed_kicks
            
        except Exception as e:
            print(f"    Error extracting kicks from summary: {e}")
            return []
    
    def get_play_by_play(self, game_id):
        """Get play-by-play data for a game"""
        try:
            url = f"{self.base_url}/playbyplay"
            params = {'event': game_id}
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            print(f"Warning: Could not fetch play-by-play for game {game_id}: {e}")
            return None
    
    def extract_distance_with_confidence(self, play_text, kick_type):
        """
        Extract kick distance from play text with confidence scoring
        
        Returns: tuple (distance_yards, confidence_level)
        confidence_level: 'High', 'Medium', 'Low'
        """
        play_text_lower = play_text.lower()
        
        # Extra points have standardized distance (33 yards after 2015 rule change)
        if kick_type == 'Extra Point':
            return 33, 'High'
        
        # Try each regex pattern in order of reliability
        for i, pattern in enumerate(self.distance_patterns):
            match = re.search(pattern, play_text_lower, re.IGNORECASE)
            if match:
                try:
                    distance = int(match.group(1))
                    
                    # Validate distance is reasonable (15-70 yards for FG)
                    if 15 <= distance <= 70:
                        # First few patterns are most reliable
                        confidence = 'High' if i < 3 else 'Medium'
                        return distance, confidence
                except (ValueError, IndexError):
                    continue
        
        # No distance found
        return None, 'Low'
    
    def extract_kicker_name(self, play_text, participants=None):
        """
        Extract kicker name from play data
        
        Args:
            play_text: The play description text
            participants: List of participant data from play
        
        Returns: tuple (kicker_name, confidence_level)
        """
        # Try participants first (most reliable)
        if participants:
            for participant in participants:
                athlete = participant.get('athlete', {})
                if athlete:
                    name = athlete.get('displayName')
                    if name:
                        return name, 'High'
        
        # Clean the play text first
        # Remove common prefixes
        clean_text = play_text
        for prefix in ['TOUCHDOWN.', 'TOUCHDOWN', 'PENALTY.', 'PENALTY']:
            clean_text = clean_text.replace(prefix, '').strip()
        
        # Try specific patterns for kicks
        # Pattern 1: "A.Borregales 45 yard field goal" - abbreviated first name with period
        pattern1 = r'^([A-Z]\.[A-Z][a-z]+)\s+\d+\s+yard\s+(?:field goal|extra point)'
        match = re.search(pattern1, clean_text)
        if match:
            return match.group(1), 'High'
        
        # Pattern 2: "Name extra point is no good" or "Full Name 45-yard field goal"
        pattern2 = r'^([A-Z][a-z]+\.?\s+[A-Z][a-z]+)\s+(?:\d+-?yard\s+)?(?:extra point|field goal)'
        match = re.search(pattern2, clean_text)
        if match:
            return match.group(1), 'High'
        
        # Pattern 3: "Name's 45-yard field goal" or "Name missed"
        pattern3 = r'^([A-Z][a-z]+\.?\s+[A-Z][a-z]+)(?:\'s|\s+missed)'
        match = re.search(pattern3, clean_text)
        if match:
            return match.group(1), 'High'
        
        # Fallback: Parse from play text
        # Common patterns: "Name missed", "Name's 45-yard"
        words = clean_text.split()
        
        # Look for capitalized name before kick-related words
        kick_words = ['missed', 'attempt', 'kick', 'field', 'goal', 'extra', 'point']
        
        for i, word in enumerate(words):
            if word.lower() in kick_words and i > 0:
                # Check previous 1-2 words for capitalized names
                potential_name = []
                for j in range(max(0, i-2), i):
                    if words[j] and words[j][0].isupper():
                        potential_name.append(words[j].rstrip("'s"))
                
                if potential_name:
                    return ' '.join(potential_name), 'Medium'
        
        return None, 'Low'