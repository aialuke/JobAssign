# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Flask-based job assignment tool that extracts job names from SharePoint URLs and tracks job assignments in a CSV dashboard. The application follows a simple client-server model with no authentication required.

**Core functionality:**
- Extract job names from SharePoint document URLs using filename parsing
- Store job assignments (timestamp, job name, assignee) in CSV format
- Generate HTML dashboard displaying assignments chronologically
- Simple form-based submission with real-time dashboard updates

## Development Commands

### Environment Setup
```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux

# Install dependencies (production only)
pip install -r requirements.txt
```

### Running the Application
```bash
# Development mode
python src/app.py
# or with Flask CLI
flask --app src.app run --debug

# Production mode
export FLASK_ENV=production
gunicorn --bind 0.0.0.0:5000 src.app:app
```

### Testing
```bash
# Run integration test (tests complete workflow)
python test_integration.py

# Test individual components (if needed)
python -c "from src.job_service import extract_job_name; print(extract_job_name('https://example.sharepoint.com/docs/Test%20File.docx'))"
```

### Development
```bash
# Run with auto-reload and debugging
flask --app src.app run --debug
```

### Code Quality
- Use VS Code built-in Python linting and formatting
- Manual code review for consistency  
- Integration test ensures end-to-end functionality
- No external tooling required

## Architecture

### Directory Structure
```
src/
├── app.py                 # Flask application factory with routes
├── job_service.py         # Unified business logic (URL parsing, CSV operations, JobRecord)
└── templates/             # Jinja2 HTML templates
    ├── base.html          # Common layout and styling
    ├── index.html         # Job submission form
    └── dashboard.html     # Job dashboard display

data/
└── jobs.csv              # CSV data file (auto-created)

test_integration.py        # Complete flow validation
requirements.txt           # Python dependencies
```

### Core Components

**Job Service (`src/job_service.py`)**
- Unified business logic module containing all core functionality
- `JobRecord` dataclass: Single data structure for job assignments
- `extract_job_name()`: SharePoint URL parsing with intelligent fallbacks
- `process_job_assignment()`: Complete job processing pipeline
- `read_job_records()`: CSV reading with sorting options
- Thread-safe CSV operations with file locking

**Application Factory (`src/app.py`)**
- Flask application factory pattern with route registration
- Environment-based configuration (no complex config system)
- Comprehensive error handling with user-friendly messages
- Health check endpoint (`/health`) for monitoring
- API endpoint (`/api/jobs`) for programmatic access

**Templates (`src/templates/`)**
- Jinja2 templates replacing embedded HTML generation
- Responsive design with modern CSS styling
- Form validation and error display
- Real-time dashboard updates

### Configuration System

The application uses simple environment-based configuration:

- **Development**: Debug mode enabled, local CSV file in `data/jobs.csv`
- **Production**: Optimized for deployment with environment variables
- **Testing**: Temporary CSV files for isolated testing

Key environment variables:
- `FLASK_ENV`: development/production (defaults to development)
- `CSV_FILE_PATH`: Custom CSV file location (optional)
- `SECRET_KEY`: Flask security key (defaults to dev key)
- `HOST`: Server host (defaults to 127.0.0.1)
- `PORT`: Server port (defaults to 5000)

## Data Flow

1. **Submission**: User submits SharePoint URL + assignee name via web form
2. **Processing**: `process_job_assignment()` orchestrates the complete pipeline
3. **Parsing**: `extract_job_name()` extracts job name with intelligent fallbacks
4. **Storage**: `JobRecord` created and stored in CSV with timestamp
5. **Display**: Dashboard template renders sorted job assignments

## Key Integration Points

- **Unified Service**: All business logic centralized in `job_service.py`
- **JobRecord Dataclass**: Single core data structure for all job operations
- **Template System**: Jinja2 templates for all HTML generation
- **Environment Config**: Simple environment variables replace complex configuration
- **Exception Handling**: All functions use exception-based error handling (no boolean returns)

## Development Notes

- **Simplified Architecture**: Single unified service eliminates complex module interactions
- **Zero Dependencies**: Core functionality uses only Python standard library
- **Virtual Environment**: Use `venv` for isolated dependencies and VS Code integration
- **File Locking**: Thread-safe CSV operations prevent data corruption
- **Intelligent Fallbacks**: URL parsing always returns meaningful job names
- **Exception-Based Design**: Clean error handling without boolean return patterns
- **Data-Centric Design**: Everything flows through the JobRecord dataclass
- **Tool-Free Development**: No pytest, black, flake8, or mypy - simplicity over tooling

## Testing Strategy

- **Integration Testing**: `test_integration.py` validates complete flow end-to-end
- **Component Testing**: Test individual functions from `job_service.py` interactively
- **Manual Testing**: Use sample SharePoint URLs for validation
- **Health Checks**: `/health` endpoint for monitoring and deployment verification

Example test URLs for manual validation:
```bash
# Valid SharePoint URLs
https://company.sharepoint.com/sites/docs/Project%20Plan.docx
https://example.sharepoint.com/documents/Meeting%20Notes%202023.pdf

# Edge cases
invalid-url-format
https://example.com/file-without-extension
```