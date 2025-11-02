from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Doctor, db

doctors_bp = Blueprint('doctors', __name__)

@doctors_bp.route('/')
@login_required
def list_doctors():
    doctors = Doctor.query.order_by(Doctor.name).all()
    return render_template('doctors/list.html', doctors=doctors)

@doctors_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_doctor():
    if request.method == 'POST':
        name = request.form['name']
        specialization = request.form.get('specialization')
        contact_phone = request.form.get('contact_phone')
        
        doctor = Doctor(
            name=name,
            specialization=specialization,
            contact_phone=contact_phone
        )
        
        db.session.add(doctor)
        db.session.commit()
        
        flash(f'Doctor {name} added successfully!', 'success')
        return redirect(url_for('doctors.list_doctors'))
    
    return render_template('doctors/add.html')

@doctors_bp.route('/<int:id>')
@login_required
def doctor_detail(id):
    doctor = Doctor.query.get_or_404(id)
    # Get recent appointments for this doctor
    recent_appointments = doctor.appointments[:10]  # Last 10 appointments
    return render_template('doctors/detail.html', doctor=doctor, recent_appointments=recent_appointments)

@doctors_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    
    if request.method == 'POST':
        doctor.name = request.form['name']
        doctor.specialization = request.form.get('specialization')
        doctor.contact_phone = request.form.get('contact_phone')
        
        db.session.commit()
        flash('Doctor updated successfully!', 'success')
        return redirect(url_for('doctors.doctor_detail', id=id))
    
    return render_template('doctors/edit.html', doctor=doctor)

@doctors_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete_doctor(id):
    if not current_user.is_admin():
        flash('Only administrators can delete doctors.', 'error')
        return redirect(url_for('doctors.list_doctors'))
    
    doctor = Doctor.query.get_or_404(id)
    
    # Check if doctor has appointments
    if doctor.appointments:
        flash(f'Cannot delete Dr. {doctor.name} - they have existing appointments.', 'error')
        return redirect(url_for('doctors.list_doctors'))
    
    db.session.delete(doctor)
    db.session.commit()
    
    flash(f'Doctor {doctor.name} deleted successfully!', 'success')
    return redirect(url_for('doctors.list_doctors'))
