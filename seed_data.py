from models import User, Patient, Doctor, Appointment, db
from datetime import datetime, date
from werkzeug.security import generate_password_hash

def seed_database():
    """Seed the database with demo data"""
    
    # Create admin user
    admin = User(
        username='admin',
        email='admin@hospital.com',
        role='admin'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create staff user
    staff = User(
        username='staff',
        email='staff@hospital.com',
        role='staff'
    )
    staff.set_password('staff123')
    db.session.add(staff)
    
    # Create doctors
    doctors = [
        Doctor(name='Dr. Sarah Johnson', specialization='Cardiology', contact_phone='555-0101'),
        Doctor(name='Dr. Michael Chen', specialization='Pediatrics', contact_phone='555-0102'),
        Doctor(name='Dr. Emily Rodriguez', specialization='General Medicine', contact_phone='555-0103')
    ]
    
    for doctor in doctors:
        db.session.add(doctor)
    
    # Create patients
    patients = [
        Patient(full_name='John Smith', date_of_birth=date(1985, 3, 15), gender='Male', contact_phone='555-1001'),
        Patient(full_name='Mary Johnson', date_of_birth=date(1992, 7, 22), gender='Female', contact_phone='555-1002'),
        Patient(full_name='Robert Brown', date_of_birth=date(1978, 11, 8), gender='Male', contact_phone='555-1003'),
        Patient(full_name='Lisa Davis', date_of_birth=date(1990, 5, 12), gender='Female', contact_phone='555-1004'),
        Patient(full_name='James Wilson', date_of_birth=date(1965, 9, 30), gender='Male', contact_phone='555-1005')
    ]
    
    for patient in patients:
        db.session.add(patient)
    
    # Commit to get IDs
    db.session.commit()
    
    # Create appointments
    appointments = [
        Appointment(
            patient_id=1, doctor_id=1,
            appointment_datetime=datetime(2024, 1, 15, 10, 0),
            status='scheduled', notes='Regular checkup'
        ),
        Appointment(
            patient_id=2, doctor_id=2,
            appointment_datetime=datetime(2024, 1, 16, 14, 30),
            status='completed', notes='Vaccination'
        ),
        Appointment(
            patient_id=3, doctor_id=3,
            appointment_datetime=datetime(2024, 1, 17, 9, 15),
            status='scheduled', notes='Follow-up consultation'
        ),
        Appointment(
            patient_id=4, doctor_id=1,
            appointment_datetime=datetime(2024, 1, 18, 11, 45),
            status='scheduled', notes='Heart examination'
        ),
        Appointment(
            patient_id=5, doctor_id=2,
            appointment_datetime=datetime(2024, 1, 19, 16, 0),
            status='cancelled', notes='Patient requested reschedule'
        ),
        Appointment(
            patient_id=1, doctor_id=3,
            appointment_datetime=datetime(2024, 1, 20, 13, 30),
            status='scheduled', notes='Blood test results review'
        )
    ]
    
    for appointment in appointments:
        db.session.add(appointment)
    
    db.session.commit()
    print("Database seeded successfully!")
