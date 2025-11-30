# EV Diagnostics MVP

## Overview
A Flask web application that allows mechanics to input vehicle data (VIN, Symptoms) and get an AI-generated diagnostic checklist. Includes a paywall that stops users after 5 free tries.

## Tech Stack
- **Backend**: Python (Flask)
- **Database**: Replit PostgreSQL (using SQLAlchemy + psycopg2)
- **Frontend**: Jinja2 Templates + TailwindCSS (via CDN) + Vanilla JS
- **Images**: Static SVG files for diagnostic diagrams

## Project Structure
```
├── main.py                          # App entry point, routes
├── models.py                        # Database models (User, Session)
├── utils.py                         # Helper functions (mock AI diagnosis)
├── templates/
│   ├── base.html                    # Layout with Navbar and Tailwind CDN
│   ├── index.html                   # Main dashboard
│   └── components/
│       └── paywall_modal.html       # Upgrade popup
├── static/
│   └── images/
│       ├── battery_diagram.svg      # Placeholder diagnostic image
│       └── fuse_diagram.svg         # Placeholder diagnostic image
└── replit.md                        # Project documentation
```

## Database
Uses PostgreSQL with the following tables:

### Users Table
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| email | text | User's email address |
| usage_count | integer | Number of diagnoses used (default 0) |
| is_premium | boolean | Premium subscription status (default false) |

### Sessions Table
| Column | Type | Description |
|--------|------|-------------|
| id | serial | Primary key |
| user_id | UUID | Reference to user |
| vin | text | Vehicle Identification Number |
| symptom | text | Symptom description |
| created_at | timestamp | When the session was created |

## API Endpoints

### POST /api/register
Register or retrieve a user by email.
- **Input**: `{ "email": "user@example.com" }`
- **Output**: `{ "user_id": "uuid", "email": "...", "usage_count": 0, "is_premium": false }`

### POST /api/diagnose
Run a diagnostic check (subject to paywall after 5 uses).
- **Input**: `{ "user_id": "uuid", "vin": "...", "symptom": "..." }`
- **Output (200)**: `{ "diagnosis": {...}, "usage_count": n, "remaining": m }`
- **Output (402)**: `{ "error": "Free usage limit reached..." }` (Paywall triggered)

### POST /api/upgrade-intent
Log that a user wants to upgrade to premium.
- **Input**: `{ "user_id": "uuid" }`
- **Output**: `{ "success": true, "message": "Upgrade intent logged" }`

### GET /images/<filename>
Serve diagnostic images from static folder.

## Paywall Logic
- Users get 5 free diagnostic checks
- After 5 uses, the API returns 402 Payment Required
- Frontend shows a modal prompting upgrade
- Clicking "Upgrade" logs intent and shows "Coming Soon" message

## Running the Application
The Flask server runs on port 5000 and is accessible via the webview.

## Recent Changes
- November 30, 2025: Built EV Diagnostics MVP with paywall functionality
- November 29, 2025: Initial database setup with PostgreSQL
