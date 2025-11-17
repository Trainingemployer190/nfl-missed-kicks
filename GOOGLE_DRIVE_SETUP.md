# Google Drive Setup Instructions

To enable automatic uploads to Google Drive:

## Step 1: Create Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Create a new project or select an existing one
3. Name it something like "NFL Missed Kicks Tracker"

## Step 2: Enable Google Drive API
1. In the Google Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Google Drive API"
3. Click "Enable"

## Step 3: Create OAuth 2.0 Credentials
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - User Type: External
   - App name: NFL Missed Kicks Tracker
   - Add your email as a test user
4. For Application type, select "Desktop app"
5. Name it "NFL Kicks Desktop"
6. Click "Create"

## Step 4: Download Credentials
1. Click the download button (⬇️) next to your newly created OAuth client ID
2. Save the file as `credentials.json` in your project directory:
   ```
   /Users/chandlerstaton/NFL Missed Kicks/credentials.json
   ```

## Step 5: Run With Upload
```bash
python main.py --upload-drive
```

The first time you run this:
- A browser window will open
- Sign in to your Google account
- Grant permission to access Google Drive
- The authorization is saved in `token.pickle` for future use

## Usage

**Generate CSV and upload to Drive:**
```bash
python main.py --upload-drive
```

**Upload existing CSV files:**
```bash
python google_drive_uploader.py
```

Your CSV files will be uploaded to a folder called "NFL Missed Kicks" in your Google Drive!
