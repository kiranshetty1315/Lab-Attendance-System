# Lab Attendance System

A web-based kiosk system for tracking student attendance in computer labs with real-time check-in/check-out functionality and administrative controls.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation & Setup](#installation--setup)
- [Architecture & System Design](#architecture--system-design)
- [Database & File Structure](#database--file-structure)
- [Usage Workflows](#usage-workflows)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Technology Stack](#technology-stack)
- [Security](#security)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements](#future-enhancements)

---

## Overview

### Problem Statement
Educational institutions need an efficient way to track student attendance in computer labs. Manual attendance systems are error-prone and time-consuming, while the Lab Attendance System provides automated, real-time tracking with minimal human intervention.

### Key Capabilities
- **Real-time Attendance Tracking**: Students check in/out using a simple kiosk interface
- **Intelligent Logic**: Automatically determines check-in vs. check-out based on session context and history
- **Admin Dashboard**: Full control over sessions, lab configuration, and report generation
- **Comprehensive Reporting**: Daily and historical attendance reports in Excel format
- **Session Management**: Schedule lectures and practice sessions with time-based validation

### Who Uses It?
- **Students**: Use the kiosk interface to record their lab presence
- **Administrators/Lab Managers**: Configure the system, manage sessions, and generate reports
- **Instructors/Lecturers**: Sessions are associated with specific instructors for attendance tracking

---

## Features

### 1. Kiosk-Based Attendance Tracking
- Simple, user-friendly interface for rapid check-in/check-out
- Real-time feedback with student name validation
- Automatic detection of check-in vs. check-out actions
- Protection against duplicate scans within short time intervals (1-minute minimum gap)
- Same-system enforcement (students must check out from the system they checked in on)

### 2. Admin Dashboard
- **First-Time Setup**: Initialize lab configuration, admin credentials, and system details
- **Session Management**: Create and manage lectures/practice sessions with time windows
- **Lab Configuration**: Set total systems and disable problematic/under-maintenance systems
- **Report Generation**: Generate daily consolidated reports with attendance data
- **Dashboard Controls**: View lab status, active sessions, and real-time metrics

### 3. Session Management
- Schedule lectures and practice sessions with specific dates and time ranges
- Associate sessions with subjects and instructors/lecturers
- Set validity periods for active session tracking
- Support for multiple session types (Lecture, Practice)

### 4. Attendance Reporting
- Daily reports showing check-in times, check-out times, and session duration
- Aggregated reports by subject and session type
- Excel-based export for easy sharing and analysis
- Automatic pairing of check-in/check-out records

### 5. Real-Time Feedback
- Instant confirmation of check-in/check-out actions
- Error messages for validation failures
- Display of student information for verification

---

## Installation & Setup

### System Requirements
- **Operating System**: Windows, macOS, or Linux
- **Python Version**: 3.8 or higher
- **Disk Space**: Minimum 500MB for initial setup

### Prerequisites
The following Python packages are required:
- Flask (web framework)
- openpyxl (Excel file handling)
- pandas (data manipulation)
- Additional dependencies listed in `requirements.txt`

### Installation Steps

#### 1. Clone/Download Repository
```bash
# If using Git
git clone https://github.com/kiranshetty1315/Lab-Attendance-System.git
cd lab-attendance

# Or extract the provided ZIP file
```

#### 2. Create a Virtual Environment (Recommended)
```bash
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Run the Application
```bash
# Production mode
python app.py

# The application will start on http://localhost:5000
```

#### 5. Initial Setup (First Time Only)
- Open your browser and navigate to `http://localhost:5000/admin`
- You'll be redirected to the setup page (`/admin/setup`)
- Fill in the setup form:
  - **Admin Password**: Create a secure password for admin access
  - **Lab ID**: Unique identifier for your lab (e.g., "CS-Lab-001")
  - **Lab Name**: Descriptive name for the lab
  - **Total Systems**: Number of workstations in the lab
- Click "Initialize System"
- The system will create necessary configuration files and directories

#### 6. Log In to Admin Dashboard
- Navigate to `http://localhost:5000/admin`
- Enter your admin password
- You're now ready to configure sessions and manage the lab

### For Developers

#### Setting Up Development Environment
```bash
# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8  # Optional: for testing and code quality

# Run the application in debug mode
FLASK_ENV=development FLASK_DEBUG=1 python app.py

# Application will auto-reload on file changes
```

#### Project Structure
```
lab-attendance/
├── app.py                      # Flask app initialization
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── core/                       # Core utilities
│   ├── clock.py               # Date/time utilities
│   └── paths.py               # File path resolution
├── modules/                    # Main application modules
│   ├── kiosk/                 # Student kiosk interface
│   ├── admin/                 # Admin controls and dashboard
│   ├── attendance/            # Attendance tracking logic
│   ├── reports/               # Report generation
│   ├── students/              # Student data management
│   └── common/                # Shared utilities
├── templates/                  # HTML templates
├── static/                     # CSS, JavaScript, images
├── data/                       # Data storage
│   ├── config/                # Configuration files
│   ├── attendance/            # Attendance records
│   └── master/                # Master data (students)
└── reports/                    # Generated reports
```

---

## Architecture & System Design

### High-Level Architecture

The system follows a modular Flask application pattern with clear separation of concerns:

```
┌─────────────────┐
│   Web Browser   │
├─────────────────┤
│  HTML/CSS/JS    │
├─────────────────┤
│  Kiosk / Admin  │
└────────┬────────┘
         │ HTTP/REST
┌────────▼────────┐
│  Flask Routes   │
│  (kiosk, admin) │
├─────────────────┤
│  Service Layer  │
│ (attended svc,  │
│  auth, reports) │
├─────────────────┤
│  Data Layer     │
│ (Excel files,   │
│  JSON config)   │
└─────────────────┘
```

### Module Organization

| Module | Purpose | Key Components |
|--------|---------|-----------------|
| **Kiosk** | Student attendance interface | routes.py, service.py |
| **Admin** | Management dashboard and controls | routes.py, auth_service.py, session_store.py, config_provider.py |
| **Attendance** | Core attendance logic | excel_writer.py, reader.py, classifier.py |
| **Reports** | Report generation | daily_report.py |
| **Students** | Student data access | repository.py |
| **Common** | Shared utilities | guards.py |

### Data Flow: Scan → Validation → Classification → Logging

```
1. Student scans ID + System Number (Kiosk)
   ↓
2. Validation Phase
   - Check if system is available
   - Check if student is active
   - Verify time-gap protection
   - Validate system availability
   ↓
3. Classification Phase
   - Determine if action is CHECK-IN or CHECK-OUT
   - Use classifier logic based on previous scan
   - Consider time and session context
   ↓
4. Logging Phase
   - Record attendance entry in Excel file
   - Include timestamp, system number, subject, session type
   - Generate real-time feedback
   ↓
5. Response
   - Display confirmation to student
   - Update interface
```

### Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Excel-Based Storage** | Easy data access, no database setup, familiar format for admins |
| **Time-Gap Protection** | Prevents accidental duplicate scans within 1-minute window |
| **Same-System Enforcement** | Ensures accurate tracking when students move between systems |
| **Session-Aware Logic** | Attendance is linked to specific lectures/practice sessions |
| **Flask Framework** | Lightweight, easy to deploy, good for educational projects |

---

## Database & File Structure

### Configuration Storage

Located in `data/config/`:

```
data/config/
├── admin_credentials.json      # Admin login credentials (SHA256 hashed)
│   └── {"password": "sha256_hash"}
└── app_config.json             # Lab settings
    └── {"lab_id": "CS-Lab-1", "lab_name": "Computer Lab 1",
         "total_systems": 30, "disabled_systems": [5, 12, 18]}
```

### Attendance File Hierarchy

```
data/attendance/
└── LAB_ID/                     # Lab identifier
    └── YYYY-MM-DD/            # Date directory
        ├── LECTURE.xlsx        # Lecture attendance
        ├── PRACTICE.xlsx       # Practice session attendance
        └── [SUBJECT].xlsx      # Subject-specific attendance
```

**Attendance File Format:**
```
Column A: Student ID
Column B: Student Name
Column C: System Number
Column D: Check-In Time (HH:MM:SS)
Column E: Check-Out Time (HH:MM:SS)
Column F: Duration (minutes)
Column G: Session Type (Lecture/Practice)
Column H: Subject/Instructor
Column I: Remarks
```

### Report File Structure

```
reports/
└── LAB_ID/
    └── YYYY-MM/               # Month directory
        └── YYYY-MM-DD.xlsx    # Consolidated daily report
```

**Report Format:**
- Aggregates all subject files for a specific date
- Shows student-wise check-in/check-out times
- Calculates session duration
- Organized by session type

### Master Data

Located in `data/master/`:

```
data/master/
└── students.xlsx              # Student database
```

**Format:**
```
Column A: Student ID
Column B: Student Name
Column C: Branch
Column D: Section
Column E: Year
Column F: Status (Active/Inactive)
```

### Example File Paths

- Config: `data/config/admin_credentials.json`
- Today's attendance: `data/attendance/CS-Lab-1/2024-02-21/LECTURE.xlsx`
- Monthly report: `reports/CS-Lab-1/2024-02/2024-02-21.xlsx`
- Student master: `data/master/students.xlsx`

---

## Usage Workflows

### For Administrators

#### 1. Initial System Setup
1. Start the application: `python app.py`
2. Navigate to `http://localhost:5000/admin`
3. Fill in setup form:
   - Admin password
   - Lab ID (unique identifier)
   - Lab name (display name)
   - Total systems (number of workstations)
4. Click "Initialize System"
5. Redirect to login page

#### 2. Creating Class Sessions
1. Log in to admin dashboard
2. Go to "Session Management"
3. Click "Add New Session"
4. Fill in details:
   - **Date**: Session date
   - **Session Type**: Lecture or Practice
   - **Subject**: Course/subject name
   - **Instructor/Lecturer**: Name of the instructor
   - **Start Time**: Session start time (HH:MM)
   - **End Time**: Session end time (HH:MM)
5. Save session
6. Session becomes active within the specified time window

#### 3. Managing Lab Configuration
1. Go to "Lab Settings" in dashboard
2. View/modify:
   - **Total Systems**: Update if lab size changes
   - **Disabled Systems**: List systems under maintenance (comma-separated)
3. Save changes
4. Disabled systems reject check-in attempts

#### 4. Generating Reports
1. Navigate to "Reports" section
2. Select date: `YYYY-MM-DD`
3. Click "Generate Report"
4. System aggregates all attendance files for the date
5. Download consolidated Excel report
6. Report shows:
   - All students who checked in/out
   - Check-in times, check-out times
   - Session duration
   - By subject and session type

#### 5. Troubleshooting and Maintenance
- **Check System Status**: Dashboard shows active sessions and system availability
- **View Logs**: Attendance files stored in `data/attendance/`
- **Reset System**: Use admin interface to reset daily attendance if needed
- **Disable/Enable Systems**: Manage under-maintenance systems from Lab Settings

### For Students

#### 1. Checking In
1. Approach the kiosk terminal
2. Enter **Student ID** in the first field
3. Enter **System Number** in the second field
4. Press "Check In" button
5. See confirmation message with name and time
6. System records check-in timestamp

#### 2. Checking Out
1. When leaving the lab, return to the kiosk
2. Enter the **same Student ID** and **same System Number**
3. Press "Check Out" button
4. See confirmation with check-out time and session duration
5. System records check-out timestamp

#### 3. Error Messages and Resolution

| Error | Cause | Resolution |
|-------|-------|-----------|
| "Student not found" | ID not in master data | Check student ID, contact admin |
| "System unavailable" | System marked as disabled | Use another available system |
| "Already checked in" | Duplicate check-in within 1 minute | Wait a moment and try again |
| "Invalid system number" | System number exceeds total systems | Enter correct system number |
| "No active session" | No lecture/practice during this time | Return during scheduled session |

---

## Configuration

### Modifying Lab Settings
1. Log in to admin dashboard
2. Go to "Lab Configuration"
3. Edit settings:
   ```json
   {
     "lab_id": "CS-Lab-1",
     "lab_name": "Computer Lab 1",
     "total_systems": 30,
     "disabled_systems": [5, 12, 18]
   }
   ```
4. Save changes

### Session Scheduling
- Sessions are created through the admin interface
- Each session has:
  - Specific date and time window
  - Session type (Lecture/Practice)
  - Subject and instructor name
  - Validity status (active/inactive)
- Active sessions during the current time window automatically apply attendance rules

### System Management
- List disabled systems in `app_config.json`
- Disabled systems reject all check-in attempts
- Update when systems are repaired or the lab is expanded

### Report Generation Settings
- Reports automatically aggregate all attendance records for a date
- Format: Excel (.xlsx)
- Location: `reports/LAB_ID/YYYY-MM/YYYY-MM-DD.xlsx`
- Can be generated on-demand from admin dashboard

---

## API Endpoints

### Kiosk Endpoints

#### GET /kiosk
Displays the kiosk interface for check-in/check-out.

#### POST /kiosk/scan
Processes a student scan.

**Request Body:**
```json
{
  "student_id": "CS001",
  "system_number": 5
}
```

**Response (Success):**
```json
{
  "status": "success",
  "action": "check-in",
  "student_name": "John Doe",
  "timestamp": "14:30:45",
  "message": "Check-in successful"
}
```

**Response (Error):**
```json
{
  "status": "error",
  "error": "Student not found",
  "message": "Please check your student ID"
}
```

### Admin Endpoints

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|-----------------|
| `/admin` | GET | Admin login page | None (redirects to setup if first-time) |
| `/admin/setup` | GET, POST | Initial system setup | None |
| `/admin/login` | POST | Admin authentication | Password verification |
| `/admin/dashboard` | GET | Main admin dashboard | Admin session required |
| `/admin/sessions` | GET, POST | Manage class sessions | Admin session required |
| `/admin/config` | GET, POST | Modify lab configuration | Admin session required |
| `/admin/reports` | GET, POST | Generate reports | Admin session required |
| `/admin/logout` | GET | End admin session | Admin session required |

---

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Backend Framework** | Flask | 2.x |
| **Data Storage** | Excel (.xlsx) | openpyxl 3.x |
| **Data Processing** | Pandas | 1.x |
| **Frontend** | HTML5, CSS3, JavaScript (Vanilla) | ES6+ |
| **Server** | Werkzeug (Flask development server) | Built-in |
| **Authentication** | Flask Sessions | Built-in |
| **Password Hashing** | SHA256 | Standard library |

### Dependencies
```
Flask              # Web framework
openpyxl           # Excel file manipulation
pandas             # Data analysis and manipulation
python-dateutil    # Date/time utilities
Werkzeug           # WSGI utilities (with Flask)
```

---

## Security

### Current Security Measures
1. **Admin Authentication**: SHA256 hashed password (stored in `admin_credentials.json`)
2. **Session-Based Access**: Flask sessions with HTTP-only cookies
3. **Input Validation**: Type checking and range validation on kiosk and admin inputs
4. **System State Validation**: Checks if system is properly initialized before operations

### Password Hashing Mechanism
- Passwords are hashed using SHA256
- Currently **not salted** (see recommendations below)
- Stored in `data/config/admin_credentials.json`

### Recommendations for Production Deployment

#### 1. **Implement Password Salting and Hashing**
```python
# Replace SHA256 with bcrypt for production
from werkzeug.security import generate_password_hash, check_password_hash

password_hash = generate_password_hash(password, method='pbkdf2:sha256')
```

#### 2. **Use HTTPS**
- Deploy behind a reverse proxy (nginx/Apache) with SSL certificates
- Enforce HTTPS for all connections
- Use secure cookies with `SESSION_COOKIE_SECURE` and `SESSION_COOKIE_HTTPONLY`

#### 3. **Database Migration**
- Consider migrating from Excel to a relational database (PostgreSQL, MySQL)
- Provides better concurrency, security, and performance
- Enables more sophisticated access controls

#### 4. **Input Sanitization**
- Implement request validation using Flask validators
- Sanitize all user inputs to prevent injection attacks
- Limit file upload sizes and types

#### 5. **Rate Limiting**
- Implement rate limiting on login attempts (prevent brute force)
- Throttle API endpoints to prevent abuse

#### 6. **Logging and Monitoring**
- Log all admin actions (session creation, report generation)
- Monitor for suspicious activity
- Keep audit trail for compliance

#### 7. **Environment Variables**
- Store sensitive configuration in environment variables
- Never commit secrets to version control
- Use `.env` files (with `.gitignore`)

### Known Limitations
- Excel-based concurrency limitations (multiple simultaneous writes may cause issues)
- Password hashing not salted (vulnerable to rainbow table attacks)
- No encryption of data at rest
- No role-based access control (all admins have full access)

---

## Troubleshooting

### Common Issues and Solutions

#### Issue: "404 Not Found" on `/admin`
**Cause**: Flask application not running or incorrect URL
**Solution**:
1. Verify application is running: `python app.py`
2. Check port: Default is `http://localhost:5000`
3. Check firewall rules if accessing from another machine

#### Issue: "Setup page not accessible after first-time setup"
**Cause**: System already initialized (setup only runs once)
**Solution**:
1. Go directly to admin login: `/admin/login`
2. If you forgot password, delete `data/config/admin_credentials.json` and restart app
3. Warning: This resets the system and you'll need to run setup again

#### Issue: "Excel files corrupted or unreadable"
**Cause**: Concurrent access to attendance files or improper shutdown
**Solution**:
1. Check file integrity: Open in Microsoft Excel or LibreOffice
2. Stop the application
3. Backup the `data/` directory
4. Delete corrupted files and restart
5. Consider implementing file locking for concurrent access

#### Issue: "Attendance not recording"
**Cause**: Disabled system, inactive session, or system not initialized
**Solution**:
1. Check if system is in disabled list: View in admin dashboard
2. Verify an active session exists for the current time
3. Check if system has been initialized: `/admin/setup` should show "Already initialized"
4. Check file permissions in `data/attendance/` directory

#### Issue: Slow report generation
**Cause**: Large amount of data, slow disk I/O, or excessive Excel file operations
**Solution**:
1. Run reports during off-peak hours
2. Archive old attendance files after 1-2 months
3. Consider database migration for better performance

### Debug Mode
Enable debug logging for development:

```bash
# Set debug environment variable
export FLASK_DEBUG=1
export FLASK_ENV=development

# Run application
python app.py
```

In debug mode:
- Application auto-reloads on file changes
- Detailed error messages are displayed
- Debugger is available on errors

### Log Locations
- **Attendance Records**: `data/attendance/LAB_ID/YYYY-MM-DD/`
- **Configuration**: `data/config/`
- **Generated Reports**: `reports/LAB_ID/YYYY-MM/`
- **Flask Logs**: Console output when running `python app.py`

### Checking System Health
1. **Admin Dashboard**: Shows active sessions and system status
2. **File System**: Check `data/` and `reports/` directories for files
3. **Browser Console**: F12 → Console tab for JavaScript errors
4. **Terminal**: Check Flask application output for errors

---

## Future Enhancements

### Potential Improvements

#### 1. **Database Migration**
- Migrate from Excel to PostgreSQL/MySQL
- Benefits: Better concurrency, security, query performance
- Estimated impact: Moderate complexity, significant performance gain

#### 2. **Role-Based Access Control (RBAC)**
- Multiple admin roles: Super Admin, Lab Manager, Instructor view-only
- Granular permissions for different operations
- Better accountability and security

#### 3. **Mobile App**
- Mobile kiosk interface for tablets/smartphones
- QR code scanning support
- Offline capability for unreliable network conditions

#### 4. **Advanced Analytics**
- Dashboard with attendance trends and statistics
- Student performance correlation with attendance
- Lab utilization heat maps
- Export reports in multiple formats (PDF, CSV, JSON)

#### 5. **Automated Email Reports**
- Daily attendance digest via email
- Alerts for low attendance patterns
- Integration with email servers (SMTP)

#### 6. **Biometric Integration**
- Fingerprint/iris recognition scanners
- Integration with biometric devices
- Enhanced security and automation

#### 7. **Cloud Sync & Backup**
- OneDrive/Google Drive integration for backup
- Cloud-based report storage
- Automatic daily backups

#### 8. **Attendance Policies**
- Configurable attendance rules per subject/instructor
- Late arrival handling
- Absence penalties
- Automated notifications

#### 9. **Integration with Student Management System (SMS)**
- Sync student data with existing SMS
- Automatic roster updates
- Grade-linked attendance tracking

#### 10. **Multi-Lab Support**
- Manage multiple labs from single dashboard
- Centralized reporting
- Lab comparison analytics

---

## Support & Contact

### Reporting Issues
For bugs, feature requests, or questions:
1. Check the Troubleshooting section above
2. Review existing documentation
3. Consult the project repository for known issues
4. Contact the development team with:
   - Detailed description of the issue
   - Steps to reproduce
   - Screenshots/error logs if applicable
   - System information (OS, Python version)

### Repository Information
- **Repository**: [Lab Attendance GitHub Repository](https://github.com/kiranshetty1315/Lab-Attendance-System)
- **Issue Tracker**: [GitHub Issues](https://github.com/kiranshetty1315/Lab-Attendance-System/issues)
- **Documentation**: README.md (this file)
---

## Changelog

### Version 1.0.0 (Initial Release)
- Kiosk-based attendance tracking
- Admin dashboard and configuration
- Session management
- Report generation
- Excel-based storage

---

**Last Updated**: February 2024
**Project Status**: Active Development
**Maintained By**: Kiran Shetty
