# Hospital-Pharmacy Management System

A Flask web application for managing patient records, prescriptions, and generating reports for a hospital-pharmacy database.

## Features

- **Patient Management**: View patient list and detailed patient information
- **Prescription Management**: Add new prescriptions with medication details
- **Reports & Analytics**: View top prescribed medications and doctor workload statistics

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure database connection in `db.py`:
   - Update `host`, `user`, `password`, and `database` settings

3. Run the application:
```bash
python app.py
```

4. Open your browser to `http://localhost:5000`

## Screenshots

![Patient List](screenshots/Screenshot1.png)

![Patient Details](screenshots/Screenshot2.png)

![Add Prescription](screenshots/Screenshot3.png)

![Reports & Analytics](screenshots/Screenshot4.png)

## Requirements

- Python 3.x
- MySQL database
- Flask
- mysql-connector-python

