"""
Pro Football Reference scraper for missed kicks
More reliable source for detailed kicking statistics
"""

import requests
from bs4 import BeautifulSoup, Comment
import re
from datetime import datetime, timedelta

class PFRScraper:
    """Scrapes Pro Football Reference for missed kick data"""
    
    def __init__(self):
        self.base_url = "https://www.pro-football-reference.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        }
    
    def get_current_week_missed_kicks(self, year=None, week=None):
        """
        Get missed kicks from a specific week using PFR
        
        Args:
            year: NFL season year (e.g., 2025)
            week: Week number (1-18)
        
        Returns:
            List of dicts with aggregate missed kick data per kicker
        """
        missed_kicks = []
        
        try:
            # Use provided year/week or detect current
            if year is None or week is None:
                from nfl_calendar import NFLCalendar
                year, week, _ = NFLCalendar.get_current_nfl_week()
            
            week_url = f"{self.base_url}/years/{year}/week_{week}.htm"
            
            print(f"Fetching PFR data from: {week_url}")
            response = requests.get(week_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find game links - updated regex to match actual PFR format
            game_links = soup.find_all('a', href=re.compile(r'/boxscores/\d{8}'))
            
            # Deduplicate game links (same game appears multiple times on page)
            unique_games = {}
            for link in game_links:
                href = link.get('href')
                if href:
                    unique_games[href] = link
            
            game_links = list(unique_games.values())
            
            print(f"Found {len(game_links)} games to analyze")
            
            # Process ALL games (removed limit)
            for game_link in game_links:
                game_url = self.base_url + game_link['href']
                game_missed_kicks = self._scrape_game_missed_kicks(game_url)
                missed_kicks.extend(game_missed_kicks)
            
            return missed_kicks
            
        except Exception as e:
            print(f"Error scraping PFR: {e}")
            return []
    
    def _scrape_game_missed_kicks(self, game_url):
        """
        Scrape missed kicks from a specific game with detailed play-by-play
        Returns detailed kick data with distances
        """
        missed_kicks = []
        
        try:
            print(f"  Analyzing game: {game_url}")
            response = requests.get(game_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract team abbreviations from the scorebox
            teams = {}
            scorebox = soup.find('div', {'class': 'scorebox'})
            if scorebox:
                team_divs = scorebox.find_all('div', {'itemprop': 'performer'})
                for team_div in team_divs:
                    team_link = team_div.find('a', {'itemprop': 'name'})
                    if team_link:
                        team_abbr = team_link.get('href', '').split('/')[-2].upper()
                        team_name = team_link.get_text(strip=True)
                        teams[team_name] = team_abbr
            
            # PFR hides tables in HTML comments - need to parse them
            pbp_table = None
            comments = soup.find_all(string=lambda text: isinstance(text, Comment))
            for comment in comments:
                if 'id="pbp"' in comment:
                    comment_soup = BeautifulSoup(comment, 'html.parser')
                    pbp_table = comment_soup.find('table', {'id': 'pbp'})
                    if pbp_table:
                        break
            
            # Look for play-by-play table with detailed scoring plays
            if pbp_table:
                rows = pbp_table.find_all('tr')
                
                for row in rows:
                    # Look for rows with play descriptions
                    detail_cell = row.find('td', {'class': 'detail'})
                    if not detail_cell:
                        continue
                    
                    play_text = detail_cell.get_text(strip=True)
                    play_text_lower = play_text.lower()
                    
                    # Check for missed field goals
                    if 'field goal' in play_text_lower and any(word in play_text_lower for word in ['missed', 'no good', 'wide', 'short']):
                        kick_info = self._parse_missed_kick(play_text, 'Field Goal', teams, game_url)
                        if kick_info:
                            missed_kicks.append(kick_info)
                    
                    # Check for missed extra points
                    elif ('extra point' in play_text_lower or 'pat' in play_text_lower) and any(word in play_text_lower for word in ['missed', 'no good', 'failed', 'unsuccessful']):
                        kick_info = self._parse_missed_kick(play_text, 'Extra Point', teams, game_url)
                        if kick_info:
                            missed_kicks.append(kick_info)
            
            # Also check scoring summary for missed kicks
            scoring_table = soup.find('table', {'id': 'scoring'})
            if scoring_table:
                rows = scoring_table.find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) >= 3:
                        play_desc = cells[2].get_text(strip=True)
                        play_desc_lower = play_desc.lower()
                        
                        if 'field goal' in play_desc_lower and any(word in play_desc_lower for word in ['missed', 'no good']):
                            kick_info = self._parse_missed_kick(play_desc, 'Field Goal', teams, game_url)
                            if kick_info and kick_info not in missed_kicks:
                                missed_kicks.append(kick_info)
            
        except Exception as e:
            print(f"    Error scraping game: {e}")
        
        return missed_kicks
    
    def _parse_missed_kick(self, play_text, kick_type, teams, game_url):
        """Parse a play description to extract missed kick details"""
        try:
            # Extract distance - look for patterns like "45 yard", "45-yard", etc.
            distance = None
            distance_patterns = [
                r'(\d+)[-\s]yard',
                r'(\d+)[-\s]yd',
                r'(\d+)\s*yard',
            ]
            
            for pattern in distance_patterns:
                match = re.search(pattern, play_text.lower())
                if match:
                    distance = int(match.group(1))
                    break
            
            # For extra points, use standard distance
            if kick_type == 'Extra Point' and not distance:
                distance = 33
            
            # Extract kicker name - usually at the start or after team name
            kicker = None
            words = play_text.split()
            
            # Look for capitalized name patterns (First Last or F.Last)
            for i, word in enumerate(words):
                if word and word[0].isupper() and word not in ['Field', 'Goal', 'Extra', 'Point', 'The']:
                    if i + 1 < len(words) and words[i + 1][0].isupper():
                        kicker = f"{word} {words[i + 1]}"
                        break
                    elif '.' in word:  # Handle F.Last format
                        if i + 1 < len(words):
                            kicker = f"{word} {words[i + 1]}"
                            break
            
            # Extract team
            team = None
            for team_name, team_abbr in teams.items():
                if team_name.lower() in play_text.lower() or team_abbr.lower() in play_text.lower():
                    team = team_abbr
                    break
            
            return {
                'type': kick_type,
                'distance': distance,
                'distance_confidence': 'High' if distance else 'Low',
                'kicker': kicker or 'Unknown Kicker',
                'kicker_confidence': 'High' if kicker else 'Low',
                'team': team or 'Unknown',
                'description': play_text,
                'game_url': game_url,
                'source': 'PFR',
                'overall_confidence': 'High' if (distance and kicker) else 'Medium' if (distance or kicker) else 'Low',
                'verification_url': game_url
            }
            
        except Exception as e:
            print(f"      Error parsing kick: {e}")
            return None