# Flask Application with PostgreSQL

## Overview
A Flask web application with PostgreSQL database support.

## Project Structure
- `main.py` - Main Flask application with database configuration
- `models.py` - Database models (SQLAlchemy)

## Database
This project uses PostgreSQL (Neon-backed) with the following configuration:
- Connection via `DATABASE_URL` environment variable
- SQLAlchemy ORM for database operations
- Connection pooling enabled with pool recycling

### Models
- **User**: Basic user model with id, username, and email fields

## Running the Application
The Flask server runs on port 5000 and is accessible via the webview.

## Recent Changes
- November 29, 2025: Initial database setup with PostgreSQL and User model
