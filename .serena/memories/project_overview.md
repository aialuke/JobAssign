# Job Assignment Tool - Project Overview

## Purpose
The job assignment tool is a lightweight Flask web application for tracking job assignments from SharePoint document URLs. It extracts job names from URLs, stores assignments in CSV format, and displays them in a dashboard.

## Tech Stack
- **Backend**: Python 3 with Flask framework
- **Data Storage**: CSV files for persistence
- **Frontend**: HTML with embedded CSS (no JavaScript frameworks)
- **Deployment**: Designed for cloud hosting (Render.com free tier)
- **Core Libraries**: Standard library modules (urllib.parse, csv, datetime, os, logging)

## Architecture
- **Application Factory Pattern**: Flask app created via create_app() function
- **Core Modules**:
  - `url_parser.py`: SharePoint URL parsing and job name extraction
  - `csv_handler.py`: Data persistence with CSV files and thread safety
  - `html_generator.py`: Dashboard HTML generation with professional styling
- **Structure**:
  - `src/core/`: Business logic modules
  - `src/routes/`: Flask route blueprints (future)
  - `src/templates/`: Jinja2 templates (future)
  - `src/static/`: CSS/JS assets
  - `data/`: CSV storage with backup directory
  - `config/`: Configuration management

## Key Features
1. **URL Parsing**: Extracts job names from SharePoint document URLs without authentication
2. **CSV Storage**: Thread-safe CSV operations with backup functionality
3. **Dashboard**: Professional HTML dashboard with Excel-like styling
4. **Error Handling**: Comprehensive logging and error recovery
5. **Cloud Ready**: Designed for deployment on cloud platforms