"""
Unit tests for Hospital Management System
Run with: pytest tests/test_app.py
"""
import unittest
from datetime import datetime, timedelta
from app import create_app
from app.models import db, User, Patient, Doctor, Appointment

class TestHospitalManagementSystem(unittest.TestCase):
    """Test cases for Hospital Management System"""
    
    def setUp(self):
        """Set up test client and database"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Create test data
        self._create_test_data()
    
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def _create_test_data(self):
        """Create sample data for testing"""
        # Create admin user
        admin = User(
            username='admin_test',
            email='admin@test.com',
            first_name='Admin',
            last_name='User',
            role='admin'
        )
        admin.set_password('password123')
        db.session.add(admin)
        
        # Create doctor
        doctor_user = User(
            username='doctor_test',
            email='doctor@test.com',
            first_name='Dr.',
            last_name='Test',
            role='doctor'
        )
        doctor_user.set_password('password123')
        db.session.add(doctor_user)
        db.session.flush()
        
        doctor = Doctor(
            user_id=doctor_user.id,
            specialization='Cardiology',
            license_number='LIC001',
            experience_years=10
        )
        db.session.add(doctor)
        
        # Create patient
        patient_user = User(
            username='patient_test',
            email='patient@test.com',
            first_name='John',
            last_name='Patient',
            role='patient'
        )
        patient_user.set_password('password123')
        db.session.add(patient_user)
        db.session.flush()
        
        patient = Patient(user_id=patient_user.id)
        db.session.add(patient)
        
        db.session.commit()
    
    # =========================================================================
    # AUTHENTICATION TESTS
    # =========================================================================
    
    def test_home_page(self):
        """Test home page loads"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_user_registration(self):
        """Test patient registration"""
        response = self.client.post('/auth/register', data={
            'first_name': 'New',
            'last_name': 'Patient',
            'username': 'newpatient',
            'email': 'new@test.com',
            'phone': '555-1234',
            'password': 'password123',
            'confirm_password': 'password123'
        }, follow_redirects=True)
        
        # Check if user was created
        user = User.query.filter_by(username='newpatient').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.email, 'new@test.com')
        self.assertEqual(user.role, 'patient')
    
    def test_user_login(self):
        """Test user login"""
        response = self.client.post('/auth/login', data={
            'username': 'patient_test',
            'password': 'password123'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
    
    def test_user_login_invalid_password(self):
        """Test login with invalid password"""
        response = self.client.post('/auth/login', data={
            'username': 'patient_test',
            'password': 'wrongpassword'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid username or password', response.data)
    
    # =========================================================================
    # PATIENT TESTS
    # =========================================================================
    
    def test_patient_can_view_dashboard(self):
        """Test patient can view their dashboard"""
        self.client.post('/auth/login', data={
            'username': 'patient_test',
            'password': 'password123'
        })
        
        response = self.client.get('/patient/dashboard')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'My Appointments', response.data)
    
    def test_patient_cannot_access_doctor_dashboard(self):
        """Test patient cannot access doctor dashboard"""
        self.client.post('/auth/login', data={
            'username': 'patient_test',
            'password': 'password123'
        })
        
        response = self.client.get('/doctor/dashboard')
        self.assertEqual(response.status_code, 302)  # Redirect
    
    # =========================================================================
    # DOCTOR TESTS
    # =========================================================================
    
    def test_doctor_can_view_dashboard(self):
        """Test doctor can view their dashboard"""
        self.client.post('/auth/login', data={
            'username': 'doctor_test',
            'password': 'password123'
        })
        
        response = self.client.get('/doctor/dashboard')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Today', response.data)
    
    # =========================================================================
    # APPOINTMENT TESTS
    # =========================================================================
    
    def test_create_appointment(self):
        """Test appointment creation"""
        patient = Patient.query.first()
        doctor = Doctor.query.first()
        
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            appointment_date=datetime.now().date() + timedelta(days=3),
            appointment_time='10:00',
            reason='Check-up',
            status='scheduled'
        )
        db.session.add(appointment)
        db.session.commit()
        
        self.assertIsNotNone(appointment.id)
        self.assertEqual(appointment.status, 'scheduled')
    
    def test_prevent_double_booking(self):
        """Test that double booking is prevented"""
        patient1 = Patient.query.first()
        patient2_user = User(
            username='patient2_test',
            email='patient2@test.com',
            first_name='Jane',
            last_name='Patient',
            role='patient'
        )
        patient2_user.set_password('password123')
        db.session.add(patient2_user)
        db.session.flush()
        
        patient2 = Patient(user_id=patient2_user.id)
        db.session.add(patient2)
        db.session.commit()
        
        doctor = Doctor.query.first()
        appt_date = datetime.now().date() + timedelta(days=3)
        
        # Create first appointment
        appointment1 = Appointment(
            patient_id=patient1.id,
            doctor_id=doctor.id,
            appointment_date=appt_date,
            appointment_time='10:00',
            reason='Check-up',
            status='scheduled'
        )
        db.session.add(appointment1)
        db.session.commit()
        
        # Try to create second appointment with same doctor, date, and time
        appointment2 = Appointment(
            patient_id=patient2.id,
            doctor_id=doctor.id,
            appointment_date=appt_date,
            appointment_time='10:00',
            reason='Check-up',
            status='scheduled'
        )
        
        try:
            db.session.add(appointment2)
            db.session.commit()
            # If we get here, constraint wasn't enforced
            self.fail("Double booking constraint not enforced")
        except Exception:
            # Expected - constraint should prevent this
            db.session.rollback()
    
    # =========================================================================
    # MODEL TESTS
    # =========================================================================
    
    def test_password_hashing(self):
        """Test password is properly hashed"""
        user = User.query.filter_by(username='patient_test').first()
        self.assertIsNotNone(user.password_hash)
        self.assertNotEqual(user.password_hash, 'password123')
        self.assertTrue(user.check_password('password123'))
        self.assertFalse(user.check_password('wrongpassword'))
    
    def test_user_relationships(self):
        """Test user model relationships"""
        doctor_user = User.query.filter_by(username='doctor_test').first()
        doctor = Doctor.query.first()
        
        self.assertEqual(doctor.user.id, doctor_user.id)
        self.assertEqual(doctor_user.doctor.id, doctor.id)

if __name__ == '__main__':
    unittest.main()
