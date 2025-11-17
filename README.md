# NFL Missed Kicks Tracker 🏈

A Python application that tracks missed field goals and extra points from the current NFL week, providing you with the exact distances and kicker information so you can practice those specific kicks on the field.

## Features

- ✅ Fetches current week NFL game data
- ✅ Identifies missed field goals and extra points
- ✅ Shows kick distance, kicker name, and team information
- ✅ Displays results in a clean table format
- ✅ Option to save results to a file for reference

## Installation

1. Make sure you have Python 3.7+ installed
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the main script to get this week's missed kicks:

```bash
python main.py
```

The application will:
1. Fetch data from current NFL games
2. Analyze play-by-play data for missed kicks
3. Display a formatted table with:
   - Kick type (Field Goal or Extra Point)
   - Distance of the missed kick
   - Kicker's name
   - Team information
   - Game quarter and time

## Example Output

```
🏈 NFL Missed Kicks Tracker
========================================

Found 3 missed kicks this week:

#   Type         Distance     Kicker               Team   vs Opp    Quarter
--------------------------------------------------------------------------------
1   Field Goal   47 yards     Justin Tucker        BAL    vs CIN    3
2   Extra Point  19 yards     Daniel Carlson       LV     vs DEN    2
3   Field Goal   52 yards     Matt Prater          ARI    vs SF     4
```

## Data Sources

- ESPN NFL API for game data and play-by-play information
- Real-time updates during game weeks
- Covers all NFL regular season and playoff games

## Practice Tips

- Field goals from 40+ yards: Focus on leg strength and follow-through
- Extra points: Work on consistency and routine
- Consider weather conditions that may have affected the original kicks
- Practice from similar hash marks when possible

## File Structure

```
/
├── main.py              # Main application entry point
├── nfl_data.py          # NFL data fetching and API handling
├── kick_tracker.py      # Missed kick analysis logic
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Dependencies

- `requests` - For API calls to fetch NFL data
- `beautifulsoup4` - For parsing HTML content if needed
- `pandas` - For data manipulation and analysis
- `python-dateutil` - For date/time handling

## Notes

- The application requires an internet connection to fetch current NFL data
- Data availability depends on ESPN's API and may have slight delays
- Some older or pre-season games might have limited play-by-play data
- Extra points are typically from 19-20 yard distance

## Contributing

Feel free to submit issues or pull requests to improve the accuracy of kick detection or add new features!

## License

This project is for educational and personal use. NFL data is provided by ESPN's public API.

---

**Good luck with your practice! 🥅**