"""
Missed Kick Tracker
Analyzes NFL data to find missed kicks with validation and confidence scoring
"""

from nfl_data import NFLDataFetcher
from pfr_scraper import PFRScraper
from datetime import datetime
import re
import json
import csv
import os

class MissedKickTracker:
    """Tracks and analyzes missed NFL kicks with validation"""
    
    def __init__(self):
        self.data_fetcher = NFLDataFetcher()
        self.pfr_scraper = PFRScraper()
        self.missed_kicks = []
        self.cache_dir = "cache"
        
        # Create cache directory if it doesn't exist
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
    
    def get_missed_kicks_for_week(self, year, week, use_cache=True):
        """
        Get all missed kicks from a specific week with validation
        
        Args:
            year: NFL season year
            week: Week number
            use_cache: Whether to use cached data if available
        
        Returns:
            List of missed kick dicts with confidence scores
        """
        cache_file = os.path.join(self.cache_dir, f"week_{week}_{year}.json")
        
        # Check cache first
        if use_cache and os.path.exists(cache_file):
            print(f"Loading cached data from {cache_file}")
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        print(f"\n{'='*60}")
        print(f"Fetching missed kicks for Week {week}, {year}")
        print(f"{'='*60}\n")
        
        # Use ESPN as primary source (has real-time data with distances)
        print("📊 Fetching ESPN game summaries with play descriptions...")
        espn_kicks = self._get_espn_missed_kicks(year, week)
        
        # PFR as backup/validation (may have delayed data for current season)
        print("\n🔍 Checking Pro Football Reference for validation...")
        pfr_kicks = self.pfr_scraper.get_current_week_missed_kicks(year, week)
        
        # Merge and validate
        print("\n✓ Processing and validating data...")
        if espn_kicks:
            validated_kicks = espn_kicks
            print(f"  Found {len(espn_kicks)} missed kicks from ESPN")
            if pfr_kicks:
                print(f"  PFR validation: {len(pfr_kicks)} missed kicks confirmed")
        else:
            validated_kicks = pfr_kicks
            print(f"  Found {len(pfr_kicks)} missed kicks from PFR (ESPN had no data)")
        
        # Cache the results
        with open(cache_file, 'w') as f:
            json.dump(validated_kicks, f, indent=2)
        print(f"💾 Cached results to {cache_file}")
        
        return validated_kicks
    
    def _get_game_description(self, game):
        """Get a readable description of the game"""
        try:
            teams = game.get('competitions', [{}])[0].get('competitors', [])
            if len(teams) >= 2:
                away_team = teams[0].get('team', {}).get('abbreviation', 'UNK')
                home_team = teams[1].get('team', {}).get('abbreviation', 'UNK')
                return f"{away_team} @ {home_team}"
            return "Unknown matchup"
        except:
            return "Unknown game"
    
    def _get_espn_missed_kicks(self, year, week):
        """Get detailed missed kicks with distances from ESPN summary"""
        missed_kicks = []
        
        # Get games for the week
        games = self.data_fetcher.get_current_week_games(year, week)
        
        for game in games:
            game_id = game.get('id')
            if not game_id:
                continue
                
            # Skip games that haven't started yet
            status = game.get('status', {}).get('type', {}).get('name', '')
            if status in ['STATUS_SCHEDULED', 'STATUS_POSTPONED']:
                continue
            
            print(f"  Analyzing: {self._get_game_description(game)}")
            
            # Use summary endpoint which has drive plays with descriptions AND distances
            game_missed_kicks = self.data_fetcher.get_missed_kicks_from_summary(game_id, game)
            if game_missed_kicks:
                missed_kicks.extend(game_missed_kicks)
        
        return missed_kicks
        """Get a readable description of the game"""
        try:
            teams = game.get('competitions', [{}])[0].get('competitors', [])
            if len(teams) >= 2:
                away_team = teams[0].get('team', {}).get('abbreviation', 'UNK')
                home_team = teams[1].get('team', {}).get('abbreviation', 'UNK')
                return f"{away_team} @ {home_team}"
            return "Unknown matchup"
        except:
            return "Unknown game"
    
    def _extract_missed_kicks(self, play_data, game):
        """Extract missed kicks from play-by-play data"""
        missed_kicks = []
        
        try:
            drives = play_data.get('drives', {}).get('previous', [])
            
            for drive in drives:
                plays = drive.get('plays', [])
                
                for play in plays:
                    kick_info = self._analyze_play_for_missed_kick(play, game)
                    if kick_info:
                        missed_kicks.append(kick_info)
        
        except Exception as e:
            print(f"Error analyzing plays: {e}")
        
        return missed_kicks
    
    def _analyze_play_for_missed_kick(self, play, game):
        """Analyze a single play for missed kicks"""
        try:
            play_type = play.get('type', {}).get('text', '').lower()
            play_text = play.get('text', '').lower()
            
            # Debug: Print all kick-related plays
            if any(term in play_text for term in ['field goal', 'extra point', 'pat', 'kick']):
                print(f"  Found kick play: {play_text[:100]}...")
            
            # Check for field goal attempts - expanded keywords
            if 'field goal' in play_type or 'field goal' in play_text:
                if any(keyword in play_text for keyword in ['missed', 'no good', 'wide', 'short', 'doink', 'off the', 'hits the']):
                    return self._extract_field_goal_info(play, game, 'Field Goal')
            
            # Check for extra point attempts - expanded keywords  
            elif 'extra point' in play_type or 'extra point' in play_text or 'pat' in play_text:
                if any(keyword in play_text for keyword in ['missed', 'no good', 'wide', 'blocked', 'failed', 'unsuccessful']):
                    return self._extract_field_goal_info(play, game, 'Extra Point')
            
            return None
            
        except Exception as e:
            print(f"Error analyzing play: {e}")
            return None
    
    def _extract_field_goal_info(self, play, game, kick_type):
        """Extract information about a missed kick with confidence scoring"""
        try:
            play_text = play.get('text', '')
            participants = play.get('participants', [])
            
            # Extract distance with confidence
            distance, distance_confidence = self.data_fetcher.extract_distance_with_confidence(
                play_text, kick_type
            )
            
            # Get kicker name with confidence
            kicker, kicker_confidence = self.data_fetcher.extract_kicker_name(
                play_text, participants
            )
            
            # Get team information
            team_info = self._get_team_info(play, game)
            
            # Calculate overall confidence
            confidence_levels = {'High': 3, 'Medium': 2, 'Low': 1}
            avg_confidence = (confidence_levels.get(distance_confidence, 1) + 
                            confidence_levels.get(kicker_confidence, 1)) / 2
            
            if avg_confidence >= 2.5:
                overall_confidence = 'High'
            elif avg_confidence >= 1.5:
                overall_confidence = 'Medium'
            else:
                overall_confidence = 'Low'
            
            # Get verification URL from game
            verification_url = game.get('verification_url', '')
            
            return {
                'type': kick_type,
                'distance': distance,
                'distance_confidence': distance_confidence,
                'kicker': kicker or 'Unknown Kicker',
                'kicker_confidence': kicker_confidence,
                'overall_confidence': overall_confidence,
                'team': team_info['team'],
                'opponent': team_info['opponent'],
                'game': self._get_game_description(game),
                'description': play_text,
                'quarter': play.get('period', {}).get('displayValue', 'Unknown'),
                'time': play.get('clock', {}).get('displayValue', 'Unknown'),
                'verification_url': verification_url,
                'source': 'ESPN'
            }
            
        except Exception as e:
            print(f"Error extracting kick info: {e}")
            return None
    
    def _validate_and_merge(self, espn_kicks, pfr_kicks):
        """
        Cross-validate ESPN detailed kicks against PFR aggregate data
        
        Args:
            espn_kicks: Detailed kick list from ESPN
            pfr_kicks: Aggregate miss counts from PFR
        
        Returns:
            Validated and enhanced kick list
        """
        # Group ESPN kicks by kicker and type
        espn_by_kicker = {}
        for kick in espn_kicks:
            key = (kick['kicker'], kick['team'], kick['type'])
            if key not in espn_by_kicker:
                espn_by_kicker[key] = []
            espn_by_kicker[key].append(kick)
        
        # Group PFR kicks by kicker and type
        pfr_by_kicker = {}
        for kick in pfr_kicks:
            key = (kick['kicker'], kick['team'], kick['type'])
            pfr_by_kicker[key] = kick
        
        # Validate counts and flag discrepancies
        validated_kicks = []
        for kick in espn_kicks:
            key = (kick['kicker'], kick['team'], kick['type'])
            
            # Check if PFR confirms this kicker had misses
            if key in pfr_by_kicker:
                pfr_data = pfr_by_kicker[key]
                espn_count = len(espn_by_kicker[key])
                pfr_count = pfr_data['missed_count']
                
                # Flag if counts don't match
                if espn_count != pfr_count:
                    kick['validation_warning'] = (
                        f"ESPN shows {espn_count} misses, PFR shows {pfr_count}"
                    )
                    kick['overall_confidence'] = 'Medium'  # Downgrade confidence
                else:
                    kick['validation_status'] = 'Confirmed by PFR'
            else:
                kick['validation_warning'] = 'Not found in PFR data'
                kick['overall_confidence'] = 'Low'  # Downgrade confidence
            
            validated_kicks.append(kick)
        
        # Check for misses in PFR that ESPN didn't catch
        for key, pfr_data in pfr_by_kicker.items():
            if key not in espn_by_kicker:
                print(f"  ⚠ Warning: PFR shows {pfr_data['missed_count']} missed "
                      f"{pfr_data['type']}(s) for {pfr_data['kicker']} ({pfr_data['team']}) "
                      f"but ESPN didn't find them")
        
        return validated_kicks
    
    def _extract_distance(self, play_text):
        """Deprecated - use data_fetcher.extract_distance_with_confidence instead"""
        distance, _ = self.data_fetcher.extract_distance_with_confidence(play_text, 'Field Goal')
        if distance:
            return f"{distance} yards"
        return "Unknown distance"
    
    def _extract_kicker(self, play):
        """Deprecated - use data_fetcher.extract_kicker_name instead"""
        kicker, _ = self.data_fetcher.extract_kicker_name(play.get('text', ''), play.get('participants', []))
        return kicker or "Unknown Kicker"
    
    def _get_team_info(self, play, game):
        """Get team information for the kick"""
        try:
            # Get team from play data
            team_id = play.get('team', {}).get('id')
            
            # Match with game teams
            competitors = game.get('competitions', [{}])[0].get('competitors', [])
            
            kicking_team = "Unknown Team"
            opponent_team = "Unknown Team"
            
            for competitor in competitors:
                team = competitor.get('team', {})
                if team.get('id') == team_id:
                    kicking_team = team.get('abbreviation', 'Unknown Team')
                else:
                    opponent_team = team.get('abbreviation', 'Unknown Team')
            
            return {
                'team': kicking_team,
                'opponent': opponent_team
            }
            
        except Exception:
            return {
                'team': "Unknown Team",
                'opponent': "Unknown Team"
            }
    
    def display_missed_kicks(self, missed_kicks):
        """Display missed kicks in a formatted table with confidence indicators"""
        if not missed_kicks:
            print("No missed kicks to display.")
            return
        
        # Confidence symbols
        conf_symbols = {
            'High': '✓',
            'Medium': '⚠',
            'Low': '!'
        }
        
        print(f"\n{'#':<3} {'Conf':<4} {'Type':<12} {'Distance':<10} {'Kicker':<20} {'Team':<6} {'vs':<2} {'Opp':<6} {'Q':<2}")
        print("-" * 85)
        
        for i, kick in enumerate(missed_kicks, 1):
            conf_symbol = conf_symbols.get(kick.get('overall_confidence', 'Low'), '?')
            
            # Format distance
            distance = kick.get('distance')
            if distance:
                distance_str = f"{distance} yd"
            else:
                distance_str = "Unknown"
            
            print(f"{i:<3} {conf_symbol:<4} {kick['type']:<12} {distance_str:<10} "
                  f"{kick['kicker']:<20} {kick['team']:<6} {'vs':<2} {kick['opponent']:<6} "
                  f"{kick.get('quarter', '?'):<2}")
            
            # Show warnings if any
            if kick.get('validation_warning'):
                print(f"    ⚠ {kick['validation_warning']}")
        
        print("\nConfidence: ✓ = High, ⚠ = Medium, ! = Low/Needs Verification")
    
    def save_to_csv(self, missed_kicks, week, year):
        """Save missed kicks to CSV file for practice reference"""
        if not missed_kicks:
            print("No kicks to save.")
            return
        
        filename = f"week_{week}_missed_kicks_{year}.csv"
        
        try:
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                
                # Header
                writer.writerow([
                    'Week', 'Type', 'Distance (yd)', 'Kicker', 'Team', 'Opponent',
                    'Quarter', 'Time', 'Confidence', 'Verification URL', 'Notes'
                ])
                
                # Data rows
                for kick in missed_kicks:
                    distance = kick.get('distance', 'Unknown')
                    notes = kick.get('validation_warning', kick.get('validation_status', ''))
                    
                    writer.writerow([
                        week,
                        kick['type'],
                        distance if distance else 'Unknown',
                        kick['kicker'],
                        kick['team'],
                        kick['opponent'],
                        kick.get('quarter', ''),
                        kick.get('time', ''),
                        kick.get('overall_confidence', 'Low'),
                        kick.get('verification_url', ''),
                        notes
                    ])
            
            print(f"✓ Saved to {filename}")
            return filename
            
        except Exception as e:
            print(f"Error saving CSV: {e}")
            return None
    
    def save_to_file(self, missed_kicks, filename):
        """Save missed kicks to a text file (legacy method)"""
        try:
            with open(filename, 'w') as f:
                f.write(f"NFL Missed Kicks - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                
                for i, kick in enumerate(missed_kicks, 1):
                    distance = kick.get('distance', 'Unknown')
                    if distance and isinstance(distance, int):
                        distance_str = f"{distance} yards"
                    else:
                        distance_str = str(distance)
                    
                    f.write(f"{i}. {kick['type']} - {distance_str}\n")
                    f.write(f"   Kicker: {kick['kicker']} ({kick['team']})\n")
                    f.write(f"   Confidence: {kick.get('overall_confidence', 'Unknown')}\n")
                    f.write(f"   Game: {kick['game']}\n")
                    f.write(f"   Quarter: {kick.get('quarter', 'Unknown')}, Time: {kick.get('time', 'Unknown')}\n")
                    
                    if kick.get('verification_url'):
                        f.write(f"   Verify: {kick['verification_url']}\n")
                    
                    if kick.get('validation_warning'):
                        f.write(f"   ⚠ {kick['validation_warning']}\n")
                    
                    f.write(f"   Description: {kick.get('description', 'N/A')}\n\n")
                
                f.write("\n" + "=" * 60 + "\n")
                f.write("Go practice these kicks! 🏈\n")
                
        except Exception as e:
            print(f"Error saving to file: {e}")