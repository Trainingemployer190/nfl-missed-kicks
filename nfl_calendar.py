"""
NFL Calendar Utility
Handles NFL season and week calculations
"""

from datetime import datetime, timedelta

class NFLCalendar:
    """Manages NFL season dates and week calculations"""
    
    # NFL season configurations
    SEASON_CONFIGS = {
        2024: {
            'season_start': datetime(2024, 9, 5),  # Thursday, Sept 5, 2024
            'regular_season_weeks': 18
        },
        2025: {
            'season_start': datetime(2025, 9, 4),  # Thursday, Sept 4, 2025
            'regular_season_weeks': 18
        },
        2026: {
            'season_start': datetime(2026, 9, 10),  # Thursday, Sept 10, 2026 (estimated)
            'regular_season_weeks': 18
        }
    }
    
    @classmethod
    def get_current_nfl_season(cls):
        """Determine current NFL season year"""
        now = datetime.now()
        current_year = now.year
        
        # If we're in Jan-July, we're in the previous year's season
        if now.month < 8:
            return current_year - 1
        
        return current_year
    
    @classmethod
    def get_season_start(cls, year):
        """Get season start date for a given year"""
        if year in cls.SEASON_CONFIGS:
            return cls.SEASON_CONFIGS[year]['season_start']
        
        # Estimate: First Thursday of September
        for day in range(1, 8):
            candidate = datetime(year, 9, day)
            if candidate.weekday() == 3:  # Thursday
                return candidate
        return datetime(year, 9, 7)  # Fallback
    
    @classmethod
    def get_current_nfl_week(cls):
        """
        Determine current NFL week number
        Returns tuple: (season_year, week_number, is_complete)
        """
        now = datetime.now()
        season_year = cls.get_current_nfl_season()
        season_start = cls.get_season_start(season_year)
        
        # Calculate days since season start
        days_since_start = (now - season_start).days
        
        # Each week runs Thursday-Wednesday (7 days)
        # Week 1 starts on season_start (Thursday)
        week_number = (days_since_start // 7) + 1
        
        # Check if current week is complete
        # Week completes on Wednesday night (day 6 of the week cycle)
        days_into_current_week = days_since_start % 7
        
        # If it's Thursday-Tuesday (days 0-5), week is in progress
        # If it's Wednesday (day 6) or later, week might be complete
        is_complete = days_into_current_week >= 6
        
        # Cap at maximum weeks
        max_weeks = cls.SEASON_CONFIGS.get(season_year, {}).get('regular_season_weeks', 18)
        week_number = min(week_number, max_weeks)
        
        return season_year, week_number, is_complete
    
    @classmethod
    def get_week_info(cls, week_offset=0):
        """
        Get information about a specific week
        
        Args:
            week_offset: 0 for current week, -1 for last week, -2 for two weeks ago, etc.
        
        Returns:
            dict with season_year, week_number, is_complete, start_date, end_date
        """
        season_year, current_week, is_complete = cls.get_current_nfl_week()
        
        # Apply offset
        target_week = current_week + week_offset
        
        # Ensure week is valid
        if target_week < 1:
            target_week = 1
        
        max_weeks = cls.SEASON_CONFIGS.get(season_year, {}).get('regular_season_weeks', 18)
        if target_week > max_weeks:
            target_week = max_weeks
        
        # Calculate date range for the target week
        season_start = cls.get_season_start(season_year)
        week_start = season_start + timedelta(weeks=(target_week - 1))
        week_end = week_start + timedelta(days=6)  # Thursday to Wednesday
        
        # Determine if this week is complete
        now = datetime.now()
        week_is_complete = now > week_end or week_offset < 0
        
        return {
            'season_year': season_year,
            'week_number': target_week,
            'is_complete': week_is_complete,
            'start_date': week_start,
            'end_date': week_end,
            'date_range': f"{week_start.strftime('%b %d')} - {week_end.strftime('%b %d, %Y')}"
        }
    
    @classmethod
    def get_available_weeks(cls):
        """Get list of available weeks (current + past 3)"""
        weeks = []
        for offset in [0, -1, -2, -3]:
            week_info = cls.get_week_info(offset)
            weeks.append(week_info)
        return weeks
    
    @classmethod
    def format_week_display(cls, week_info):
        """Format week information for display"""
        status = "✓ Complete" if week_info['is_complete'] else "⚠ In Progress"
        return (f"Week {week_info['week_number']} ({week_info['season_year']} season) - "
                f"{week_info['date_range']} - {status}")


if __name__ == "__main__":
    # Test the calendar functions
    print("NFL Calendar Test")
    print("=" * 60)
    
    season_year, week_num, is_complete = NFLCalendar.get_current_nfl_week()
    print(f"\nCurrent Season: {season_year}")
    print(f"Current Week: {week_num}")
    print(f"Week Complete: {is_complete}")
    
    print("\n\nAvailable Weeks:")
    print("-" * 60)
    for week in NFLCalendar.get_available_weeks():
        print(NFLCalendar.format_week_display(week))
