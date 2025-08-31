Project Overview
Purpose
The project aims to create a lightweight tool for assigning jobs to team members in a work environment. Jobs originate from an internal intranet (SharePoint) and are associated with links to documents (e.g., DOCX or PDF files). The tool simplifies the process by allowing users to paste a job link, automatically extract the job name from the URL's filename, input the assignee's name, and submit the entry. Submitted jobs are stored and displayed in a chronological dashboard resembling a simplified Excel sheet. The tool emphasizes extreme simplicity, accessibility without technical knowledge, and no authentication or logins.
Core Functionality

Submission Form: A web-based form where users input a job link and assignee name. The job name is extracted by parsing and decoding the URL's filename (e.g., stripping extension and replacing URL-encoded spaces).
Data Extraction: Automatically derive the job name from the link without downloading or accessing the document, avoiding authentication issues with SharePoint.
Storage: Append entries to a CSV file with columns for Timestamp, Job Name, and Assigned To.
Dashboard: A static HTML page displaying the CSV data in a table, sorted chronologically (newest first).
Access: Users access the form and dashboard via a shared link (cloud-hosted). Submissions occur on one device at a time to avoid concurrency issues; viewing is possible on multiple devices.
Constraints: No editing, deleting, or additional fields; no third-party dependencies beyond minimal pip-installable libraries; cloud hosting is acceptable for network accessibility.

Key Technologies, Frameworks, and Libraries

Programming Language: Python 3.
Web Framework: Flask (lightweight; installed via pip install flask).
Standard Libraries:

urllib.parse for URL parsing and decoding (e.g., unquote for handling %20 as spaces).
csv for reading/writing CSV files.
datetime for generating timestamps.
os for file existence checks.


No Additional Dependencies: Avoid heavy libraries; no need for PDF/DOCX parsers since extraction uses URL parsing only.
Development Tools: Claude Code CLI in VS Code for code generation and assistance.
Hosting: Cloud platform (e.g., Render.com free tier) for public link access. Use Gunicorn for production deployment if needed (pip install gunicorn).
Storage: CSV file (e.g., jobs.csv) and static HTML (dashboard.html), ideally on cloud-integrated storage for persistence.

Architecture and Component Structure
The application follows a simple client-server model using Flask for handling requests. It runs as a single Python script (app.py) with embedded HTML templates for simplicity.
Components

Form Endpoint (/): Serves a basic HTML form with inputs for "Link" and "Assigned To". Submits via POST to /submit.
Submission Handler (/submit):

Parses the link using urlparse and unquote to extract and clean the filename as the job name (strip file extension).
Generates a timestamp.
Appends the row [Timestamp, Job Name, Assigned To] to jobs.csv.
Regenerates dashboard.html by reading the CSV, sorting rows by timestamp (descending), and building an HTML table.
Redirects to /dashboard.

Dashboard Endpoint (/dashboard): Serves the static dashboard.html file.
Initialization: On startup, create jobs.csv with headers if it doesn't exist and generate the initial dashboard.
Data Flow:

User → Form → Submit → Parse URL → Append to CSV → Regenerate HTML → View Dashboard.


Deployment Structure:

Source: app.py, jobs.csv (persistent), dashboard.html (regenerated).
Runtime: Flask app hosted on cloud; CSV and HTML stored in the app's filesystem or cloud volume for durability.

Actionable Development Steps
The following steps outline the remaining work to complete and deploy the tool. Each step includes clear acceptance criteria to verify completion. Assume starting from the sample code provided in the conversation history.
Step 1: Refine and Test Core Code Locally

Tasks:

Update the sample app.py to handle edge cases in URL parsing (e.g., no filename, query params, or non-standard encodings).
Add basic input validation (e.g., ensure link is a string, assignee is non-empty).
Test with sample links like "https://jbhifi.sharepoint.com/sites/Backstage/JBMerchandisingDocuments/INSTALL%20ADVICE%20-%20Garmin%20IDU%20Update%20-%20Forerunner%20265,%20265s,%20255%20-%20SEPT25.docx?id=2774895&web=1" to confirm job name extracts as "INSTALL ADVICE - Garmin IDU Update - Forerunner 265,265s,255 - SEPT25".

Acceptance Criteria:
Code runs without errors via python app.py.
Form submission correctly extracts job name, appends to CSV, and updates HTML.
Dashboard shows sorted table with at least one test entry.
Tested on multiple sample URLs; no network requests occur.

Step 2: Enhance Error Handling and Usability

Tasks:
Add try-except blocks for file I/O and URL parsing to prevent crashes (e.g., redirect to form with error message on failure).
Improve form HTML with labels and basic styling (e.g., via inline CSS for a "cleaner Excel" look).
Ensure timestamp uses ISO format for sorting reliability.

Acceptance Criteria:
Invalid inputs (e.g., empty fields) show user-friendly errors without breaking the app.
Dashboard table includes borders and is readable (e.g., via <table border="1">).
Manual tests confirm robustness: Simulate 10 submissions; verify sorting and display.

Step 3: Prepare for Deployment

Tasks:
Create a requirements.txt file with "flask" (and "gunicorn" if using).
Configure persistent storage for CSV and HTML (e.g., use environment variables for paths if on cloud).
Write a simple README.md with run instructions.


Acceptance Criteria:
requirements.txt allows pip install -r requirements.txt to set up dependencies.
Code uses relative paths or env vars for files, ensuring portability.
README includes local run steps and deployment notes.



Step 4: Deploy to Cloud Hosting

Tasks:
Sign up for a free cloud service (e.g., Render.com).
Upload code, set build command (pip install -r requirements.txt), and run command (gunicorn app:app or python app.py).
Test access via the provided URL.

Acceptance Criteria:
App is live at a public URL (e.g., https://job-tool.onrender.com).
Form and dashboard accessible from multiple browsers/devices.
Submissions persist across restarts (confirm CSV saves data).
No authentication required; tool functions as described.

Step 5: Final Validation and Documentation

Tasks:
Perform end-to-end testing with real users (or simulate): Submit jobs, view dashboard.
Update this handoff document if any changes occur during implementation.

Acceptance Criteria:
Tool meets all core functionality requirements without errors.
Dashboard updates in real-time on submission.
Document is comprehensive; another AI can replicate/setup without questions.