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
├── models.py                        # Database models (User, Session, VinCache, Vehicle)
├── utils.py                         # VIN lookup + AI diagnosis functions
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

### VinCache Table
| Column | Type | Description |
|--------|------|-------------|
| vin | varchar(17) | Primary key - the VIN number |
| year | varchar(10) | Model year |
| make | varchar(100) | Vehicle make (e.g., TESLA) |
| model | varchar(100) | Vehicle model (e.g., Model 3) |
| manufacturer | varchar(200) | Manufacturer name |
| vehicle_type | varchar(100) | Vehicle type (e.g., PASSENGER CAR) |
| created_at | timestamp | When the cache entry was created |

### UpgradeIntents Table
| Column | Type | Description |
|--------|------|-------------|
| id | serial | Primary key |
| user_id | UUID | Reference to user |
| created_at | timestamp | When the intent was logged |

### Vehicles Table
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| user_id | UUID | Reference to user (FK) |
| vin | varchar(17) | Optional VIN number |
| year | varchar(10) | Model year |
| make | varchar(100) | Vehicle make (required) |
| model | varchar(100) | Vehicle model (required) |
| nickname | varchar(100) | Optional display name |
| created_at | timestamp | When the vehicle was saved |

## Saved Vehicles Feature
Users can save vehicles for quick access in future diagnostics.

**Three ways to run diagnostics:**
1. **Enter VIN** - Uses NHTSA API to look up vehicle details
2. **Select saved vehicle** - Choose from previously saved vehicles
3. **Enter manually** - Type in year, make, model (with option to save)

**Benefits:**
- No VIN required for quick diagnostics
- Saved vehicles appear in dropdown for fast selection
- Vehicle info reusable across multiple diagnoses

## VIN Lookup Feature
The application integrates with the free NHTSA (National Highway Traffic Safety Administration) API to decode VIN numbers.

**How it works:**
1. When a VIN is submitted, the system first checks the `vin_cache` table
2. If not cached, it calls the NHTSA API to decode the VIN
3. Valid results are cached in the database for future lookups
4. If the API call fails or VIN is invalid, the system falls back to generic "Electric Vehicle" diagnostics

**Benefits:**
- Faster repeated lookups (cache hit)
- Works even when NHTSA API is down (graceful fallback)
- Vehicle-specific diagnostic titles (e.g., "2018 TESLA Model 3")

## API Endpoints

### POST /api/register
Register or retrieve a user by email.
- **Input**: `{ "email": "user@example.com" }`
- **Output**: `{ "user_id": "uuid", "email": "...", "usage_count": 0, "is_premium": false }`

### GET /api/vehicles
Get user's saved vehicles.
- **Input**: Query param `user_id`
- **Output**: `{ "vehicles": [{ "id": "uuid", "display_name": "...", ... }] }`

### POST /api/vehicles
Save a new vehicle.
- **Input**: `{ "user_id": "uuid", "make": "...", "model": "...", "year": "...", "nickname": "..." }`
- **Output**: `{ "success": true, "vehicle": {...} }`

### POST /api/diagnose
Run a diagnostic check (subject to paywall after 5 uses).
- **Input Options**:
  - VIN lookup: `{ "user_id": "uuid", "vin": "...", "symptom": "..." }`
  - Saved vehicle: `{ "user_id": "uuid", "vehicle_id": "uuid", "symptom": "..." }`
  - Manual entry: `{ "user_id": "uuid", "vehicle": { "make": "...", "model": "...", "year": "..." }, "symptom": "..." }`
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
- November 30, 2025: Added "My Vehicles" feature - save and reuse vehicles, manual entry option
- November 30, 2025: Added VIN lookup with NHTSA API integration, caching, and graceful fallback
- November 30, 2025: Built EV Diagnostics MVP with paywall functionality
- November 29, 2025: Initial database setup with PostgreSQL
