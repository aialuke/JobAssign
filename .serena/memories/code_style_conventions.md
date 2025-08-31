# Code Style and Conventions

## Python Code Style
- **PEP 8 Compliance**: Follow Python's official style guide
- **Type Hints**: Use typing module for function parameters and return types
- **Docstrings**: Google-style docstrings for all public functions and classes
- **Imports**: Standard library first, third-party second, local modules last
- **Line Length**: 88-100 characters (compatible with Black formatter)

## Naming Conventions
- **Functions/Variables**: snake_case (e.g., `extract_job_name`, `csv_file`)
- **Classes**: PascalCase (e.g., `JobRecord`, `DashboardGenerator`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `CSV_HEADERS`, `SAMPLE_SHAREPOINT_URLS`)
- **Files/Modules**: snake_case (e.g., `url_parser.py`, `csv_handler.py`)

## Error Handling
- **Logging**: Use Python's logging module with appropriate levels
- **Exceptions**: Catch specific exceptions, avoid bare except clauses
- **Graceful Degradation**: Return safe defaults when operations fail
- **User-Friendly Messages**: Log technical details, show simple messages to users

## Documentation Standards
- **Module Docstrings**: Purpose and usage at top of each file
- **Function Docstrings**: Args, Returns, Examples for public functions
- **Inline Comments**: Explain complex logic, not obvious code
- **README**: Clear setup and usage instructions

## Flask Conventions
- **Application Factory**: Use create_app() pattern for scalability
- **Blueprints**: Organize routes into logical blueprints
- **Configuration**: Environment-based config with sensible defaults
- **Templates**: Use Jinja2 templates in src/templates/
- **Static Files**: CSS/JS in src/static/ with appropriate subdirectories