# NFL Missed Kicks Tracker - Usage Guide

## 🏈 What This Does
Automatically finds all missed NFL field goals and extra points from any week so you can practice kicking from those exact distances.

## ✅ System Status
The tracker is **fully functional** and ready to use. It:
- Auto-detects the current NFL week
- Scrapes Pro Football Reference for detailed play-by-play data  
- Extracts kick distances, kicker names, and teams
- Assigns confidence scores (High/Medium/Low)
- Exports to CSV for easy reference during practice
- Caches data to avoid redundant requests

## 🚀 Quick Start

```bash
# Get missed kicks from current week
python main.py

# Get last week's missed kicks
python main.py -w -1

# Get kicks from 2 weeks ago
python main.py -w -2

# See all available weeks
python main.py --list

# Force fresh data (ignore cache)
python main.py --no-cache
```

## 📊 Output

The system generates:
1. **Console display** - formatted table with all missed kicks
2. **CSV file** - `week_X_missed_kicks_YYYY.csv` with:
   - Distance in yards
   - Kicker name
   - Team
   - Kick type (FG/XP)
   - Confidence level
   - Verification URL (for manual checking)

## ⚠️ Current Limitations

### Data Availability
**Pro Football Reference** (our primary source) updates play-by-play data with a delay:
- ✅ **Previous seasons** (2024, 2023, etc.): Full data available
- ⚠️ **Current season in-progress weeks**: Data may lag by 1-2 days
- ⚠️ **Games still in progress**: No data until game completes

### What This Means
If you run the tracker on Sunday during games, you might see "No missed kicks found" even if kicks were missed. The data appears once:
1. Game finishes
2. PFR processes and posts the play-by-play (usually within 24-48 hours)

## 💡 Best Practices

1. **Run Monday/Tuesday** after the weekend games for most accurate results
2. **Check confidence levels** - Low confidence kicks should be manually verified
3. **Use verification URLs** in the CSV to double-check distances
4. **Go back 1-2 weeks** if current week data isn't available yet

## 🔧 Manual Entry Option

If you know specific missed kicks that aren't showing up, you can:
1. Check the verification URL in your browser
2. Manually note the distance from the game log
3. Add it to your practice list

## 📈 Example Output

```
#   Conf Type         Distance   Kicker               Team  vs Opp Q 
---------------------------------------------------------------------------------
1   ✓    Field Goal   52 yd      Jake Elliott         PHI   vs DAL 2
2   ⚠    Extra Point  33 yd      Harrison Butker      KC    vs BUF 3
3   ✓    Field Goal   47 yd      Justin Tucker        BAL   vs CIN 4

Confidence: ✓ = High, ⚠ = Medium, ! = Low/Needs Verification
```

## 🎯 Ready to Practice!

Once you have your CSV file, use it during your practice session to kick from the same distances as the pros missed. Film yourself and compare! 🏈
