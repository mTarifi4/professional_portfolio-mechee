# EV Diagnostics MVP

## Overview
A Flask web application that allows mechanics to input vehicle data (VIN, Symptoms) and get an AI-generated diagnostic checklist. Includes a paywall that stops users after 5 free tries.

## Tech Stack
- **Backend**: Python (Flask)
- **Database**: Replit PostgreSQL (using SQLAlchemy + psycopg2)
- **AI**: LangChain + OpenAI GPT-4o-mini
- **Frontend**: Jinja2 Templates + TailwindCSS (via CDN) + Vanilla JS
- **Images**: Static SVG files for diagnostic diagrams

## Project Structure
```
├── main.py                          # App entry point, routes, orchestrator factory
├── models.py                        # Database models (User, Session, VinCache, Vehicle, ChatHistory)
├── schemas.py                       # Pydantic models for structured AI output
├── services/
│   ├── ai_service.py                # Pure AI logic - LLM initialization, diagnosis generation, router
│   ├── vehicle_service.py           # VIN lookup (NHTSA API + caching), saved vehicle retrieval
│   ├── chat_service.py              # Conversation history management
│   ├── youtube_service.py           # YouTube Data API v3 - searches related repair videos
│   ├── language_service.py          # Language detection (Arabic) and translation via OpenAI GPT
│   ├── orchestrator.py              # DiagnosisOrchestrator - coordinates all services
│   └── cases/
│       └── tesla_y_cases.py         # Static Tesla Model Y service procedures
├── utils.py                         # Placeholder for future utility functions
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

## Architecture

### Service Layer Pattern
The application uses a service-oriented architecture with dependency injection:

```
main.py (Routes)
    │
    ▼
DiagnosisOrchestrator (Coordinates workflow)
    │
    ├── VehicleService (VIN lookup, saved vehicles)
    ├── ChatService (Conversation history)
    ├── AIService (LLM diagnosis generation)
    ├── YouTubeService (Related video search)
    └── LanguageService (Arabic detection & translation)
```

**Key Design Decisions:**
- **AIService**: Singleton-like (created once at module level), pure AI logic with no database calls
- **VehicleService/ChatService**: Created per-request with request-scoped database context
- **DiagnosisOrchestrator**: Coordinates services, handles 3 workflow types (VIN, saved vehicle, manual entry)
- **Authorization**: Checked before any state changes to prevent quota/session pollution

### DiagnosisOrchestrator Methods
| Method | Input | Description |
|--------|-------|-------------|
| `run_with_vin()` | VIN string | Decodes VIN via NHTSA API |
| `run_with_saved_vehicle()` | vehicle_id + user_id | Retrieves user's saved vehicle (with ownership check) |
| `run_with_manual_entry()` | vehicle dict | Uses manually entered make/model/year |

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

### ChatHistory Table
| Column | Type | Description |
|--------|------|-------------|
| id | serial | Primary key |
| session_id | varchar(100) | Browser session identifier (indexed) |
| role | varchar(20) | Message role ('user' or 'assistant') |
| message | text | The message content |
| created_at | timestamp | When the message was created |

## AI-Powered Diagnostics

The application uses LangChain with OpenAI GPT-4o-mini to generate intelligent, context-aware diagnostic checklists.

### How It Works
1. User submits vehicle info + symptom
2. DiagnosisOrchestrator coordinates the workflow:
   - VehicleService retrieves vehicle data (VIN lookup, saved vehicle, or manual entry)
   - ChatService retrieves conversation history (up to 4 messages)
   - AIService generates structured diagnostic steps
   - YouTubeService searches for 2 related repair tutorial videos
   - ChatService saves the interaction for future context
3. Response returned with vehicle_info, title, steps, and youtube_videos

### Configuration
Set this environment variable to enable AI features:

| Variable | Required | Description |
|----------|----------|-------------|
| OPENAI_API_KEY | Yes | OpenAI API key for GPT-4o-mini |
| YOUTUBE_API_KEY | Yes | YouTube Data API v3 key for related video search |

### Fallback Behavior
If OPENAI_API_KEY is not configured or the API fails, AIService falls back to a 3-step generic diagnostic procedure:
1. Safety Isolation
2. Scan DTCs
3. Visual Inspection (includes symptom context)

### Session History
- Chat history resets each browser session (uses sessionStorage)
- History is stored in PostgreSQL for AI context
- Only the last 4 messages are used to keep token usage low

## Saved Vehicles Feature
Users can save vehicles for quick access in future diagnostics.

**Three ways to run diagnostics:**
1. **Enter VIN** - Uses NHTSA API to look up vehicle details
2. **Select saved vehicle** - Choose from previously saved vehicles (with ownership verification)
3. **Enter manually** - Type in year, make, model (with option to save)

**Security:**
- Saved vehicle access is scoped by user_id
- Authorization check happens before any state changes (quota, sessions)
- Unauthorized requests return 404 without consuming quota

## VIN Lookup Feature
The application integrates with the free NHTSA (National Highway Traffic Safety Administration) API to decode VIN numbers.

**How it works:**
1. When a VIN is submitted, VehicleService first checks the `vin_cache` table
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
  - Manual entry: `{ "user_id": "uuid", "vehicle": { "make": "...", "model": "...", "year": "...", "vin": "..." }, "symptom": "..." }`
- **Output (200)**: `{ "diagnosis": {...}, "usage_count": n, "remaining": m }`
- **Output (402)**: `{ "error": "Free usage limit reached..." }` (Paywall triggered)
- **Output (404)**: `{ "error": "Vehicle not found or unauthorized" }` (Invalid vehicle_id)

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

## Expandable Section UI
Diagnostic results are now displayed in card-based expandable sections:
- **Section Cards**: Each section (e.g., "Drain", "Refill") is displayed as a separate card
- **Expand/Collapse**: Click section headers to expand or collapse individual sections
- **Step Count**: Section headers show step count (e.g., "Drain (11 steps)")
- **Expand All/Collapse All**: Button at the top to toggle all sections at once
- **Smooth Animations**: CSS transitions for expand/collapse actions
- **Sections Start Expanded**: All sections are expanded by default

## Arabic Language Support
The system supports Arabic language input. When a user types a symptom in Arabic (or mixed Arabic/English):

1. **Detection**: LanguageService detects Arabic characters using regex pattern matching
2. **Translation to English**: The symptom is translated to English via OpenAI GPT before entering the diagnosis pipeline
3. **Diagnosis**: The standard diagnosis flow runs with the English-translated symptom
4. **Translation to Arabic**: The full diagnosis result (title, section titles, step actions, step details) is translated back to Arabic
5. **Chat History**: Only the English translation is stored in chat history for better AI context in follow-ups
6. **Frontend RTL**: The diagnostic result text is displayed right-to-left (RTL) when Arabic is detected
7. **YouTube/Errors**: YouTube video results stay in English; error messages stay in English

## User Preferences
- **Response Format**: Supplement every answer with 2 related YouTube videos

## Recent Changes
- February 7, 2026: Added Arabic language support - auto-detect Arabic input, translate symptom to English, translate diagnosis back to Arabic, RTL display
- February 7, 2026: Added LanguageService (services/language_service.py) using OpenAI GPT for language detection and translation
- February 7, 2026: Added YouTubeService - searches YouTube Data API v3 for 2 related repair videos per diagnosis
- February 7, 2026: Integrated YouTube videos into orchestrator and frontend (displayed at bottom of results)
- January 16, 2026: Added expandable card-based sections UI for diagnostic results
- January 16, 2026: Modified get_static_case to preserve section structure (instead of flattening)
- January 16, 2026: Updated orchestrator to wrap AI-generated flat steps in a single section
- December 13, 2025: Added Case Router pattern - Tesla Model Y static procedures now matched by AI router
- December 13, 2025: Added tesla_y_cases.py with gearbox fluid drain/refill and 12V power disconnect procedures
- December 13, 2025: Fixed RouterDecision schema to use correct case IDs for static case matching
- December 1, 2025: Refactored to service-based architecture with DiagnosisOrchestrator
- December 1, 2025: Added AIService (pure AI logic), updated VehicleService (user-scoped saved vehicles)
- December 1, 2025: Fixed authorization bypass - state changes only after successful auth
- November 30, 2025: Integrated AI-powered diagnostics with LangChain + OpenAI GPT-4o-mini
- November 30, 2025: Added chat history to PostgreSQL for conversation context
- November 30, 2025: Added "My Vehicles" feature - save and reuse vehicles, manual entry option
- November 30, 2025: Added VIN lookup with NHTSA API integration, caching, and graceful fallback
- November 30, 2025: Built EV Diagnostics MVP with paywall functionality
- November 29, 2025: Initial database setup with PostgreSQL
