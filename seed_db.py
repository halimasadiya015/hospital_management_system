"""
Database seed script - Create sample data for testing
Run with: python seed_db.py
"""
from datetime import datetime, timedelta
from app import create_app
from app.models import db, User, Patient, Doctor, DoctorTimeSlot, Appointment

def seed_database():
    """Populate database with sample data"""
    
    app = create_app('development')
    
    with app.app_context():
        # Clear existing data
        print("Clearing existing data...")
        db.drop_all()
        db.create_all()
        
        # ============================================================================
        # CREATE ADMIN USER
        # ============================================================================
        print("Creating admin user...")
        admin = User(
            username='admin',
            email='admin@hospital.com',
            first_name='Administrator',
            last_name='System',
            phone='555-0000',
            role='admin'
        )
        admin.set_password('password123')
        db.session.add(admin)
        
        # ============================================================================
        # CREATE DOCTORS
        # ============================================================================
        print("Creating doctors...")
        doctors_data = [
            {
                'username': 'doctor1',
                'email': 'dr.smith@hospital.com',
                'first_name': 'John',
                'last_name': 'Smith',
                'phone': '555-0001',
                'specialization': 'Cardiology',
                'license': 'LIC001',
                'experience': 15,
                'bio': 'Experienced cardiologist specializing in heart disease treatment and prevention.'
            },
            {
                'username': 'doctor2',
                'email': 'dr.jones@hospital.com',
                'first_name': 'Sarah',
                'last_name': 'Jones',
                'phone': '555-0002',
                'specialization': 'Neurology',
                'license': 'LIC002',
                'experience': 12,
                'bio': 'Specialist in neurological disorders and brain diseases.'
            },
            {
                'username': 'doctor3',
                'email': 'dr.patel@hospital.com',
                'first_name': 'Rajesh',
                'last_name': 'Patel',
                'phone': '555-0003',
                'specialization': 'General Medicine',
                'license': 'LIC003',
                'experience': 20,
                'bio': 'General practitioner with expertise in internal medicine.'
            },
            {
                'username': 'doctor4',
                'email': 'dr.wilson@hospital.com',
                'first_name': 'Emily',
                'last_name': 'Wilson',
                'phone': '555-0004',
                'specialization': 'Pediatrics',
                'license': 'LIC004',
                'experience': 10,
                'bio': 'Pediatrician dedicated to children\'s health and wellness.'
            },
        ]
        
        for doc_data in doctors_data:
            user = User(
                username=doc_data['username'],
                email=doc_data['email'],
                first_name=doc_data['first_name'],
                last_name=doc_data['last_name'],
                phone=doc_data['phone'],
                role='doctor'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.flush()
            
            doctor = Doctor(
                user_id=user.id,
                specialization=doc_data['specialization'],
                license_number=doc_data['license'],
                experience_years=doc_data['experience'],
                bio=doc_data['bio'],
                is_available=True
            )
            db.session.add(doctor)
        
        db.session.commit()
        
        # ============================================================================
        # CREATE DOCTOR TIME SLOTS
        # ============================================================================
        print("Creating doctor time slots...")
        doctors = Doctor.query.all()
        
        time_slots = [
            ('Monday', '09:00', '12:00', 5),
            ('Monday', '14:00', '17:00', 5),
            ('Wednesday', '09:00', '12:00', 5),
            ('Wednesday', '14:00', '17:00', 5),
            ('Friday', '10:00', '13:00', 5),
            ('Friday', '15:00', '18:00', 5),
        ]
        
        for doctor in doctors:
            for day, start, end, max_appt in time_slots:
                slot = DoctorTimeSlot(
                    doctor_id=doctor.id,
                    day_of_week=day,
                    start_time=start,
                    end_time=end,
                    max_appointments=max_appt
                )
                db.session.add(slot)
        
        db.session.commit()
        
        # ============================================================================
        # CREATE PATIENTS
        # ============================================================================
        print("Creating patients...")
        patients_data = [
            {
                'username': 'patient1',
                'email': 'john.doe@email.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'phone': '555-1001',
                'dob': datetime(1990, 5, 15).date(),
                'gender': 'Male',
                'address': '123 Main St, City, State',
                'medical_history': 'High blood pressure',
                'allergies': 'Penicillin',
                'emergency': '555-1111'
            },
            {
                'username': 'patient2',
                'email': 'jane.smith@email.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'phone': '555-1002',
                'dob': datetime(1988, 3, 22).date(),
                'gender': 'Female',
                'address': '456 Oak Ave, City, State',
                'medical_history': 'Diabetes Type 2',
                'allergies': 'None',
                'emergency': '555-2222'
            },
            {
                'username': 'patient3',
                'email': 'michael.brown@email.com',
                'first_name': 'Michael',
                'last_name': 'Brown',
                'phone': '555-1003',
                'dob': datetime(1995, 7, 10).date(),
                'gender': 'Male',
                'address': '789 Pine Rd, City, State',
                'medical_history': 'Asthma',
                'allergies': 'Ibuprofen',
                'emergency': '555-3333'
            },
            {
                'username': 'patient4',
                'email': 'patricia.johnson@email.com',
                'first_name': 'Patricia',
                'last_name': 'Johnson',
                'phone': '555-1004',
                'dob': datetime(1992, 11, 8).date(),
                'gender': 'Female',
                'address': '321 Elm St, City, State',
                'medical_history': 'None',
                'allergies': 'Shellfish',
                'emergency': '555-4444'
            },
        ]
        
        for pat_data in patients_data:
            user = User(
                username=pat_data['username'],
                email=pat_data['email'],
                first_name=pat_data['first_name'],
                last_name=pat_data['last_name'],
                phone=pat_data['phone'],
                role='patient'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.flush()
            
            patient = Patient(
                user_id=user.id,
                date_of_birth=pat_data['dob'],
                gender=pat_data['gender'],
                address=pat_data['address'],
                medical_history=pat_data['medical_history'],
                allergies=pat_data['allergies'],
                emergency_contact=pat_data['emergency']
            )
            db.session.add(patient)
        
        db.session.commit()
        
        # ============================================================================
        # CREATE SAMPLE APPOINTMENTS
        # ============================================================================
        print("Creating sample appointments...")
        patients = Patient.query.all()
        doctors = Doctor.query.all()
        
        # Create some appointments for the next week
        for i, patient in enumerate(patients):
            doctor = doctors[i % len(doctors)]
            
            # Appointment 1 - Next Monday
            next_monday = datetime.now().date()
            days_ahead = 0 - next_monday.weekday()  # Monday is 0
            if days_ahead <= 0:
                days_ahead += 7
            appt_date = next_monday + timedelta(days=days_ahead)
            
            appointment1 = Appointment(
                patient_id=patient.id,
                doctor_id=doctor.id,
                appointment_date=appt_date,
                appointment_time='10:00',
                reason='General check-up and consultation',
                status='scheduled'
            )
            db.session.add(appointment1)
            
            # Appointment 2 - Next Wednesday
            appt_date2 = appt_date + timedelta(days=2)
            appointment2 = Appointment(
                patient_id=patient.id,
                doctor_id=doctors[(i + 1) % len(doctors)].id,
                appointment_date=appt_date2,
                appointment_time='14:00',
                reason='Follow-up consultation',
                status='scheduled'
            )
            db.session.add(appointment2)
        
        db.session.commit()
        
        # ============================================================================
        # PRINT SUMMARY
        # ============================================================================
        print("\n" + "="*50)
        print("DATABASE SEEDING COMPLETE!")
        print("="*50)
        print(f"\nCreated Data:")
        print(f"  - Admins: 1")
        print(f"  - Doctors: {Doctor.query.count()}")
        print(f"  - Doctor Time Slots: {DoctorTimeSlot.query.count()}")
        print(f"  - Patients: {Patient.query.count()}")
        print(f"  - Appointments: {Appointment.query.count()}")
        
        print(f"\nTest Credentials:")
        print(f"  Admin:")
        print(f"    Username: admin")
        print(f"    Password: password123")
        print(f"\n  Doctor Examples:")
        print(f"    Username: doctor1, doctor2, doctor3, doctor4")
        print(f"    Password: password123")
        print(f"\n  Patient Examples:")
        print(f"    Username: patient1, patient2, patient3, patient4")
        print(f"    Password: password123")
        print("\n" + "="*50)

if __name__ == '__main__':
    seed_database()
