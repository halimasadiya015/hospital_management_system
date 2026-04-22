# Hospital Appointment Management System

A complete Hospital Management System built with Python Flask for managing patient appointments, doctor schedules, and hospital operations.

## Features

### 1. User Roles & Authentication
- **Patients**: Register, login, book appointments, view history, reschedule/cancel appointments
- **Doctors**: Login, manage availability, view appointments, add consultation notes
- **Admin**: Manage users, doctors, and appointments, view system statistics

### 2. Core Functionality
- **User Authentication**: Secure login/logout with Flask-Login and password hashing
- **Patient Registration**: Self-registration with profile management
- **Doctor Listings**: View all available doctors with specialization
- **Appointment Booking**: Book appointments with available time slots
- **Double-Booking Prevention**: Database constraints ensure no double bookings
- **Rescheduling & Cancellation**: Modify or cancel appointments
- **Role-Based Dashboards**: Customized dashboards for each user role

### 3. Database
- **SQLite** for development (easily switchable to MySQL)
- **SQLAlchemy ORM** for database interactions
- **Proper relationships** between Users, Doctors, Patients, and Appointments
- **Database constraints** for data integrity

### 4. Frontend
- **Bootstrap 5** for responsive design
- **HTML5 & CSS3** for modern UI
- **JavaScript** for dynamic interactions
- **Mobile-friendly** interface

## Project Structure

```
hospital_management_system/
│
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration settings
│   ├── models.py                # Database models
│   ├── forms.py                 # WTForms form definitions
│   ├── routes.py                # Flask routes & blueprints
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css        # Custom styles
│   │   ├── js/
│   │   │   └── scripts.js       # JavaScript functionality
│   │   └── images/              # Image assets
│   │
│   └── templates/
│       ├── base.html            # Base template
│       ├── index.html           # Home page
│       ├── register.html        # Patient registration
│       ├── logn.html            # Login page
│       ├── about.html           # About page
│       ├── contact.html         # Contact page
│       ├── change_password.html # Password change
│       │
│       ├── dashboard/
│       │   ├── patient_dashboard.html
│       │   ├── doctor_dashboard.html
│       │   └── admin_dashboard.html
│       │
│       ├── appointments/
│       │   ├── books.html       # Book appointment
│       │   ├── view.html        # View appointments
│       │   └── edit.html        # Reschedule appointment
│       │
│       ├── patient/
│       │   └── profile.html     # Patient profile
│       │
│       ├── doctor/
│       │   ├── profile.html     # Doctor profile
│       │   ├── schedule.html    # Doctor schedule
│       │   ├── time_slots.html  # Manage time slots
│       │   ├── appointment_detail.html
│       │   └── add_notes.html   # Add consultation notes
│       │
│       └── admin/
│           ├── users.html       # Manage users
│           ├── doctors.html     # Manage doctors
│           ├── create_doctor.html
│           └── appointments.html # Manage appointments
│
├── instance/                    # Instance folder for database
├── migrations/                  # Database migrations (if using Alembic)
├── tests/
│   └── test_app.py             # Unit tests
│
├── run.py                       # Entry point
├── seed_db.py                   # Database seeding script
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## Setup Instructions

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Step 1: Clone/Setup Project
```bash
cd hospital_management_system
```

### Step 2: Create Virtual Environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Initialize Database
```bash
# Run the seed script to populate sample data
python seed_db.py
```

### Step 5: Run Application
```bash
python run.py
```

The application will start at `http://localhost:5000`

## Usage

### Login Credentials (After Seeding)

**Admin:**
- Username: `admin`
- Password: `password123`

**Doctors:**
- Usernames: `doctor1`, `doctor2`, `doctor3`, `doctor4`
- Password: `password123` (same for all)

**Patients:**
- Usernames: `patient1`, `patient2`, `patient3`, `patient4`
- Password: `password123` (same for all)

### Key Features by Role

#### Patient
1. Register new account
2. Complete profile with medical information
3. Browse available doctors
4. Book appointments with preferred doctor and time
5. View appointment history
6. Reschedule upcoming appointments
7. Cancel appointments
8. Receive appointment notifications

#### Doctor
1. View personal profile and specialization
2. Set available time slots (days and times)
3. View schedule and patient appointments
4. Access patient information and medical history
5. Add consultation notes after appointments
6. Mark appointments as completed

#### Admin
1. View system statistics and overview
2. Manage all users (activate/deactivate)
3. Manage doctor accounts (create, view)
4. View and manage all appointments
5. Cancel appointments if needed
6. Monitor system activities

## Database Models

### User
- Base user model with authentication
- Roles: patient, doctor, admin
- Fields: username, email, password_hash, name, phone, role, is_active

### Patient
- Extended user information for patients
- Fields: date_of_birth, gender, address, medical_history, allergies, emergency_contact

### Doctor
- Extended user information for doctors
- Fields: specialization, license_number, experience_years, bio, is_available

### DoctorTimeSlot
- Doctor's available appointment times
- Fields: day_of_week, start_time, end_time, max_appointments

### Appointment
- Appointment bookings between patients and doctors
- Constraint: unique (doctor_id, appointment_date, appointment_time) prevents double booking
- Fields: patient_id, doctor_id, appointment_date, appointment_time, reason, status, notes

### Notification
- Appointment notifications and confirmations
- Fields: user_id, appointment_id, notification_type, subject, message, is_sent, sent_at

## Security Features

✅ **Password Security**
- Passwords hashed with Werkzeug
- Never stored in plain text

✅ **Authentication**
- Flask-Login for session management
- Login required decorators on protected routes
- Secure session cookies

✅ **Authorization**
- Role-based access control
- Users can only access their own data
- Admin-only routes for management features

✅ **Form Security**
- CSRF protection with Flask-WTF
- Input validation on all forms
- SQL injection prevention via SQLAlchemy ORM

✅ **Database Integrity**
- Unique constraints on critical fields
- Foreign key relationships
- Cascade deletes for data consistency

## API Endpoints

### Authentication
- `GET/POST /auth/register` - Patient registration
- `GET/POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `GET/POST /auth/change-password` - Change password

### Patient Routes
- `GET /patient/dashboard` - Patient dashboard
- `GET/POST /patient/profile` - Patient profile management
- `GET /patient/appointments` - View all appointments
- `GET/POST /patient/book-appointment` - Book new appointment
- `GET/POST /patient/appointment/<id>/reschedule` - Reschedule appointment
- `POST /patient/appointment/<id>/cancel` - Cancel appointment
- `GET /patient/api/available-times` - Get available time slots (API)

### Doctor Routes
- `GET /doctor/dashboard` - Doctor dashboard
- `GET/POST /doctor/profile` - Doctor profile management
- `GET /doctor/schedule` - View schedule
- `GET/POST /doctor/time-slots` - Manage time slots
- `POST /doctor/time-slot/<id>/delete` - Delete time slot
- `GET /doctor/appointment/<id>` - View appointment details
- `GET/POST /doctor/appointment/<id>/add-notes` - Add consultation notes

### Admin Routes
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/users` - Manage users
- `POST /admin/user/<id>/toggle-status` - Activate/deactivate user
- `GET /admin/doctors` - Manage doctors
- `GET/POST /admin/doctor/create` - Create doctor account
- `GET /admin/appointments` - Manage appointments
- `POST /admin/appointment/<id>/cancel` - Cancel appointment

## Configuration

Edit `app/config.py` to change:
- Database URI (SQLite or MySQL)
- Secret key
- Session settings
- Flask-Login settings
- File upload limits

## Extending the System

### Add Email Notifications
```python
# In seed_db.py or notifications module
from flask_mail import Mail, Message

# Configure Flask-Mail and send emails on appointment changes
```

### Add SMS Notifications
```python
# Integrate Twilio for SMS notifications
from twilio.rest import Client
```

### Deploy to Production
1. Set `FLASK_ENV=production`
2. Use production database (MySQL recommended)
3. Enable HTTPS and secure cookies
4. Use environment variables for secrets
5. Deploy with Gunicorn + Nginx

## Troubleshooting

### Issue: Database locked error
- Delete `instance/hospital.db` and run `python seed_db.py` again

### Issue: Port 5000 already in use
- Change port in `run.py` or kill the process using port 5000

### Issue: Appointment slots not loading
- Clear browser cache
- Check browser console for JavaScript errors
- Verify doctor has time slots defined

## Technologies Used

- **Backend**: Python 3.7+, Flask 2.3
- **Database**: SQLite (dev) / MySQL (production)
- **ORM**: SQLAlchemy
- **Authentication**: Flask-Login
- **Forms**: WTForms
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Scripting**: JavaScript
- **Password Hashing**: Werkzeug

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions, please create an issue in the repository.

---

**Built with ❤️ for better healthcare management**
# hospital_management_system
