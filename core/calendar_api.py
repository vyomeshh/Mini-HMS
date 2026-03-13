import os
import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/calendar.events']

def create_google_calendar_event(patient_user, doctor_user, slot):
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    try:
        service = build('calendar', 'v3', credentials=creds)

        event = {
            'summary': f'HMS Appt: Dr. {doctor_user.username} & {patient_user.username}',
            'description': 'Automated booking from Mini HMS.',
            'start': {
                'dateTime': slot.start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': slot.end_time.isoformat(),
                'timeZone': 'UTC',
            },
            'attendees': [
                {'email': doctor_user.email},
                {'email': patient_user.email},
            ],
            'reminders': {'useDefault': True},
        }

        event_result = service.events().insert(calendarId='primary', body=event).execute()
        print(f"Event created: {event_result.get('htmlLink')}")

    except Exception as error:
        print(f"An error occurred with Google Calendar API: {error}")