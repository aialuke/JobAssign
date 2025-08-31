# Suggested Development Commands

## Project Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements/requirements.txt

# Install development dependencies
pip install -r requirements/dev-requirements.txt
```

## Development Workflow
```bash
# Run the Flask application locally
python src/app.py
# or
flask --app src.app run --debug

# Run with specific configuration
export FLASK_ENV=development
python src/app.py
```

## Testing Commands
```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/unit/
python -m pytest tests/integration/

# Run with coverage
python -m pytest --cov=src tests/

# Test core modules directly
python src/core/url_parser.py
python src/core/csv_handler.py
python src/core/html_generator.py
```

## Code Quality
```bash
# Format code (if Black is installed)
black src/ tests/

# Lint code (if flake8 is installed)
flake8 src/ tests/

# Type checking (if mypy is installed)
mypy src/
```

## Data Management
```bash
# View current jobs data
cat data/jobs.csv

# Backup current data
cp data/jobs.csv data/backup/jobs_backup_$(date +%Y%m%d).csv

# Clear data (development only)
rm data/jobs.csv
```

## System Commands (macOS)
```bash
# File operations
ls -la
find . -name "*.py" -type f
grep -r "pattern" src/

# Process management
ps aux | grep python
lsof -i :5000  # Check port usage

# Git operations
git status
git add .
git commit -m "message"
git push origin main
```

## Cloud Deployment
```bash
# Test production readiness
gunicorn --bind 0.0.0.0:5000 src.app:app

# Environment variables for production
export FLASK_ENV=production
export CSV_FILE_PATH=/app/data/jobs.csv
```