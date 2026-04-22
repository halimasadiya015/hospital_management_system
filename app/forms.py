"""
WTForms for the Hospital Management System
Handles form validation and rendering
"""

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    TextAreaField,
    SelectField,
    DateField,
    TimeField,
    IntegerField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    ValidationError,
    Optional,
    NumberRange,
)
from datetime import datetime, timedelta
from app.models import User, Doctor


class RegistrationForm(FlaskForm):
    """
    Registration form for new users (patients)
    """

    first_name = StringField(
        "First Name", validators=[DataRequired(), Length(min=2, max=80)]
    )

    last_name = StringField(
        "Last Name", validators=[DataRequired(), Length(min=2, max=80)]
    )

    username = StringField(
        "Username", validators=[DataRequired(), Length(min=3, max=80)]
    )

    email = StringField("Email", validators=[DataRequired(), Email()])

    phone = StringField(
        "Phone Number", validators=[DataRequired(), Length(min=10, max=20)]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=6, message="Password must be at least 6 characters"),
        ],
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match"),
        ],
    )

    submit = SubmitField("Register")

    def validate_username(self, field):
        """Check if username already exists"""
        if User.query.filter_by(username=field.data).first():
            raise ValidationError(
                "Username already taken. Please choose a different one."
            )

    def validate_email(self, field):
        """Check if email already exists"""
        if User.query.filter_by(email=field.data).first():
            raise ValidationError(
                "Email already registered. Please use a different email."
            )


class LoginForm(FlaskForm):
    """
    Login form for all user roles
    """

    username = StringField("Username", validators=[DataRequired()])

    password = PasswordField("Password", validators=[DataRequired()])

    submit = SubmitField("Login")


class PatientProfileForm(FlaskForm):
    """
    Patient profile/registration update form
    """

    first_name = StringField(
        "First Name", validators=[DataRequired(), Length(min=2, max=80)]
    )

    last_name = StringField(
        "Last Name", validators=[DataRequired(), Length(min=2, max=80)]
    )

    email = StringField("Email", validators=[DataRequired(), Email()])

    phone = StringField("Phone Number", validators=[Length(min=10, max=20)])

    date_of_birth = DateField("Date of Birth", validators=[Optional()])

    gender = SelectField(
        "Gender",
        choices=[
            ("", "Select Gender"),
            ("Male", "Male"),
            ("Female", "Female"),
            ("Other", "Other"),
        ],
        validators=[Optional()],
    )

    address = StringField("Address", validators=[Length(max=255)])

    medical_history = TextAreaField("Medical History", validators=[Length(max=2000)])

    allergies = TextAreaField("Allergies", validators=[Length(max=1000)])

    emergency_contact = StringField(
        "Emergency Contact Number", validators=[Length(min=10, max=20)]
    )

    submit = SubmitField("Update Profile")


class AppointmentBookingForm(FlaskForm):
    """
    Form for patients to book appointments
    """

    doctor_id = SelectField("Select Doctor", coerce=int, validators=[DataRequired()])

    appointment_date = DateField(
        "Appointment Date", validators=[DataRequired()], format="%Y-%m-%d"
    )

    appointment_time = SelectField("Appointment Time", choices=[("", "-- Select Time --")], validators=[DataRequired()])

    reason = TextAreaField(
        "Reason for Appointment", validators=[DataRequired(), Length(min=10, max=500)]
    )

    submit = SubmitField("Book Appointment")

def __init__(self, *args, **kwargs):
        """Initialize form with available doctors"""
        super().__init__(*args, **kwargs)
        doctors = Doctor.query.filter_by(is_available=True).all()
        
        choices = [(0, '-- Select a Doctor --')]
        grouped = {}
        for doctor in doctors:
            spec = doctor.specialization or 'General'
            if spec not in grouped:
                grouped[spec] = []
            grouped[spec].append((doctor.id, f"Dr. {doctor.user.first_name} {doctor.user.last_name}"))
        
        for spec in sorted(grouped.keys()):
            for doc_id, doc_name in grouped[spec]:
                choices.append((doc_id, doc_name))
        
        self.doctor_id.choices = choices
    
    def validate_doctor_id(self, field):
        """Ensure a valid doctor is selected"""
        if field.data == 0:
            raise ValidationError('Please select a doctor.')

    def validate_appointment_date(self, field):
        """
        Validate that appointment date is in the future
        """
        if field.data < datetime.now().date():
            raise ValidationError("Appointment date must be in the future.")

        # Don't allow booking more than 3 months in advance
        max_date = datetime.now().date() + timedelta(days=90)
        if field.data > max_date:
            raise ValidationError(
                "Can only book appointments up to 3 months in advance."
            )


class AppointmentRescheduleForm(FlaskForm):
    """
    Form for patients to reschedule appointments
    """

    appointment_date = DateField(
        "New Appointment Date", validators=[DataRequired()], format="%Y-%m-%d"
    )

    appointment_time = SelectField("New Appointment Time", validators=[DataRequired()])

    reason = TextAreaField(
        "Reason (if changed)", validators=[Optional(), Length(max=500)]
    )

    submit = SubmitField("Reschedule Appointment")

    def validate_appointment_date(self, field):
        """Validate that appointment date is in the future"""
        if field.data < datetime.now().date():
            raise ValidationError("New appointment date must be in the future.")


class DoctorTimeSlotForm(FlaskForm):
    """
    Form for doctors to add their available time slots
    """

    day_of_week = SelectField(
        "Day of Week",
        choices=[
            ("Monday", "Monday"),
            ("Tuesday", "Tuesday"),
            ("Wednesday", "Wednesday"),
            ("Thursday", "Thursday"),
            ("Friday", "Friday"),
            ("Saturday", "Saturday"),
            ("Sunday", "Sunday"),
        ],
        validators=[DataRequired()],
    )

    start_time = StringField(
        "Start Time (HH:MM)", validators=[DataRequired(), Length(min=5, max=5)]
    )

    end_time = StringField(
        "End Time (HH:MM)", validators=[DataRequired(), Length(min=5, max=5)]
    )

    max_appointments = IntegerField(
        "Max Appointments per Slot",
        validators=[DataRequired(), NumberRange(min=1, max=20)],
        default=5,
    )

    submit = SubmitField("Add Time Slot")

    def validate_start_time(self, field):
        """Validate start time format"""
        try:
            datetime.strptime(field.data, "%H:%M")
        except ValueError:
            raise ValidationError("Start time must be in HH:MM format (e.g., 09:00)")

    def validate_end_time(self, field):
        """Validate end time format and logic"""
        try:
            datetime.strptime(field.data, "%H:%M")
        except ValueError:
            raise ValidationError("End time must be in HH:MM format (e.g., 17:00)")

        # Validate end time is after start time
        if self.start_time.data and self.end_time.data:
            start = datetime.strptime(self.start_time.data, "%H:%M")
            end = datetime.strptime(self.end_time.data, "%H:%M")
            if end <= start:
                raise ValidationError("End time must be after start time.")


class DoctorProfileForm(FlaskForm):
    """
    Form for doctors to manage their profile
    """

    first_name = StringField(
        "First Name", validators=[DataRequired(), Length(min=2, max=80)]
    )

    last_name = StringField(
        "Last Name", validators=[DataRequired(), Length(min=2, max=80)]
    )

    email = StringField("Email", validators=[DataRequired(), Email()])

    phone = StringField("Phone Number", validators=[Length(min=10, max=20)])

    specialization = StringField(
        "Specialization", validators=[DataRequired(), Length(min=3, max=100)]
    )

    license_number = StringField(
        "License Number", validators=[DataRequired(), Length(min=5, max=50)]
    )

    experience_years = IntegerField(
        "Years of Experience", validators=[DataRequired(), NumberRange(min=0, max=70)]
    )

    bio = TextAreaField("Professional Bio", validators=[Optional(), Length(max=1000)])

    submit = SubmitField("Update Profile")


class AppointmentNoteForm(FlaskForm):
    """
    Form for doctors to add notes to appointments
    """

    notes = TextAreaField(
        "Appointment Notes", validators=[DataRequired(), Length(min=5, max=2000)]
    )

    submit = SubmitField("Save Notes")


class ChangePasswordForm(FlaskForm):
    """
    Form for users to change their password
    """

    current_password = PasswordField("Current Password", validators=[DataRequired()])

    new_password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=6, message="Password must be at least 6 characters"),
        ],
    )

    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo("new_password", message="Passwords must match"),
        ],
    )

    submit = SubmitField("Change Password")
