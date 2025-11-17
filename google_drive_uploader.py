"""
Google Drive Uploader for NFL Missed Kicks CSV files
"""
import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# If modifying these scopes, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class GoogleDriveUploader:
    def __init__(self):
        self.service = None
        self.folder_id = None
        
    def authenticate(self):
        """Authenticate with Google Drive API"""
        creds = None
        
        # The file token.pickle stores the user's access and refresh tokens
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)
                
        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    print("\n❌ ERROR: credentials.json not found!")
                    print("\nTo set up Google Drive uploads:")
                    print("1. Go to https://console.cloud.google.com/")
                    print("2. Create a new project or select existing")
                    print("3. Enable Google Drive API")
                    print("4. Create OAuth 2.0 credentials (Desktop app)")
                    print("5. Download credentials.json to this directory")
                    return False
                    
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
                
            # Save the credentials for the next run
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)
                
        self.service = build('drive', 'v3', credentials=creds)
        return True
        
    def get_or_create_folder(self, folder_name='NFL Missed Kicks'):
        """Get or create the folder for CSV files"""
        if not self.service:
            return None
            
        # Search for existing folder
        query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        results = self.service.files().list(
            q=query,
            spaces='drive',
            fields='files(id, name)'
        ).execute()
        
        folders = results.get('files', [])
        
        if folders:
            self.folder_id = folders[0]['id']
            print(f"✓ Using existing folder: {folder_name}")
        else:
            # Create new folder
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()
            self.folder_id = folder.get('id')
            print(f"✓ Created new folder: {folder_name}")
            
        return self.folder_id
        
    def upload_file(self, file_path):
        """Upload CSV file to Google Drive"""
        if not self.service or not self.folder_id:
            return False
            
        file_name = os.path.basename(file_path)
        
        # Check if file already exists in folder
        query = f"name='{file_name}' and '{self.folder_id}' in parents and trashed=false"
        results = self.service.files().list(
            q=query,
            spaces='drive',
            fields='files(id, name)'
        ).execute()
        
        existing_files = results.get('files', [])
        
        file_metadata = {
            'name': file_name,
            'parents': [self.folder_id]
        }
        
        media = MediaFileUpload(file_path, mimetype='text/csv')
        
        if existing_files:
            # Update existing file
            file_id = existing_files[0]['id']
            file = self.service.files().update(
                fileId=file_id,
                media_body=media
            ).execute()
            print(f"✓ Updated in Google Drive: {file_name}")
        else:
            # Create new file
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()
            print(f"✓ Uploaded to Google Drive: {file_name}")
            
        return True
        
    def upload_csv_files(self):
        """Upload all CSV files from current directory"""
        if not self.authenticate():
            return False
            
        if not self.get_or_create_folder():
            return False
            
        # Find all CSV files
        csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
        
        if not csv_files:
            print("No CSV files found to upload")
            return False
            
        print(f"\nUploading {len(csv_files)} CSV file(s)...")
        
        for csv_file in csv_files:
            self.upload_file(csv_file)
            
        print(f"\n✅ Successfully uploaded {len(csv_files)} file(s) to Google Drive!")
        return True


if __name__ == '__main__':
    uploader = GoogleDriveUploader()
    uploader.upload_csv_files()
