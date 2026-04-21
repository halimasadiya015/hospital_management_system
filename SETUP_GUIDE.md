# SETUP GUIDE - Hospital Appointment Management System

Complete step-by-step setup instructions for the Hospital Management System.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation on Windows](#installation-on-windows)
3. [Installation on macOS/Linux](#installation-on-macos-linux)
4. [Quick Start](#quick-start)
5. [Database Setup](#database-setup)
6. [Running Tests](#running-tests)
7. [Troubleshooting](#troubleshooting)

---

## System Requirements

- **Python 3.7 or higher** (Download from https://www.python.org)
- **Git** (Optional, for version control)
- **Modern Web Browser** (Chrome, Firefox, Safari, Edge)
- **At least 500MB** free disk space

**Check your Python version:**
```bash
python --version
# or
python3 --version
```

---

## Installation on Windows

### Step 1: Download Python
1. Go to https://www.python.org/downloads/
2. Download Python 3.10 or higher
3. Run the installer
4. **IMPORTANT**: Check "Add Python to PATH"
5. Click "Install Now"

### Step 2: Verify Installation
Open Command Prompt (cmd.exe) and run:
```bash
python --version
pip --version
```

### Step 3: Navigate to Project Directory
```bash
cd C:\Users\YourUsername\Desktop\hospital_management_system
```

### Step 4: Create Virtual Environment
```bash
python -m venv venv
```

### Step 5: Activate Virtual Environment
```bash
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your command prompt.

### Step 6: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 7: Initialize Database
```bash
python seed_db.py
```

You should see output like:
```
==================================================
DATABASE SEEDING COMPLETE!
==================================================
...
```

### Step 8: Run Application
```bash
python run.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
```

### Step 9: Open in Browser
Open your web browser and go to: **http://localhost:5000**

---

## Installation on macOS/Linux

### Step 1: Verify Python Installation
```bash
python3 --version
pip3 --version
```

If not installed, install via Homebrew (macOS):
```bash
brew install python3
```

Or package manager on Linux:
```bash
sudo apt-get install python3 python3-pip  # Ubuntu/Debian
sudo yum install python3 python3-pip      # CentOS/RHEL
```

### Step 2: Navigate to Project Directory
```bash
cd ~/Desktop/hospital_management_system
```

### Step 3: Create Virtual Environment
```bash
python3 -m venv venv
```

### Step 4: Activate Virtual Environment
```bash
source venv/bin/activate
```

You should see `(venv)` in your command prompt.

### Step 5: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 6: Initialize Database
```bash
python seed_db.py
```

### Step 7: Run Application
```bash
python run.py
```

### Step 8: Open in Browser
Open your web browser and go to: **http://localhost:5000**

---

## Quick Start

### 1. Start the Application
```bash
# Make sure virtual environment is activated
python run.py
```

### 2. Login with Test Account
Navigate to http://localhost:5000 and click "Login"

**Test Credentials:**

**Admin:**
- Username: `admin`
- Password: `password123`

**Doctor:**
- Username: `doctor1` (or doctor2, doctor3, doctor4)
- Password: `password123`

**Patient:**
- Username: `patient1` (or patient2, patient3, patient4)
- Password: `password123`

### 3. Explore Features

#### As a Patient:
1. Login with `patient1` / `password123`
2. View dashboard
3. Click "Book Appointment"
4. Select a doctor and available time
5. View booked appointments
6. Try rescheduling or canceling

#### As a Doctor:
1. Login with `doctor1` / `password123`
2. View your dashboard
3. Go to "Manage Time Slots" and add availability
4. View your schedule
5. Click on an appointment to add notes

#### As an Admin:
1. Login with `admin` / `password123`
2. View system statistics
3. Go to "Management" > "Users" to manage users
4. Go to "Management" > "Doctors" to view doctors
5. Create a new doctor account

---

## Database Setup

### Default Database (SQLite)
The system uses SQLite by default for development.

**Location:** `instance/hospital.db`

### Reset Database
If you need to start fresh:

```bash
# Option 1: Delete and re-seed
rm instance/hospital.db
python seed_db.py

# Option 2: On Windows
del instance\hospital.db
python seed_db.py
```

### Using MySQL (Optional)

1. **Install MySQL:**
   - Download from https://www.mysql.com/downloads/mysql/
   - Install and note your root password

2. **Create Database:**
   ```bash
   mysql -u root -p
   CREATE DATABASE hospital_db;
   EXIT;
   ```

3. **Update `.env` file:**
   ```
   DATABASE_URL=mysql+pymysql://root:password@localhost/hospital_db
   ```

4. **Install MySQL driver:**
   ```bash
   pip install PyMySQL
   ```

5. **Seed database:**
   ```bash
   python seed_db.py
   ```

---

## Running Tests

### Install Testing Dependencies (Optional)
```bash
pip install pytest pytest-cov
```

### Run All Tests
```bash
pytest tests/test_app.py -v
```

### Run Specific Test
```bash
pytest tests/test_app.py::TestHospitalManagementSystem::test_user_login -v
```

### Generate Coverage Report
```bash
pytest tests/test_app.py --cov=app --cov-report=html
```

---

## Troubleshooting

### Problem: "python: command not found"
**Solution:** Python might be installed as `python3`
```bash
python3 --version
python3 -m venv venv
```

### Problem: "pip: command not found"
**Solution:** Use pip3 instead
```bash
pip3 install -r requirements.txt
```

### Problem: Virtual Environment won't activate
**Solution:** Try with absolute path
```bash
# Windows
C:\full\path\to\venv\Scripts\activate.bat

# macOS/Linux
source /full/path/to/venv/bin/activate
```

### Problem: Port 5000 already in use
**Solution 1:** Kill the process using port 5000
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:5000 | xargs kill -9
```

**Solution 2:** Change the port in `run.py`
```python
app.run(host='0.0.0.0', port=8000)  # Use 8000 instead of 5000
```

### Problem: "ModuleNotFoundError: No module named 'flask'"
**Solution:** Reinstall dependencies
```bash
pip install -r requirements.txt
```

### Problem: Database errors
**Solution:** Reset the database
```bash
rm instance/hospital.db
python seed_db.py
```

### Problem: Appointments not loading
**Solution:** Clear browser cache
- Chrome: Ctrl+Shift+Delete
- Firefox: Ctrl+Shift+Delete
- Safari: Safari > Preferences > Privacy > Manage Website Data

### Problem: Login not working
**Solution:** Make sure you're using correct credentials
```bash
# View all users in database
python
>>> from app import create_app
>>> from app.models import User
>>> app = create_app()
>>> with app.app_context():
...     users = User.query.all()
...     for u in users:
...         print(f"{u.username} - {u.role}")
>>> exit()
```

---

## Environment Variables

Edit `.env` file to configure:

```ini
# Flask
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=dev-secret-key-change-in-production

# Database
DATABASE_URL=sqlite:///hospital.db

# Email (optional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-password
```

---

## Project Structure Reference

```
hospital_management_system/
├── app/                    # Application package
│   ├── models.py          # Database models
│   ├── routes.py          # Flask routes
│   ├── forms.py           # WTForms
│   ├── config.py          # Configuration
│   ├── templates/         # HTML templates
│   └── static/            # CSS, JS, images
├── tests/                 # Unit tests
├── instance/              # SQLite database (auto-created)
├── venv/                  # Virtual environment
├── run.py                 # Entry point
├── seed_db.py             # Initialize test data
├── requirements.txt       # Dependencies
├── .env                   # Environment variables
└── README.md              # Documentation
```

---

## Next Steps

1. **Explore the UI:** Click around and understand the interface
2. **Try Different Roles:** Login as patient, doctor, and admin
3. **Create Test Data:** Use the forms to create your own data
4. **Customize:** Edit templates in `app/templates/` to customize design
5. **Extend:** Add new features using the provided structure

---

## Support & Resources

- **Flask Documentation:** https://flask.palletsprojects.com/
- **SQLAlchemy:** https://www.sqlalchemy.org/
- **Bootstrap:** https://getbootstrap.com/docs/5.0/
- **Python:** https://docs.python.org/3/

---

**Happy Testing! 🎉**
