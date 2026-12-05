# EV Diagnostics MVP

## Overview
The EV Diagnostics MVP is a Flask web application designed to assist mechanics by providing AI-generated diagnostic checklists for electric vehicles. Users input vehicle data (VIN, Symptoms) and receive detailed diagnostic steps. The application aims to streamline the diagnostic process, reduce troubleshooting time, and enhance efficiency in EV maintenance. Key capabilities include VIN decoding, AI-powered symptom analysis, and access to related repair videos. The business vision is to become a leading diagnostic tool for EV repair shops, offering a cost-effective and intelligent solution for complex EV issues.

## User Preferences
- Supplement every answer with 2 related YouTube videos

## System Architecture

### Core Design
The application employs a service-oriented architecture using Python Flask, Jinja2 for templating, and TailwindCSS for styling. A `DiagnosisOrchestrator` coordinates interactions between various services, each responsible for specific functionalities. This modular approach ensures maintainability and scalability.

### UI/UX
The frontend utilizes Jinja2 templates with TailwindCSS for a modern and responsive design. Diagnostic results are presented in card-based, expandable sections with smooth animations, allowing users to focus on relevant information. A UI language toggle (EN/AR) in the navbar switches static labels and page direction (RTL for Arabic) client-side.

### Technical Implementations
- **Backend**: Flask handles routing, request processing, and orchestrates services.
- **Database**: PostgreSQL manages persistent data using SQLAlchemy, including user information, diagnostic sessions, VIN cache, saved vehicles, and chat history.
- **AI Integration**: LangChain orchestrates OpenAI models: GPT-6.2 Astra generates diagnostic checklists, GPT-6.2 Sol handles symptom routing and research queries, and GPT-4.1 translates. Model choices live in `services/llm_config.py`.
- **VIN Decoding**: Integration with the NHTSA API decodes VINs, with results cached for performance.
- **Language Support**: Automatic detection of Arabic input, translation to English for AI processing, and translation of diagnostic results back to Arabic, along with RTL display.
- **Paywall**: A usage-based paywall limits free diagnostic checks to 5, prompting users to upgrade.
- **Authorization**: Robust checks are in place to prevent unauthorized access and quota misuse.
- **Kill Switch**: A daily API call limit (500 calls/day) on `/api/diagnose` and `/api/transcribe` endpoints. Uses a `DailyUsage` table with atomic SQL increment. Located in `main.py` between `# KILL SWITCH` comments — delete that block and remove `DailyUsage` from `models.py` to disable.

### Feature Specifications
- **AI-Powered Diagnostics**: Generates intelligent, context-aware diagnostic checklists based on vehicle info and symptoms. Includes fallback to generic steps if AI is unavailable.
- **Saved Vehicles**: Users can save vehicle profiles for quick access and reuse.
- **VIN Lookup**: Decodes VINs using the NHTSA API, caching results for efficiency.
- **Session History**: Stores up to the last 4 messages in PostgreSQL for AI conversational context.
- **Expandable Sections UI**: Presents diagnostic steps in an organized, interactive format.
- **Arabic Language Support**: Auto-detects and translates Arabic input and output, supporting RTL display for diagnostic results.
- **Voice-to-Text Input**: Microphone button next to the symptom description field allows hands-free voice input. Uses OpenAI GPT-Transcribe for accurate transcription. Supports both English and Arabic. Audio is recorded via browser MediaRecorder API, converted from WebM to WAV via ffmpeg on the backend, then transcribed. Visual states: idle (gray mic), recording (red pulsing stop button), processing (blue spinner). Transcribed text is appended to existing text in the symptom field.

## External Dependencies
- **PostgreSQL**: Primary database for storing application data.
- **OpenAI GPT-6.2 Astra / Sol, GPT-4.1**: Used via LangChain for AI diagnostics, structured output generation, routing and language translation.
- **NHTSA API**: Decodes Vehicle Identification Numbers (VINs).
- **YouTube Data API v3**: Searches and provides links to related repair tutorial videos.
- **OpenAI GPT-Transcribe**: Used for voice-to-text transcription of symptom descriptions (via `services/transcription_service.py`).