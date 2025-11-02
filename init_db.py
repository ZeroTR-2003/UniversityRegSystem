"""Database initialization script"""
from app import app, db
from models import User, Patient, Doctor, Appointment, MedicalRecord

def init_database():
    """Initialize the database with all tables"""
    with app.app_context():
        # Drop all tables (use with caution in production)
        db.drop_all()
        
        # Create all tables
        db.create_all()
        
        print("Database initialized successfully!")
        print("Tables created:")
        print("- users")
        print("- patient") 
        print("- doctor")
        print("- appointment")
        print("- medical_record")

if __name__ == '__main__':
    init_database()
