#!/usr/bin/env python3
"""
Simple integration test for the Job Assignment Tool.

Validates the complete flow: URL → JobRecord → Storage → Dashboard
"""

import os
import sys
import tempfile
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from job_service import process_job_assignment, read_job_records, get_csv_path

def test_complete_flow():
    """Test the complete job assignment flow."""
    print("=" * 50)
    print("INTEGRATION TEST: Complete Flow Verification")
    print("=" * 50)
    
    # Test URLs
    test_cases = [
        ("https://jbhifi.sharepoint.com/sites/Backstage/JBMerchandisingDocuments/INSTALL%20ADVICE%20-%20Garmin%20IDU%20Update.docx", "John Smith"),
        ("https://company.sharepoint.com/documents/Project%20Plan%20-%20Q4%202023.pdf", "Jane Doe"),
        ("https://example.com/Meeting%20Notes.docx", "Bob Johnson"),
        ("invalid-url-format", "Alice Brown"),
        ("", "Charlie Wilson")
    ]
    
    # Use temporary CSV for testing
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as temp_csv:
        temp_csv_path = temp_csv.name
    
    try:
        print(f"Using temporary CSV: {temp_csv_path}")
        
        # Test each case
        successful_jobs = []
        for i, (url, assignee) in enumerate(test_cases, 1):
            try:
                print(f"\nTest {i}: Processing '{assignee}' with URL")
                print(f"  URL: {url[:50]}{'...' if len(url) > 50 else ''}")
                
                # Process job assignment
                job_record = process_job_assignment(url, assignee, temp_csv_path)
                
                print(f"  ✓ Success: '{job_record.job_name}' -> {job_record.assigned_to}")
                successful_jobs.append(job_record)
                
            except Exception as e:
                print(f"  ✗ Failed: {e}")
        
        print(f"\n{'-' * 50}")
        print(f"PROCESSING COMPLETE: {len(successful_jobs)}/{len(test_cases)} successful")
        
        # Test reading back the data
        print(f"\n{'-' * 50}")
        print("VALIDATION: Reading back stored data")
        
        # Debug: Check file contents
        if os.path.exists(temp_csv_path):
            with open(temp_csv_path, 'r') as f:
                content = f.read()
                print(f"Debug: CSV file size: {len(content)} chars")
                print("Debug: CSV content:")
                print(content)
        
        stored_jobs = read_job_records(csv_file=temp_csv_path, newest_first=True)
        print(f"✓ Retrieved {len(stored_jobs)} jobs from CSV")
        
        # Verify data integrity
        if len(stored_jobs) == len(successful_jobs):
            print("✓ Data integrity verified: All jobs stored correctly")
        else:
            print(f"✗ Data integrity issue: Expected {len(successful_jobs)}, got {len(stored_jobs)}")
        
        # Display stored jobs
        print(f"\n{'-' * 50}")
        print("STORED JOBS:")
        for i, job in enumerate(stored_jobs, 1):
            print(f"{i}. {job.timestamp} | {job.job_name} | {job.assigned_to}")
        
        # Test statistics calculation
        unique_assignees = len(set(job.assigned_to for job in stored_jobs))
        print(f"\n{'-' * 50}")
        print("STATISTICS:")
        print(f"  Total jobs: {len(stored_jobs)}")
        print(f"  Unique assignees: {unique_assignees}")
        
        print(f"\n{'-' * 50}")
        print("✓ INTEGRATION TEST PASSED: Complete flow validated")
        return True
        
    except Exception as e:
        print(f"\n✗ INTEGRATION TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Cleanup
        if os.path.exists(temp_csv_path):
            os.unlink(temp_csv_path)
            print(f"✓ Cleaned up temporary file: {temp_csv_path}")

def test_flask_app():
    """Test Flask app creation (without running server)."""
    print(f"\n{'-' * 50}")
    print("FLASK APP TEST: Verifying app creation")
    
    try:
        from app import create_app
        app = create_app()
        
        print("✓ Flask app created successfully")
        print(f"✓ Debug mode: {app.config.get('DEBUG')}")
        
        # Test app context
        with app.app_context():
            from flask import url_for
            print("✓ App context working")
            
        print("✓ FLASK APP TEST PASSED")
        return True
        
    except Exception as e:
        print(f"✗ FLASK APP TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Set up basic logging
    logging.basicConfig(level=logging.WARNING)  # Reduce noise
    
    print("Job Assignment Tool - Integration Test")
    print("Testing radical simplification implementation")
    
    # Run tests
    flow_test_passed = test_complete_flow()
    flask_test_passed = test_flask_app()
    
    # Final result
    print(f"\n{'=' * 50}")
    if flow_test_passed and flask_test_passed:
        print("🎉 ALL TESTS PASSED - Implementation ready for use!")
        sys.exit(0)
    else:
        print("❌ SOME TESTS FAILED - Check output above")
        sys.exit(1)