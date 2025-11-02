from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, make_response
from flask_login import login_required, current_user
from models import Appointment, Patient, Doctor, db
from datetime import datetime
import csv
import io

appointments_bp = Blueprint('appointments', __name__)

@appointments_bp.route('/')
@login_required
def list_appointments():
    doctor_filter = request.args.get('doctor_id', type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    status_filter = request.args.get('status')
    
    query = Appointment.query
    
    if doctor_filter:
        query = query.filter(Appointment.doctor_id == doctor_filter)
    
    if date_from:
        date_from_obj = datetime.strptime(date_from, '%Y-%m-%d')
        query = query.filter(Appointment.appointment_datetime >= date_from_obj)
    
    if date_to:
        date_to_obj = datetime.strptime(date_to, '%Y-%m-%d')
        query = query.filter(Appointment.appointment_datetime <= date_to_obj)
    
    if status_filter:
        query = query.filter(Appointment.status == status_filter)
    
    appointments = query.order_by(Appointment.appointment_datetime.desc()).all()
    doctors = Doctor.query.all()
    
    return render_template('appointments/list.html', 
                         appointments=appointments, 
                         doctors=doctors,
                         selected_doctor=doctor_filter,
                         date_from=date_from,
                         date_to=date_to,
                         status_filter=status_filter)

@appointments_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_appointment():
    # Only administrators can add appointments
    if not current_user.is_admin():
        flash('Only administrators can schedule appointments.', 'error')
        return redirect(url_for('appointments.list_appointments'))

    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_id = request.form['doctor_id']
        appointment_date = request.form['appointment_date']
        appointment_time = request.form['appointment_time']
        status = request.form.get('status', 'scheduled')
        notes = request.form.get('notes')
        
        # Combine date and time
        appointment_datetime = datetime.strptime(f"{appointment_date} {appointment_time}", '%Y-%m-%d %H:%M')
        
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_datetime=appointment_datetime,
            status=status,
            notes=notes
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        flash('Appointment scheduled successfully!', 'success')
        return redirect(url_for('appointments.list_appointments'))
    
    # Pre-select doctor if provided in query params
    selected_doctor_id = request.args.get('doctor_id', type=int)
    selected_patient_id = request.args.get('patient_id', type=int)
    
    patients = Patient.query.order_by(Patient.full_name).all()
    doctors = Doctor.query.order_by(Doctor.name).all()
    return render_template('appointments/add.html', 
                         patients=patients, 
                         doctors=doctors,
                         selected_doctor_id=selected_doctor_id,
                         selected_patient_id=selected_patient_id)

@appointments_bp.route('/<int:id>')
@login_required
def appointment_detail(id):
    appointment = Appointment.query.get_or_404(id)
    return render_template('appointments/detail.html', appointment=appointment)

@appointments_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_appointment(id):
    appointment = Appointment.query.get_or_404(id)
    # Only administrators can edit appointment details
    if not current_user.is_admin():
        flash('Only administrators can edit appointments.', 'error')
        return redirect(url_for('appointments.appointment_detail', id=id))
    
    if request.method == 'POST':
        appointment.patient_id = request.form['patient_id']
        appointment.doctor_id = request.form['doctor_id']
        appointment_date = request.form['appointment_date']
        appointment_time = request.form['appointment_time']
        appointment.status = request.form.get('status', 'scheduled')
        appointment.notes = request.form.get('notes')
        
        # Combine date and time
        appointment.appointment_datetime = datetime.strptime(f"{appointment_date} {appointment_time}", '%Y-%m-%d %H:%M')
        
        db.session.commit()
        flash('Appointment updated successfully!', 'success')
        return redirect(url_for('appointments.appointment_detail', id=id))
    
    patients = Patient.query.order_by(Patient.full_name).all()
    doctors = Doctor.query.order_by(Doctor.name).all()
    return render_template('appointments/edit.html', 
                         appointment=appointment,
                         patients=patients, 
                         doctors=doctors)

@appointments_bp.route('/<int:id>/update_status', methods=['POST'])
@login_required
def update_status(id):
    appointment = Appointment.query.get_or_404(id)
    new_status = request.form['status']
    # Allow doctors (assigned) or admins to update status
    if not (current_user.is_admin() or (current_user.role == 'doctor' and current_user.id == appointment.doctor_id)):
        flash('Only the assigned doctor or an administrator can change appointment status.', 'error')
        return redirect(url_for('appointments.appointment_detail', id=id))

    if new_status in ['scheduled', 'completed', 'cancelled']:
        appointment.status = new_status
        db.session.commit()
        flash(f'Appointment status updated to {new_status}!', 'success')
    else:
        flash('Invalid status!', 'error')
    
    return redirect(url_for('appointments.appointment_detail', id=id))

@appointments_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete_appointment(id):
    if not current_user.is_admin():
        flash('Only administrators can delete appointments.', 'error')
        return redirect(url_for('appointments.list_appointments'))
    
    appointment = Appointment.query.get_or_404(id)
    db.session.delete(appointment)
    db.session.commit()
    
    flash('Appointment deleted successfully!', 'success')
    return redirect(url_for('appointments.list_appointments'))

@appointments_bp.route('/calendar')
@login_required
def calendar():
    return render_template('appointments/calendar.html')

@appointments_bp.route('/api/appointments')
@login_required
def api_appointments():
    appointments = Appointment.query.all()
    events = []
    
    for appointment in appointments:
        # Color code by status
        color = '#28a745' if appointment.status == 'completed' else '#007bff' if appointment.status == 'scheduled' else '#6c757d'
        
        events.append({
            'id': appointment.id,
            'title': f"{appointment.patient.full_name} - {appointment.doctor.name}",
            'start': appointment.appointment_datetime.isoformat(),
            'url': url_for('appointments.appointment_detail', id=appointment.id),
            'backgroundColor': color,
            'borderColor': color
        })
    
    return jsonify(events)

@appointments_bp.route('/export.csv')
@login_required
def export_csv():
    appointments = Appointment.query.order_by(Appointment.appointment_datetime).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['id', 'appointment_datetime', 'patient_name', 'doctor_name', 'status', 'notes'])
    
    # Write data
    for appointment in appointments:
        writer.writerow([
            appointment.id,
            appointment.appointment_datetime.strftime('%Y-%m-%d %H:%M'),
            appointment.patient.full_name,
            appointment.doctor.name,
            appointment.status,
            appointment.notes or ''
        ])
    
    output.seek(0)
    
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=appointments.csv'
    
    return response
