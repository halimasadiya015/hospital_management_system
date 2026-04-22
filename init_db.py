"""
Initialize database with admin user
Run with: python init_db.py
"""

from app import create_app
from app.models import db, User, Doctor, DoctorTimeSlot

app = create_app("development")

with app.app_context():
    # Create all tables
    db.create_all()
    print("Database tables created.")

    # Check if admin exists
    admin = User.query.filter_by(username="admin").first()
    if not admin:
        admin = User(
            username="admin",
            email="admin@hospital.com",
            first_name="System",
            last_name="Administrator",
            phone="1234567890",
            role="admin",
        )
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: admin / admin123")
    else:
        print("Admin user already exists.")

    # Check if there are doctors
    doctors = Doctor.query.all()
    if not doctors:
        print("\nNo doctors found. Please create doctors via admin panel.")
    else:
        print(f"\nFound {len(doctors)} doctor(s).")
        for doc in doctors:
            print(
                f"  - Dr. {doc.user.first_name} {doc.user.last_name} ({doc.specialization})"
            )

    print("\nInitialization complete!")
