"""
Unified job service handling all SharePoint URL processing and CSV operations.

Single responsibility: URL → JobRecord → Storage → Return Record
Zero special cases, clear error propagation, data-centric design.
"""

import csv
import os
import logging
import threading
from datetime import datetime
from urllib.parse import urlparse, unquote
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)
file_lock = threading.Lock()


@dataclass
class JobRecord:
    """Single core data structure for job assignments."""
    timestamp: str
    job_name: str
    assigned_to: str
    
    def to_dict(self) -> Dict[str, str]:
        return {
            'Timestamp': self.timestamp,
            'Job Name': self.job_name, 
            'Assigned To': self.assigned_to
        }
    
    def to_list(self) -> List[str]:
        return [self.timestamp, self.job_name, self.assigned_to]


def extract_job_name(url: str) -> str:
    """
    Extract job name from URL. Always returns something meaningful.
    
    Uses intelligent fallback strategy:
    1. Try to extract filename from URL path
    2. Fall back to domain name if no filename
    3. Fall back to URL prefix if all else fails
    """
    try:
        url_str = str(url).strip() if url else "untitled-job"
        
        parsed_url = urlparse(url_str)
        filename = os.path.basename(parsed_url.path)
        
        if filename:
            decoded_filename = unquote(filename)
            name_without_ext = os.path.splitext(decoded_filename)[0]
            cleaned_name = ' '.join(name_without_ext.split())
            
            if cleaned_name:
                logger.info(f"Extracted job name: '{cleaned_name}' from filename")
                return cleaned_name
        
        # Fallback 1: Use domain name  
        if parsed_url.netloc:
            domain_name = parsed_url.netloc.replace('www.', '')
            logger.info(f"Using domain as job name: '{domain_name}'")
            return domain_name
        
        # Fallback 2: Use URL prefix (first 50 chars)
        url_prefix = url_str[:50].strip()
        if url_prefix:
            logger.info(f"Using URL prefix as job name: '{url_prefix}'")
            return url_prefix
            
        return "job-entry"
        
    except Exception:
        return str(url)[:50] if url else "job-entry"


def get_csv_path(filename: str = 'jobs.csv') -> str:
    """Get full path to CSV file in data directory."""
    project_root = Path(__file__).parent.parent
    data_dir = project_root / 'data'
    data_dir.mkdir(exist_ok=True)
    return str(data_dir / filename)


def ensure_csv_exists(csv_file: str) -> None:
    """Ensure CSV file exists with proper headers."""
    headers = ['Timestamp', 'Job Name', 'Assigned To']
    
    with file_lock:
        if not os.path.exists(csv_file):
            # File doesn't exist, create with headers
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                csv.writer(f).writerow(headers)
            logger.info(f"Created CSV file: {csv_file}")
        else:
            # File exists, check if it has headers
            with open(csv_file, 'r', newline='', encoding='utf-8') as f:
                first_line = f.readline().strip()
                if first_line != ','.join(headers):
                    # No headers, add them at the beginning
                    content = f.read()
                    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                        csv.writer(f).writerow(headers)
                        if content.strip():
                            f.write(content)


def store_job_record(job_record: JobRecord, csv_file: Optional[str] = None) -> None:
    """Store job record in CSV file. Raises exception on failure."""
    csv_path = csv_file or get_csv_path()
    ensure_csv_exists(csv_path)
    
    with file_lock:
        with open(csv_path, 'a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(job_record.to_list())
    
    logger.info(f"Stored job: '{job_record.job_name}' -> '{job_record.assigned_to}'")


def read_job_records(csv_file: Optional[str] = None, newest_first: bool = True) -> List[JobRecord]:
    """Read all job records from CSV file."""
    csv_path = csv_file or get_csv_path()
    jobs = []
    
    try:
        with file_lock:
            if not os.path.exists(csv_path):
                return jobs
            
            with open(csv_path, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    if all(field in row for field in ['Timestamp', 'Job Name', 'Assigned To']):
                        job_record = JobRecord(
                            timestamp=row['Timestamp'],
                            job_name=row['Job Name'], 
                            assigned_to=row['Assigned To']
                        )
                        jobs.append(job_record)
        
        # Sort by timestamp if requested
        if newest_first and jobs:
            jobs.sort(key=lambda x: x.timestamp, reverse=True)
        
        logger.info(f"Read {len(jobs)} jobs from CSV")
        return jobs
        
    except Exception as e:
        logger.error(f"Error reading jobs from CSV {csv_path}: {str(e)}")
        return []


def process_job_assignment(url: str, assignee: str, csv_file: Optional[str] = None) -> JobRecord:
    """
    Complete job processing pipeline: URL → Job Name → JobRecord → Storage → Return Record
    
    Args:
        url: Document URL (any format)
        assignee: Person assigned to the job
        csv_file: Optional CSV file path
        
    Returns:
        JobRecord: The created and stored job record
        
    Raises:
        ValueError: If assignee is empty after cleaning
        IOError: If storage fails
    """
    # Clean assignee input
    clean_assignee = str(assignee).strip()
    if not clean_assignee:
        raise ValueError("Assignee name cannot be empty")
    
    # Extract job name (never fails, always returns something meaningful)
    job_name = extract_job_name(url)
    
    # Create job record with current timestamp
    timestamp = datetime.now().isoformat()
    job_record = JobRecord(timestamp, job_name, clean_assignee)
    
    # Store the record (raises exception on failure)
    store_job_record(job_record, csv_file)
    
    logger.info(f"Processed job: '{job_name}' assigned to '{clean_assignee}'")
    return job_record