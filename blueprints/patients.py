from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory
from flask_login import login_required, current_user
from models import Patient, MedicalRecord, db
from werkzeug.utils import secure_filename
from datetime import datetime
import os

patients_bp = Blueprint('patients', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@patients_bp.route('/')
@login_required
def list_patients():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Patient.query
    if search:
        query = query.filter(Patient.full_name.contains(search))
    
    patients = query.paginate(page=page, per_page=20, error_out=False)
    return render_template('patients/list.html', patients=patients, search=search)

@patients_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_patient():
    if request.method == 'POST':
        full_name = request.form['full_name']
        date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date()
        gender = request.form.get('gender')
        contact_phone = request.form.get('contact_phone')
        notes = request.form.get('notes')
        
        patient = Patient(
            full_name=full_name,
            date_of_birth=date_of_birth,
            gender=gender,
            contact_phone=contact_phone,
            notes=notes
        )
        
        db.session.add(patient)
        db.session.commit()
        
        flash(f'Patient {full_name} added successfully!', 'success')
        return redirect(url_for('patients.list_patients'))
    
    return render_template('patients/add.html')

@patients_bp.route('/<int:id>/profile')
@login_required
def patient_profile(id):
    patient = Patient.query.get_or_404(id)
    return render_template('patients/profile.html', patient=patient)

@patients_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_patient(id):
    patient = Patient.query.get_or_404(id)
    
    if request.method == 'POST':
        patient.full_name = request.form['full_name']
        patient.date_of_birth = datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date()
        patient.gender = request.form.get('gender')
        patient.contact_phone = request.form.get('contact_phone')
        patient.notes = request.form.get('notes')
        
        db.session.commit()
        flash('Patient updated successfully!', 'success')
        return redirect(url_for('patients.patient_profile', id=id))
    
    return render_template('patients/edit.html', patient=patient)

@patients_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete_patient(id):
    if not current_user.is_admin():
        flash('Only administrators can delete patients.', 'error')
        return redirect(url_for('patients.list_patients'))
    
    patient = Patient.query.get_or_404(id)
    
    # Delete associated medical record files
    for record in patient.medical_records:
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], record.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
    
    db.session.delete(patient)
    db.session.commit()
    
    flash(f'Patient {patient.full_name} deleted successfully!', 'success')
    return redirect(url_for('patients.list_patients'))

@patients_bp.route('/<int:id>/upload', methods=['POST'])
@login_required
def upload_medical_record(id):
    patient = Patient.query.get_or_404(id)
    
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('patients.patient_profile', id=id))
    
    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('patients.patient_profile', id=id))
    
    if file and allowed_file(file.filename):
        # Create patient-specific directory
        patient_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], f'patient_{id}')
        os.makedirs(patient_dir, exist_ok=True)
        
        # Generate secure filename
        original_filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{original_filename}"
        file_path = os.path.join(patient_dir, filename)
        
        # Save file
        file.save(file_path)
        
        # Save record to database
        medical_record = MedicalRecord(
            patient_id=id,
            filename=os.path.join(f'patient_{id}', filename),
            original_filename=original_filename,
            uploaded_by=current_user.id
        )
        
        db.session.add(medical_record)
        db.session.commit()
        
        flash('Medical record uploaded successfully!', 'success')
    else:
        flash('Invalid file type. Only PDF, JPG, JPEG, and PNG files are allowed.', 'error')
    
    return redirect(url_for('patients.patient_profile', id=id))

@patients_bp.route('/records/<int:record_id>/download')
@login_required
def download_medical_record(record_id):
    record = MedicalRecord.query.get_or_404(record_id)
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], record.filename)
    
    if not os.path.exists(file_path):
        flash('File not found', 'error')
        return redirect(url_for('patients.patient_profile', id=record.patient_id))
    
    return send_from_directory(
        os.path.dirname(file_path),
        os.path.basename(file_path),
        as_attachment=True,
        download_name=record.original_filename
    )

@patients_bp.route('/records/<int:record_id>/delete', methods=['POST'])
@login_required
def delete_medical_record(record_id):
    if not current_user.is_admin():
        flash('Only administrators can delete medical records.', 'error')
        return redirect(request.referrer or url_for('patients.list_patients'))
    
    record = MedicalRecord.query.get_or_404(record_id)
    patient_id = record.patient_id
    
    # Delete file from filesystem
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], record.filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Delete record from database
    db.session.delete(record)
    db.session.commit()
    
    flash('Medical record deleted successfully!', 'success')
    return redirect(url_for('patients.patient_profile', id=patient_id))
