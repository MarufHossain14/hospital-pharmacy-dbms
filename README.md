# Hospital-Pharmacy Management System

A Flask web application for managing patient records, prescriptions, and generating reports for a hospital-pharmacy database.

**[View Full Project Report](report/report.pdf)**

## Features

- **Patient Management**: View patient list and detailed patient information
- **Prescription Management**: Add new prescriptions with medication details
- **Reports & Analytics**: View top prescribed medications and doctor workload statistics

## Quick Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure database in `db.py`:
   - Update `host`, `user`, `password`, and `database` settings

3. Run the application:
```bash
python app.py
```

4. Open browser to `http://localhost:5000`

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML, Bootstrap, Jinja2

## Screenshots

![Patient List](screenshots/Screenshot1.png)

![Patient Details](screenshots/Screenshot2.png)

![Add Prescription](screenshots/Screenshot3.png)

![Reports & Analytics](screenshots/Screenshot4.png)

## Project Structure

- `app.py` - Main Flask application
- `db.py` - Database configuration
- `templates/` - HTML templates
- `report/` - Detailed project documentation

For complete documentation, database schema, and technical details, see **[report.pdf](report/report.pdf)**

