"""
Simplified Flask application for Job Assignment Tool.

Uses unified job service and Jinja2 templates for clean separation of concerns.
"""

import os
import sys
import traceback
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash
from werkzeug.exceptions import HTTPException

from job_service import process_job_assignment, read_job_records, JobRecord

# Set up module logger
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """Create and configure Flask application."""
    app = Flask(__name__)
    
    # Simple environment-based configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
    app.config['DEBUG'] = os.environ.get('FLASK_ENV', 'development') == 'development'
    
    # Set up logging
    if app.config['DEBUG']:
        logging.basicConfig(level=logging.INFO)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register routes
    register_routes(app)
    
    logger.info("Job Assignment Tool started")
    return app


def register_error_handlers(app: Flask) -> None:
    """
    Register global error handlers for the Flask application.
    
    Args:
        app (Flask): Flask application instance
    """
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 Not Found errors."""
        app.logger.warning(f"404 Error: {request.url}")
        return jsonify({
            'error': 'Page not found',
            'message': 'The requested resource could not be found.',
            'status_code': 404
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server errors."""
        app.logger.error(f"500 Error: {str(error)}")
        app.logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'error': 'Internal server error',
            'message': 'An unexpected error occurred. Please try again later.',
            'status_code': 500
        }), 500
    
    @app.errorhandler(400)
    def bad_request_error(error):
        """Handle 400 Bad Request errors."""
        app.logger.warning(f"400 Error: {str(error)} - URL: {request.url}")
        return jsonify({
            'error': 'Bad request',
            'message': 'The request was malformed or invalid.',
            'status_code': 400
        }), 400
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle all uncaught exceptions."""
        # Pass through HTTP exceptions
        if isinstance(error, HTTPException):
            return error
        
        # Log the exception
        app.logger.error(f"Unhandled Exception: {str(error)}")
        app.logger.error(f"Traceback: {traceback.format_exc()}")
        
        # Return generic error response
        return jsonify({
            'error': 'Application error',
            'message': 'An unexpected error occurred. Please try again later.',
            'status_code': 500
        }), 500


def register_routes(app: Flask) -> None:
    """Register application routes."""
    
    @app.route('/health')
    def health_check():
        """Health check endpoint for monitoring and load balancers."""
        try:
            from job_service import get_csv_path, extract_job_name
            
            # Check CSV file accessibility
            csv_path = get_csv_path()
            csv_accessible = os.path.exists(csv_path) and os.access(csv_path, os.R_OK | os.W_OK)
            
            # Check core module functionality  
            test_url = "https://example.sharepoint.com/documents/Test%20Document.docx"
            job_name = extract_job_name(test_url)
            url_parser_working = len(job_name) > 0
            
            # Get system stats
            job_count = len(read_job_records())
            
            health_status = {
                'status': 'healthy' if csv_accessible and url_parser_working else 'degraded',
                'timestamp': datetime.now().isoformat(),
                'checks': {
                    'csv_accessible': csv_accessible,
                    'url_parser_working': url_parser_working,
                    'job_count': job_count
                }
            }
            
            status_code = 200 if health_status['status'] == 'healthy' else 503
            return jsonify(health_status), status_code
            
        except Exception as e:
            app.logger.error(f"Health check failed: {str(e)}")
            return jsonify({
                'status': 'unhealthy',
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }), 503
    
    @app.route('/')
    def index():
        """Main form page for job submission."""
        error_message = request.args.get('error')
        return render_template('index.html', error_message=error_message)
    
    @app.route('/submit', methods=['POST'])
    def submit_job():
        """Handle job submission using the unified job service."""
        try:
            # Get form data
            job_link = request.form.get('job_link', '').strip()
            assigned_to = request.form.get('assigned_to', '').strip()
            
            # Early return for empty inputs
            if not job_link or not assigned_to:
                return redirect(url_for('index', error='Both fields are required'))
            
            # Process job using unified service
            job_record = process_job_assignment(job_link, assigned_to)
            
            # Log success and redirect
            app.logger.info(f"Job processed: '{job_record.job_name}' -> '{job_record.assigned_to}'")
            flash(f"Job '{job_record.job_name}' assigned to {job_record.assigned_to}")
            return redirect(url_for('dashboard'))
            
        except ValueError as e:
            app.logger.warning(f"Invalid input: {e}")
            return redirect(url_for('index', error='Please check your input'))
        except Exception as e:
            app.logger.error(f"Processing failed: {e}")
            return redirect(url_for('index', error='Processing failed, please try again'))
    
    @app.route('/dashboard')
    def dashboard():
        """Display the job assignment dashboard."""
        try:
            # Read jobs from CSV
            jobs = read_job_records(newest_first=True)
            
            # Add formatted timestamp for display
            for job in jobs:
                job.formatted_timestamp = _format_timestamp(job.timestamp)
            
            # Calculate statistics
            total_jobs = len(jobs)
            recent_jobs = sum(1 for job in jobs if _is_recent(job.timestamp))
            unique_assignees = len(set(job.assigned_to for job in jobs))
            
            return render_template('dashboard.html',
                                 jobs=jobs,
                                 total_jobs=total_jobs,
                                 recent_jobs=recent_jobs,
                                 unique_assignees=unique_assignees,
                                 current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            
        except Exception as e:
            app.logger.error(f"Error loading dashboard: {str(e)}")
            return jsonify({
                'error': 'Dashboard Error',
                'message': 'Unable to load the dashboard. Please try again later.',
                'status_code': 500
            }), 500
    
    @app.route('/api/jobs')
    def api_jobs():
        """API endpoint to get jobs data as JSON."""
        try:
            jobs = read_job_records(newest_first=True)
            jobs_data = [job.to_dict() for job in jobs]
            
            return jsonify({
                'jobs': jobs_data,
                'total_count': len(jobs_data),
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            app.logger.error(f"Error in jobs API: {str(e)}")
            return jsonify({
                'error': 'API Error',
                'message': 'Unable to retrieve jobs data.',
                'status_code': 500
            }), 500

    def _format_timestamp(timestamp_str: str) -> str:
        """Format timestamp for display."""
        try:
            dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return timestamp_str

    def _is_recent(timestamp_str: str) -> bool:
        """Check if timestamp is within the last 7 days."""
        try:
            dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            now = datetime.now()
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=now.tzinfo)
            days_diff = (now - dt).days
            return days_diff <= 7
        except Exception:
            return False


def main():
    """Main entry point for running the application."""
    try:
        # Create Flask app
        app = create_app()
        
        # Get run configuration from environment
        host = os.environ.get('HOST', '127.0.0.1')
        port = int(os.environ.get('PORT', 5000))
        debug = app.config.get('DEBUG', False)
        
        # Log startup information
        app.logger.info(f"Starting Job Assignment Tool on {host}:{port}")
        app.logger.info(f"Debug mode: {debug}")
        
        # Run the application
        app.run(host=host, port=port, debug=debug)
        
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()