"""
Add doctors with 2-hour time slots from 9AM to 7PM
Run with: python add_sample_doctors.py
"""

from app import create_app
from app.models import db, User, Doctor, DoctorTimeSlot
from datetime import datetime

app = create_app("development")

with app.app_context():
    sample_doctors = [
        {
            "first_name": "John",
            "last_name": "Smith",
            "email": "john.smith@hospital.com",
            "specialization": "Cardiology",
            "experience_years": 15,
        },
        {
            "first_name": "Sarah",
            "last_name": "Johnson",
            "email": "sarah.johnson@hospital.com",
            "specialization": "Neurology",
            "experience_years": 12,
        },
        {
            "first_name": "Michael",
            "last_name": "Williams",
            "email": "michael.williams@hospital.com",
            "specialization": "Pediatrics",
            "experience_years": 8,
        },
        {
            "first_name": "Emily",
            "last_name": "Brown",
            "email": "emily.brown@hospital.com",
            "specialization": "Orthopedics",
            "experience_years": 10,
        },
        {
            "first_name": "David",
            "last_name": "Davis",
            "email": "david.davis@hospital.com",
            "specialization": "General Medicine",
            "experience_years": 20,
        },
    ]

    # Clear existing
    DoctorTimeSlot.query.delete()
    Doctor.query.delete()
    User.query.filter_by(role="doctor").delete()
    db.session.commit()

    # 2-hour slots from 9 to 7 (5 slots)
    time_slots_2hr = [
        ("09:00", "11:00"),
        ("11:00", "13:00"),
        ("13:00", "15:00"),
        ("15:00", "17:00"),
        ("17:00", "19:00"),
    ]

    for doc_data in sample_doctors:
        user = User(
            username=f"{doc_data['first_name'].lower()}.{doc_data['last_name'].lower()}",
            email=doc_data["email"],
            first_name=doc_data["first_name"],
            last_name=doc_data["last_name"],
            phone="5550100",
            role="doctor",
        )
        user.set_password("doctor123")
        db.session.add(user)
        db.session.flush()

        doctor = Doctor(
            user_id=user.id,
            specialization=doc_data["specialization"],
            license_number=f"L{datetime.now().year}{user.id:04d}",
            experience_years=doc_data["experience_years"],
            is_available=True,
        )
        db.session.add(doctor)
        db.session.flush()

        # Add time slots for Mon-Fri
        for start, end in time_slots_2hr:
            for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
                slot = DoctorTimeSlot(
                    doctor_id=doctor.id,
                    day_of_week=day,
                    start_time=start,
                    end_time=end,
                    max_appointments=3,
                )
                db.session.add(slot)

    db.session.commit()
    print("5 Doctors with 2-hour slots (9-11, 11-13, 13-15, 15-17, 17-19) created!")
