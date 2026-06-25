"""Google Sheets helpers for writing job tracker results."""

import json
import os
from datetime import date
from pathlib import Path

SHEET_HEADERS = [
    'Job ID',
    'Company',
    'Title',
    'Category',
    'Location',
    'Remote?',
    'Posted Date',
    'Last Updated',
    'ATS Platform',
    'Apply URL',
    'Status',
]

GOOGLE_SCOPES = ['https://www.googleapis.com/auth/spreadsheets']


def should_use_google_sheets() -> bool:
    return bool(os.getenv('GOOGLE_SHEET_ID', '').strip() and os.getenv('GOOGLE_SERVICE_ACCOUNT_JSON', '').strip())


def _load_service_account_info(raw_value: str) -> dict:
    try:
        return json.loads(raw_value)
    except json.JSONDecodeError:
        candidate = Path(raw_value)
        if candidate.exists() and candidate.is_file():
            return json.loads(candidate.read_text(encoding='utf-8'))
        raise


def _build_service():
    from google.oauth2.service_account import Credentials
    from googleapiclient.discovery import build

    raw_value = os.getenv('GOOGLE_SERVICE_ACCOUNT_JSON', '').strip()
    if not raw_value:
        raise ValueError('GOOGLE_SERVICE_ACCOUNT_JSON is not set')

    credentials = Credentials.from_service_account_info(
        _load_service_account_info(raw_value),
        scopes=GOOGLE_SCOPES,
    )
    return build('sheets', 'v4', credentials=credentials, cache_discovery=False)


def _get_sheet_name(service, spreadsheet_id: str) -> str:
    response = service.spreadsheets().get(
        spreadsheetId=spreadsheet_id,
        fields='sheets(properties(title))',
    ).execute()
    sheets = response.get('sheets', [])
    if not sheets:
        return 'Sheet1'
    return sheets[0]['properties']['title']


def _quote_sheet_name(sheet_name: str) -> str:
    return "'" + sheet_name.replace("'", "''") + "'"


def build_sheet_row(job: dict) -> dict:
    location = job.get('location', '')
    location_lower = location.lower()

    if 'remote' in location_lower:
        remote_flag = 'Yes'
    elif 'hybrid' in location_lower:
        remote_flag = 'Hybrid'
    elif location:
        remote_flag = 'No'
    else:
        remote_flag = ''

    return {
        'Job ID': job.get('job_id', ''),
        'Company': job.get('company', ''),
        'Title': job.get('title', ''),
        'Category': '',
        'Location': location,
        'Remote?': remote_flag,
        'Posted Date': job.get('posted_date', ''),
        'Last Updated': date.today().isoformat(),
        'ATS Platform': 'Greenhouse',
        'Apply URL': job.get('apply_url', ''),
        'Status': 'Active',
    }


def write_jobs_to_google_sheet(rows):
    if not rows:
        return

    spreadsheet_id = os.getenv('GOOGLE_SHEET_ID', '').strip()
    if not spreadsheet_id:
        raise ValueError('GOOGLE_SHEET_ID is not set')

    service = _build_service()
    sheet_name = os.getenv('GOOGLE_SHEET_NAME', '').strip() or _get_sheet_name(service, spreadsheet_id)
    quoted_sheet_name = _quote_sheet_name(sheet_name)

    values = [SHEET_HEADERS]
    for row in rows:
        values.append([row.get(header, '') for header in SHEET_HEADERS])

    service.spreadsheets().values().clear(
        spreadsheetId=spreadsheet_id,
        range=quoted_sheet_name,
    ).execute()

    service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=f'{quoted_sheet_name}!A1',
        valueInputOption='USER_ENTERED',
        body={'values': values},
    ).execute()