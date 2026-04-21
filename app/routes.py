"""
Flask routes and blueprints for the Hospital Management System
Handles all endpoint logic for authentication, appointments, and dashboards
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime, timedelta
from app.models import db, User, Patient, Doctor, DoctorTimeSlot, Appointment, Notification
from app.forms import (
    RegistrationForm, LoginForm, PatientProfileForm, 
    AppointmentBookingForm, AppointmentRescheduleForm,
    DoctorTimeSlotForm, DoctorProfileForm, AppointmentNoteForm,
    ChangePasswordForm
)

# ============================================================================
# BLUEPRINTS DEFINITION
# ============================================================================

main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
patient_bp = Blueprint('patient', __name__, url_prefix='/patient')
doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# ============================================================================
# MAIN ROUTES
# ============================================================================

@main_bp.route('/')
def index():
    """Home page - redirect based on user role"""
    if current_user.is_authenticated:
        if current_user.role == 'patient':
            return redirect(url_for('patient.dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
    return render_template('index.html')

@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page"""
    if request.method == 'POST':
        flash('Thank you for your message. We will contact you soon!', 'success')
        return redirect(url_for('main.index'))
    return render_template('contact.html')

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    User registration route
    Allows new patients to create accounts
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            # Create user account
            user = User(
                username=form.username.data,
                email=form.email.data,
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                phone=form.phone.data,
                role='patient'
            )
            user.set_password(form.password.data)
            
            db.session.add(user)
            db.session.flush()  # Get user ID without committing
            
            # Create patient profile
            patient = Patient(user_id=user.id)
            db.session.add(patient)
            db.session.commit()
            
            flash(f'Account created successfully! You can now login.', 'success')
            return redirect(url_for('auth.login'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating account: {str(e)}', 'danger')
    
    return render_template('register.html', form=form)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login route
    Authenticates users and creates sessions
    """
    if current_user.is_authenticated:
        if current_user.role == 'patient':
            return redirect(url_for('patient.dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Your account has been deactivated. Contact admin for more info.', 'warning')
                return redirect(url_for('auth.login'))
            
            login_user(user, remember=True)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.index'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('logn.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """
    User logout route
    Destroys session and logs out user
    """
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """
    Change password route
    Allows users to update their password
    """
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('Current password is incorrect.', 'danger')
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('Password changed successfully!', 'success')
            return redirect(url_for('main.index'))
    
    return render_template('change_password.html', form=form)

# ============================================================================
# PATIENT ROUTES
# ============================================================================

@patient_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Patient dashboard
    Displays upcoming appointments and quick actions
    """
    if current_user.role != 'patient':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    # Get upcoming appointments (not cancelled)
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date >= datetime.now().date(),
        Appointment.status != 'cancelled'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    # Get past appointments
    past_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date < datetime.now().date()
    ).order_by(Appointment.appointment_date.desc()).limit(5).all()
    
    # Get unread notifications
    notifications = Notification.query.filter_by(
        user_id=current_user.id,
        is_sent=False
    ).order_by(Notification.created_at.desc()).limit(5).all()
    
    return render_template('dashboard/patient_dashboard.html', 
                         patient=patient,
                         upcoming_appointments=upcoming_appointments,
                         past_appointments=past_appointments,
                         notifications=notifications)

@patient_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """
    Patient profile management
    Allows patients to view and update their information
    """
    if current_user.role != 'patient':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = PatientProfileForm()
    
    if form.validate_on_submit():
        try:
            current_user.first_name = form.first_name.data
            current_user.last_name = form.last_name.data
            current_user.email = form.email.data
            current_user.phone = form.phone.data
            
            patient.date_of_birth = form.date_of_birth.data
            patient.gender = form.gender.data
            patient.address = form.address.data
            patient.medical_history = form.medical_history.data
            patient.allergies = form.allergies.data
            patient.emergency_contact = form.emergency_contact.data
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('patient.profile'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
    
    elif request.method == 'GET':
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
        form.date_of_birth.data = patient.date_of_birth
        form.gender.data = patient.gender
        form.address.data = patient.address
        form.medical_history.data = patient.medical_history
        form.allergies.data = patient.allergies
        form.emergency_contact.data = patient.emergency_contact
    
    return render_template('patient/profile.html', form=form, patient=patient)

@patient_bp.route('/appointments')
@login_required
def view_appointments():
    """
    View all patient appointments
    """
    if current_user.role != 'patient':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    # Get all appointments sorted by date
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(
        Appointment.appointment_date.desc(),
        Appointment.appointment_time.desc()
    ).all()
    
    return render_template('appointments/view.html', appointments=appointments)

@patient_bp.route('/book-appointment', methods=['GET', 'POST'])
@login_required
def book_appointment():
    """
    Book a new appointment
    Patients select doctor, date, and time
    """
    if current_user.role != 'patient':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = AppointmentBookingForm()
    
    if form.validate_on_submit():
        try:
            # Parse appointment time from form
            appointment_time = form.appointment_time.data
            
            # Check if slot is already booked
            existing = Appointment.query.filter_by(
                doctor_id=form.doctor_id.data,
                appointment_date=form.appointment_date.data,
                appointment_time=appointment_time,
                status='scheduled'
            ).first()
            
            if existing:
                flash('This time slot is already booked. Please choose another time.', 'warning')
            else:
                # Create appointment
                appointment = Appointment(
                    patient_id=patient.id,
                    doctor_id=form.doctor_id.data,
                    appointment_date=form.appointment_date.data,
                    appointment_time=appointment_time,
                    reason=form.reason.data,
                    status='scheduled'
                )
                
                db.session.add(appointment)
                db.session.commit()
                
                # Create notification
                doctor = Doctor.query.get(form.doctor_id.data)
                notification = Notification(
                    user_id=current_user.id,
                    appointment_id=appointment.id,
                    notification_type='confirmation',
                    subject='Appointment Booked Successfully',
                    message=f'Your appointment with Dr. {doctor.user.first_name} {doctor.user.last_name} has been confirmed for {appointment.appointment_date} at {appointment.appointment_time}.',
                    is_sent=True,
                    sent_at=datetime.utcnow()
                )
                
                db.session.add(notification)
                db.session.commit()
                
                flash('Appointment booked successfully!', 'success')
                return redirect(url_for('patient.view_appointments'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error booking appointment: {str(e)}', 'danger')
    
    return render_template('appointments/books.html', form=form)

@patient_bp.route('/appointment/<int:appointment_id>/reschedule', methods=['GET', 'POST'])
@login_required
def reschedule_appointment(appointment_id):
    """
    Reschedule an existing appointment
    """
    if current_user.role != 'patient':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    # Verify ownership
    if appointment.patient_id != patient.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    # Check if appointment is already past or cancelled
    if appointment.appointment_date < datetime.now().date():
        flash('Cannot reschedule past appointments.', 'danger')
        return redirect(url_for('patient.view_appointments'))
    
    if appointment.status == 'cancelled':
        flash('Cannot reschedule cancelled appointments.', 'danger')
        return redirect(url_for('patient.view_appointments'))
    
    form = AppointmentRescheduleForm()
    if form.validate_on_submit():
        try:
            # Check if new slot is available
            existing = Appointment.query.filter_by(
                doctor_id=appointment.doctor_id,
                appointment_date=form.appointment_date.data,
                appointment_time=form.appointment_time.data,
                status='scheduled'
            ).first()
            
            if existing:
                flash('Selected time slot is already booked.', 'warning')
            else:
                appointment.appointment_date = form.appointment_date.data
                appointment.appointment_time = form.appointment_time.data
                if form.reason.data:
                    appointment.reason = form.reason.data
                appointment.status = 'scheduled'
                
                db.session.commit()
                flash('Appointment rescheduled successfully!', 'success')
                return redirect(url_for('patient.view_appointments'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error rescheduling appointment: {str(e)}', 'danger')
    
    elif request.method == 'GET':
        form.appointment_date.data = appointment.appointment_date
        form.reason.data = appointment.reason
    
    return render_template('appointments/edit.html', form=form, appointment=appointment)

@patient_bp.route('/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    """
    Cancel an appointment
    """
    if current_user.role != 'patient':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    # Verify ownership
    if appointment.patient_id != patient.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        appointment.status = 'cancelled'
        db.session.commit()
        
        # Create cancellation notification
        notification = Notification(
            user_id=current_user.id,
            appointment_id=appointment.id,
            notification_type='cancellation',
            subject='Appointment Cancelled',
            message=f'Your appointment scheduled for {appointment.appointment_date} at {appointment.appointment_time} has been cancelled.',
            is_sent=True,
            sent_at=datetime.utcnow()
        )
        db.session.add(notification)
        db.session.commit()
        
        flash('Appointment cancelled successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error cancelling appointment: {str(e)}', 'danger')
    
    return redirect(url_for('patient.view_appointments'))

@patient_bp.route('/api/available-times')
@login_required
def get_available_times():
    """
    API endpoint to get available time slots for a doctor on a specific date
    Used by JavaScript for dynamic dropdown
    """
    doctor_id = request.args.get('doctor_id', type=int)
    appointment_date = request.args.get('date')
    
    if not doctor_id or not appointment_date:
        return jsonify({'error': 'Missing parameters'}), 400
    
    try:
        appointment_date = datetime.strptime(appointment_date, '%Y-%m-%d').date()
        day_of_week = appointment_date.strftime('%A')
        
        # Get doctor's available time slots for this day
        slots = DoctorTimeSlot.query.filter_by(
            doctor_id=doctor_id,
            day_of_week=day_of_week
        ).all()
        
        available_times = []
        for slot in slots:
            # Count existing appointments in this slot
            booked_count = Appointment.query.filter_by(
                doctor_id=doctor_id,
                appointment_date=appointment_date,
                appointment_time=slot.start_time,
                status='scheduled'
            ).count()
            
            if booked_count < slot.max_appointments:
                available_times.append(slot.start_time)
        
        return jsonify({'times': available_times})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============================================================================
# DOCTOR ROUTES
# ============================================================================

@doctor_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Doctor dashboard
    Shows schedule and patient appointments
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    # Get today's appointments
    today_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date == datetime.now().date(),
        Appointment.status != 'cancelled'
    ).order_by(Appointment.appointment_time).all()
    
    # Get upcoming appointments (next 7 days)
    next_week = datetime.now().date() + timedelta(days=7)
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date > datetime.now().date(),
        Appointment.appointment_date <= next_week,
        Appointment.status != 'cancelled'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    # Get time slots
    time_slots = DoctorTimeSlot.query.filter_by(doctor_id=doctor.id).all()
    
    return render_template('dashboard/doctor_dashboard.html',
                         doctor=doctor,
                         today_appointments=today_appointments,
                         upcoming_appointments=upcoming_appointments,
                         time_slots=time_slots)

@doctor_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """
    Doctor profile management
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    form = DoctorProfileForm()
    
    if form.validate_on_submit():
        try:
            current_user.first_name = form.first_name.data
            current_user.last_name = form.last_name.data
            current_user.email = form.email.data
            current_user.phone = form.phone.data
            
            doctor.specialization = form.specialization.data
            doctor.license_number = form.license_number.data
            doctor.experience_years = form.experience_years.data
            doctor.bio = form.bio.data
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('doctor.profile'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
    
    elif request.method == 'GET':
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
        form.specialization.data = doctor.specialization
        form.license_number.data = doctor.license_number
        form.experience_years.data = doctor.experience_years
        form.bio.data = doctor.bio
    
    return render_template('doctor/profile.html', form=form, doctor=doctor)

@doctor_bp.route('/schedule')
@login_required
def schedule():
    """
    View doctor's full schedule
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    # Get next 30 days of appointments
    start_date = datetime.now().date()
    end_date = start_date + timedelta(days=30)
    
    appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date >= start_date,
        Appointment.appointment_date <= end_date,
        Appointment.status != 'cancelled'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    return render_template('doctor/schedule.html', appointments=appointments)

@doctor_bp.route('/time-slots', methods=['GET', 'POST'])
@login_required
def manage_time_slots():
    """
    Manage available time slots
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    form = DoctorTimeSlotForm()
    
    if form.validate_on_submit():
        try:
            # Check for duplicate slots
            existing = DoctorTimeSlot.query.filter_by(
                doctor_id=doctor.id,
                day_of_week=form.day_of_week.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data
            ).first()
            
            if existing:
                flash('This time slot already exists.', 'warning')
            else:
                time_slot = DoctorTimeSlot(
                    doctor_id=doctor.id,
                    day_of_week=form.day_of_week.data,
                    start_time=form.start_time.data,
                    end_time=form.end_time.data,
                    max_appointments=form.max_appointments.data
                )
                
                db.session.add(time_slot)
                db.session.commit()
                flash('Time slot added successfully!', 'success')
                return redirect(url_for('doctor.manage_time_slots'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding time slot: {str(e)}', 'danger')
    
    time_slots = DoctorTimeSlot.query.filter_by(doctor_id=doctor.id).all()
    
    return render_template('doctor/time_slots.html', form=form, time_slots=time_slots)

@doctor_bp.route('/time-slot/<int:slot_id>/delete', methods=['POST'])
@login_required
def delete_time_slot(slot_id):
    """
    Delete a time slot
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    time_slot = DoctorTimeSlot.query.get_or_404(slot_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if time_slot.doctor_id != doctor.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        db.session.delete(time_slot)
        db.session.commit()
        flash('Time slot deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting time slot: {str(e)}', 'danger')
    
    return redirect(url_for('doctor.manage_time_slots'))

@doctor_bp.route('/appointment/<int:appointment_id>')
@login_required
def view_appointment(appointment_id):
    """
    View appointment details
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('doctor/appointment_detail.html', appointment=appointment)

@doctor_bp.route('/appointment/<int:appointment_id>/add-notes', methods=['GET', 'POST'])
@login_required
def add_appointment_notes(appointment_id):
    """
    Add notes to an appointment after consultation
    """
    if current_user.role != 'doctor':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    form = AppointmentNoteForm()
    if form.validate_on_submit():
        try:
            appointment.notes = form.notes.data
            appointment.status = 'completed'
            db.session.commit()
            flash('Notes added successfully!', 'success')
            return redirect(url_for('doctor.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding notes: {str(e)}', 'danger')
    
    elif request.method == 'GET' and appointment.notes:
        form.notes.data = appointment.notes
    
    return render_template('doctor/add_notes.html', form=form, appointment=appointment)

# ============================================================================
# ADMIN ROUTES
# ============================================================================

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Admin dashboard
    Shows system overview and statistics
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    # System statistics
    total_users = User.query.count()
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_appointments = Appointment.query.count()
    
    # Today's appointments
    today_appointments = Appointment.query.filter(
        Appointment.appointment_date == datetime.now().date(),
        Appointment.status != 'cancelled'
    ).count()
    
    # Pending appointments (scheduled)
    pending_appointments = Appointment.query.filter_by(status='scheduled').count()
    
    return render_template('dashboard/admin_dashboard.html',
                         total_users=total_users,
                         total_patients=total_patients,
                         total_doctors=total_doctors,
                         total_appointments=total_appointments,
                         today_appointments=today_appointments,
                         pending_appointments=pending_appointments)

@admin_bp.route('/users')
@login_required
def manage_users():
    """
    Manage all users (patients and doctors)
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=20)
    
    return render_template('admin/users.html', users=users)

@admin_bp.route('/user/<int:user_id>/toggle-status', methods=['POST'])
@login_required
def toggle_user_status(user_id):
    """
    Activate/deactivate a user account
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('Cannot deactivate your own account.', 'warning')
    else:
        try:
            user.is_active = not user.is_active
            db.session.commit()
            status = 'activated' if user.is_active else 'deactivated'
            flash(f'User {status} successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating user: {str(e)}', 'danger')
    
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/doctors')
@login_required
def manage_doctors():
    """
    Manage doctors
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    doctors = Doctor.query.paginate(page=page, per_page=20)
    
    return render_template('admin/doctors.html', doctors=doctors)

@admin_bp.route('/doctor/create', methods=['GET', 'POST'])
@login_required
def create_doctor():
    """
    Create a new doctor account (admin only)
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        try:
            # Validate input
            required_fields = ['first_name', 'last_name', 'email', 'username', 'phone', 
                             'specialization', 'license_number', 'experience_years']
            
            for field in required_fields:
                if not request.form.get(field):
                    flash(f'{field} is required.', 'danger')
                    return redirect(url_for('admin.create_doctor'))
            
            # Check if user exists
            if User.query.filter_by(username=request.form.get('username')).first():
                flash('Username already exists.', 'danger')
                return redirect(url_for('admin.create_doctor'))
            
            if User.query.filter_by(email=request.form.get('email')).first():
                flash('Email already exists.', 'danger')
                return redirect(url_for('admin.create_doctor'))
            
            # Create user
            user = User(
                username=request.form.get('username'),
                email=request.form.get('email'),
                first_name=request.form.get('first_name'),
                last_name=request.form.get('last_name'),
                phone=request.form.get('phone'),
                role='doctor'
            )
            user.set_password('temppassword123')  # Temporary password
            
            db.session.add(user)
            db.session.flush()
            
            # Create doctor profile
            doctor = Doctor(
                user_id=user.id,
                specialization=request.form.get('specialization'),
                license_number=request.form.get('license_number'),
                experience_years=int(request.form.get('experience_years')),
                is_available=True
            )
            
            db.session.add(doctor)
            db.session.commit()
            
            flash('Doctor account created successfully! Temporary password: temppassword123', 'success')
            return redirect(url_for('admin.manage_doctors'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating doctor: {str(e)}', 'danger')
    
    return render_template('admin/create_doctor.html')

@admin_bp.route('/appointments')
@login_required
def manage_appointments():
    """
    View and manage all appointments
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = Appointment.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    appointments = query.order_by(Appointment.appointment_date.desc()).paginate(page=page, per_page=20)
    
    return render_template('admin/appointments.html', appointments=appointments, status_filter=status_filter)

@admin_bp.route('/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    """
    Admin can cancel any appointment
    """
    if current_user.role != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('main.index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    
    try:
        appointment.status = 'cancelled'
        db.session.commit()
        flash('Appointment cancelled successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error cancelling appointment: {str(e)}', 'danger')
    
    return redirect(url_for('admin.manage_appointments'))
