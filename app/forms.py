"""WTForms definitions with strict input validation and CSRF protection."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    IntegerField,
    PasswordField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app.security import is_safe_http_url


class LoginForm(FlaskForm):
    """Administrator sign-in form."""

    username = StringField(
        "Username",
        validators=[DataRequired(message="Username is required."), Length(min=3, max=64)],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required."), Length(min=1, max=128)],
    )
    remember = BooleanField("Keep session active")
    submit = SubmitField("Sign In")


class AdvocateProfileForm(FlaskForm):
    """Form to update the advocate's verified professional profile."""

    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=3, max=150)],
    )
    email = StringField(
        "Official Email",
        validators=[DataRequired(), Email(), Length(max=150)],
    )
    phone = StringField(
        "Official Phone",
        validators=[Optional(), Length(max=30)],
    )
    enrolment_number = StringField(
        "Bar Enrolment Number",
        validators=[DataRequired(), Length(min=3, max=100)],
    )
    bar_council = StringField(
        "State Bar Council",
        validators=[DataRequired(), Length(min=3, max=150)],
    )
    biography = TextAreaField(
        "Professional Background",
        validators=[Optional(), Length(max=5000)],
    )
    profile_image = FileField(
        "Advocate Photograph (JPG, PNG, WEBP, max 2 MB)",
        validators=[
            Optional(),
            FileAllowed(["jpg", "jpeg", "png", "webp"], "Only JPG, PNG, or WEBP images are allowed."),
        ],
    )
    submit = SubmitField("Save Advocate Profile")


class QualificationForm(FlaskForm):
    """Form to add an educational or professional qualification."""

    degree = StringField(
        "Degree / Qualification",
        validators=[DataRequired(), Length(min=2, max=150)],
    )
    institution = StringField(
        "Institution / University",
        validators=[DataRequired(), Length(min=2, max=200)],
    )
    completion_year = IntegerField(
        "Year of Completion",
        validators=[
            Optional(),
            NumberRange(min=1950, max=2100, message="Enter a valid 4-digit year."),
        ],
    )
    submit = SubmitField("Add Qualification")


class PracticeAreaForm(FlaskForm):
    """Form to create or update a legal practice area."""

    title = StringField(
        "Practice Area Title",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    description = TextAreaField(
        "Factual Description",
        validators=[DataRequired(), Length(min=10, max=3000)],
    )
    display_order = IntegerField(
        "Display Order",
        default=0,
        validators=[NumberRange(min=0, max=999)],
    )
    is_active = BooleanField("Display on Public Website", default=True)
    submit = SubmitField("Save Practice Area")


class OfficeDetailForm(FlaskForm):
    """Form to update office / chamber contact details."""

    office_name = StringField(
        "Office / Chamber Name",
        validators=[DataRequired(), Length(min=2, max=150)],
    )
    address = TextAreaField(
        "Office Address",
        validators=[DataRequired(), Length(min=5, max=1000)],
    )
    phone = StringField(
        "Official Phone Number",
        validators=[DataRequired(), Length(min=5, max=40)],
    )
    email = StringField(
        "Official Email Address",
        validators=[DataRequired(), Email(), Length(max=150)],
    )
    working_hours = StringField(
        "Working Hours",
        validators=[Optional(), Length(max=200)],
    )
    map_url = StringField(
        "Google Maps Link (https://...)",
        validators=[Optional(), Length(max=500)],
    )
    submit = SubmitField("Save Office Details")

    def validate_map_url(self, field: StringField) -> None:
        if field.data and not is_safe_http_url(field.data):
            raise ValidationError("Map URL must begin with http:// or https://.")


class SiteContentForm(FlaskForm):
    """Form to update general website copy, compliance pages, and chamber image."""

    site_title = StringField(
        "Website Title",
        validators=[DataRequired(), Length(min=2, max=160)],
    )
    tagline = StringField(
        "Subtitle / Tagline",
        validators=[DataRequired(), Length(min=2, max=255)],
    )
    home_intro = TextAreaField(
        "Home Page Introduction",
        validators=[DataRequired(), Length(min=20, max=4000)],
    )
    about_overview = TextAreaField(
        "About Page Overview",
        validators=[DataRequired(), Length(min=20, max=4000)],
    )
    disclaimer_text = TextAreaField(
        "Bar Council Disclaimer Text",
        validators=[DataRequired(), Length(min=50, max=10000)],
    )
    privacy_policy_text = TextAreaField(
        "Privacy Policy Text",
        validators=[DataRequired(), Length(min=50, max=10000)],
    )
    chamber_image = FileField(
        "Chamber Image (JPG, PNG, WEBP, max 2 MB)",
        validators=[
            Optional(),
            FileAllowed(["jpg", "jpeg", "png", "webp"], "Only JPG, PNG, or WEBP images are allowed."),
        ],
    )
    submit = SubmitField("Save Website Content")


class ChangePasswordForm(FlaskForm):
    """Form allowing the signed-in administrator to rotate their password."""

    current_password = PasswordField(
        "Current Password",
        validators=[DataRequired()],
    )
    new_password = PasswordField(
        "New Password (minimum 8 characters)",
        validators=[DataRequired(), Length(min=8, max=128)],
    )
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo("new_password", message="New passwords must match."),
        ],
    )
    submit = SubmitField("Update Password")


class EmptyActionForm(FlaskForm):
    """CSRF-only form for POST actions such as delete, toggle, or logout."""

    submit = SubmitField("Submit")
