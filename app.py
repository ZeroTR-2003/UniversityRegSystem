from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, current_user
from werkzeug.security import generate_password_hash
import os
from datetime import datetime
import argparse

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
# Prefer DATABASE_URL environment variable; otherwise use the instance DB with an absolute path
from pathlib import Path
default_db = os.environ.get('DATABASE_URL')
if not default_db:
    instance_dir = Path(__file__).resolve().parent.joinpath('instance')
    instance_dir.mkdir(parents=True, exist_ok=True)
    instance_db_path = instance_dir.joinpath('hospital.db').resolve()
    # Use POSIX path in the sqlite URI so SQLAlchemy on Windows can open it
    default_db = f"sqlite:///{instance_db_path.as_posix()}"
app.config['SQLALCHEMY_DATABASE_URI'] = default_db
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'


# Initialize extensions
from models import db
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'

from models import User, Patient, Doctor, Appointment, MedicalRecord

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Import and register blueprints
from blueprints.auth import auth_bp
from blueprints.patients import patients_bp
from blueprints.doctors import doctors_bp
from blueprints.appointments import appointments_bp

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(patients_bp, url_prefix='/patients')
app.register_blueprint(doctors_bp, url_prefix='/doctors')
app.register_blueprint(appointments_bp, url_prefix='/appointments')

@app.route('/')
@login_required
def dashboard():
    """Main dashboard showing overview statistics"""
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_appointments = Appointment.query.count()
    recent_appointments = Appointment.query.order_by(Appointment.appointment_datetime.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                         total_patients=total_patients,
                         total_doctors=total_doctors,
                         total_appointments=total_appointments,
                         recent_appointments=recent_appointments)

@app.route('/uploads/<path:filename>')
@login_required
def uploaded_file(filename):
    """Serve uploaded files with login protection"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/public/<path:filename>')
def public_file(filename):
    """Serve files placed in the project's public/ folder (no auth). Useful for backgrounds/assets the admin may add."""
    return send_from_directory('public', filename)

@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('errors/500.html'), 500

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', action='store_true', help='Seed the database with demo data')
    args = parser.parse_args()
    
    with app.app_context():
        # Diagnostic: print DB URI and check file
        try:
            print('SQLALCHEMY_DATABASE_URI =', app.config['SQLALCHEMY_DATABASE_URI'])
            # If using sqlite, check file existence
            if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///'):
                db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
                print('Resolved sqlite DB path:', db_path)
                from pathlib import Path
                p = Path(db_path)
                print('Exists:', p.exists(), 'Absolute:', p.resolve())
        except Exception as e:
            print('DB diagnostic error:', e)

        # Create tables
        try:
            db.create_all()
        except Exception as e:
            print('Warning: could not create_all() on DB:', e)
        
        # Create upload directory
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        if args.seed:
            from seed_data import seed_database
            seed_database()
            print("Database seeded with demo data!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
