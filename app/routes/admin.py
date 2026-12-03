"""Protected administrator authentication and content management routes."""

from __future__ import annotations

from urllib.parse import urlparse

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.extensions import db
from app.forms import (
    AdvocateProfileForm,
    ChangePasswordForm,
    EmptyActionForm,
    LoginForm,
    OfficeDetailForm,
    PracticeAreaForm,
    QualificationForm,
    SiteContentForm,
)
from app.models import (
    AdminUser,
    Advocate,
    OfficeDetail,
    PracticeArea,
    Qualification,
    SiteContent,
)
from app.security import (
    login_rate_limiter,
    remove_uploaded_image,
    save_validated_image,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _is_safe_redirect(target: str | None) -> bool:
    """Allow only relative same-site redirects after login."""
    if not target:
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == "" and target.startswith("/")


def _client_rate_limit_key(username: str) -> str:
    """Build a rate-limit key combining client IP and normalized username."""
    remote_ip = request.remote_addr or "unknown"
    return f"{remote_ip}:{username.strip().lower()}"


def _get_or_init_advocate() -> Advocate:
    advocate = Advocate.query.first()
    if advocate is None:
        advocate = Advocate(
            full_name="Advocate Name",
            email="office@example.in",
            enrolment_number="PENDING",
            bar_council="State Bar Council",
        )
        db.session.add(advocate)
        db.session.commit()
    return advocate


def _get_or_init_office() -> OfficeDetail:
    office = OfficeDetail.query.first()
    if office is None:
        office = OfficeDetail(
            office_name="Advocate Chambers",
            address="Chamber Address",
            phone="+91-00000-00000",
            email="office@example.in",
        )
        db.session.add(office)
        db.session.commit()
    return office


def _get_or_init_site_content() -> SiteContent:
    content = SiteContent.query.first()
    if content is None:
        content = SiteContent(
            site_title="Advocate Chambers",
            tagline="Informational Legal Portal",
            home_intro="Informational overview of the advocate and chamber.",
            about_overview="Verified academic and Bar enrolment particulars.",
            disclaimer_text="General informational resource only. Does not constitute legal advice.",
            privacy_policy_text="Informational portal privacy policy covering data handling practices.",
        )
        db.session.add(content)
        db.session.commit()
    return content


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate an administrator with rate limiting and session protection."""
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        rate_key = _client_rate_limit_key(username)
        max_attempts = current_app.config.get("LOGIN_MAX_ATTEMPTS", 5)
        lockout_seconds = current_app.config.get("LOGIN_LOCKOUT_SECONDS", 300)

        blocked, wait_seconds = login_rate_limiter.is_blocked(rate_key, lockout_seconds)
        if blocked:
            flash(
                f"Too many failed login attempts. Please try again in {wait_seconds} seconds.",
                "danger",
            )
            return render_template("admin/login.html", form=form), 429

        user = AdminUser.query.filter_by(username=username).first()
        if user and user.is_active and user.check_password(form.password.data):
            login_rate_limiter.reset(rate_key)
            login_user(user, remember=bool(form.remember.data))
            flash("Signed in successfully.", "success")
            next_url = request.args.get("next")
            if _is_safe_redirect(next_url):
                return redirect(next_url)
            return redirect(url_for("admin.dashboard"))

        locked, remaining = login_rate_limiter.record_failure(
            rate_key, max_attempts, lockout_seconds
        )
        if locked:
            flash(
                f"Too many failed login attempts. Account sign-in temporarily locked for {remaining} seconds.",
                "danger",
            )
            return render_template("admin/login.html", form=form), 429

        flash("Invalid username or password.", "danger")

    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Log out the authenticated administrator via CSRF-protected POST."""
    form = EmptyActionForm()
    if not form.validate_on_submit():
        flash("Invalid logout request.", "danger")
        return redirect(url_for("admin.dashboard"))
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@login_required
def dashboard():
    """Render the administrator dashboard with all management sections."""
    advocate = _get_or_init_advocate()
    office = _get_or_init_office()
    site_content = _get_or_init_site_content()
    practice_areas = PracticeArea.query.order_by(
        PracticeArea.display_order.asc(), PracticeArea.title.asc()
    ).all()

    profile_form = AdvocateProfileForm(obj=advocate)
    qualification_form = QualificationForm()
    practice_form = PracticeAreaForm()
    office_form = OfficeDetailForm(obj=office)
    content_form = SiteContentForm(obj=site_content)
    password_form = ChangePasswordForm()
    action_form = EmptyActionForm()

    stats = {
        "total_practice_areas": len(practice_areas),
        "active_practice_areas": sum(1 for p in practice_areas if p.is_active),
        "qualifications_count": len(advocate.qualifications),
        "has_profile_image": bool(advocate.profile_image),
        "has_chamber_image": bool(site_content.chamber_image),
    }

    return render_template(
        "admin/dashboard.html",
        advocate=advocate,
        office=office,
        site_content=site_content,
        practice_areas=practice_areas,
        stats=stats,
        profile_form=profile_form,
        qualification_form=qualification_form,
        practice_form=practice_form,
        office_form=office_form,
        content_form=content_form,
        password_form=password_form,
        action_form=action_form,
        active_tab=request.args.get("tab", "overview"),
    )


@admin_bp.route("/profile", methods=["POST"])
@login_required
def update_profile():
    """Update advocate profile details and optional profile photograph."""
    advocate = _get_or_init_advocate()
    form = AdvocateProfileForm()

    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="profile"))

    try:
        if form.profile_image.data and form.profile_image.data.filename:
            new_path = save_validated_image(
                form.profile_image.data,
                current_app.config["UPLOAD_FOLDER"],
                current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                prefix="advocate",
                max_dimension=1000,
            )
            old_path = advocate.profile_image
            advocate.profile_image = new_path
            remove_uploaded_image(old_path, current_app.config["UPLOAD_FOLDER"])

        advocate.full_name = form.full_name.data.strip()
        advocate.email = form.email.data.strip().lower()
        advocate.phone = (form.phone.data or "").strip() or None
        advocate.enrolment_number = form.enrolment_number.data.strip()
        advocate.bar_council = form.bar_council.data.strip()
        advocate.biography = (form.biography.data or "").strip() or None
        db.session.commit()
        flash("Advocate profile updated successfully.", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Database error while saving advocate profile.", "danger")

    return redirect(url_for("admin.dashboard", tab="profile"))


@admin_bp.route("/profile/remove-image", methods=["POST"])
@login_required
def remove_profile_image():
    """Remove the advocate's uploaded profile photograph."""
    form = EmptyActionForm()
    if not form.validate_on_submit():
        flash("Invalid request token.", "danger")
        return redirect(url_for("admin.dashboard", tab="profile"))

    advocate = _get_or_init_advocate()
    if advocate.profile_image:
        remove_uploaded_image(advocate.profile_image, current_app.config["UPLOAD_FOLDER"])
        advocate.profile_image = None
        db.session.commit()
        flash("Advocate photograph removed.", "info")
    return redirect(url_for("admin.dashboard", tab="profile"))


@admin_bp.route("/qualifications/add", methods=["POST"])
@login_required
def add_qualification():
    """Add an educational or professional qualification."""
    advocate = _get_or_init_advocate()
    form = QualificationForm()

    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="qualifications"))

    try:
        qualification = Qualification(
            advocate_id=advocate.id,
            degree=form.degree.data.strip(),
            institution=form.institution.data.strip(),
            completion_year=form.completion_year.data,
        )
        db.session.add(qualification)
        db.session.commit()
        flash("Qualification added.", "success")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not add qualification.", "danger")

    return redirect(url_for("admin.dashboard", tab="qualifications"))


@admin_bp.route("/qualifications/<int:qualification_id>/delete", methods=["POST"])
@login_required
def delete_qualification(qualification_id: int):
    """Delete a qualification record."""
    form = EmptyActionForm()
    if not form.validate_on_submit():
        flash("Invalid request token.", "danger")
        return redirect(url_for("admin.dashboard", tab="qualifications"))

    qualification = db.session.get(Qualification, qualification_id)
    if qualification is None:
        flash("Qualification not found.", "warning")
        return redirect(url_for("admin.dashboard", tab="qualifications"))

    try:
        db.session.delete(qualification)
        db.session.commit()
        flash("Qualification removed.", "info")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not remove qualification.", "danger")

    return redirect(url_for("admin.dashboard", tab="qualifications"))


@admin_bp.route("/practice-areas/add", methods=["POST"])
@login_required
def add_practice_area():
    """Create a new legal practice area."""
    form = PracticeAreaForm()
    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="practice"))

    try:
        area = PracticeArea(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            display_order=form.display_order.data or 0,
            is_active=bool(form.is_active.data),
        )
        db.session.add(area)
        db.session.commit()
        flash(f"Practice area '{area.title}' added.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("A practice area with that title already exists.", "danger")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not create practice area.", "danger")

    return redirect(url_for("admin.dashboard", tab="practice"))


@admin_bp.route("/practice-areas/<int:area_id>/update", methods=["POST"])
@login_required
def update_practice_area(area_id: int):
    """Update an existing practice area."""
    area = db.session.get(PracticeArea, area_id)
    if area is None:
        flash("Practice area not found.", "warning")
        return redirect(url_for("admin.dashboard", tab="practice"))

    form = PracticeAreaForm()
    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="practice"))

    try:
        area.title = form.title.data.strip()
        area.description = form.description.data.strip()
        area.display_order = form.display_order.data or 0
        area.is_active = bool(form.is_active.data)
        db.session.commit()
        flash(f"Practice area '{area.title}' updated.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("Another practice area already uses that title.", "danger")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not update practice area.", "danger")

    return redirect(url_for("admin.dashboard", tab="practice"))


@admin_bp.route("/practice-areas/<int:area_id>/toggle", methods=["POST"])
@login_required
def toggle_practice_area(area_id: int):
    """Toggle public visibility for a practice area."""
    form = EmptyActionForm()
    if not form.validate_on_submit():
        flash("Invalid request token.", "danger")
        return redirect(url_for("admin.dashboard", tab="practice"))

    area = db.session.get(PracticeArea, area_id)
    if area is None:
        flash("Practice area not found.", "warning")
        return redirect(url_for("admin.dashboard", tab="practice"))

    area.is_active = not area.is_active
    db.session.commit()
    status_label = "enabled" if area.is_active else "hidden"
    flash(f"Practice area '{area.title}' {status_label}.", "info")
    return redirect(url_for("admin.dashboard", tab="practice"))


@admin_bp.route("/practice-areas/<int:area_id>/delete", methods=["POST"])
@login_required
def delete_practice_area(area_id: int):
    """Delete a practice area."""
    form = EmptyActionForm()
    if not form.validate_on_submit():
        flash("Invalid request token.", "danger")
        return redirect(url_for("admin.dashboard", tab="practice"))

    area = db.session.get(PracticeArea, area_id)
    if area is None:
        flash("Practice area not found.", "warning")
        return redirect(url_for("admin.dashboard", tab="practice"))

    try:
        db.session.delete(area)
        db.session.commit()
        flash(f"Practice area '{area.title}' deleted.", "info")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not delete practice area.", "danger")

    return redirect(url_for("admin.dashboard", tab="practice"))


@admin_bp.route("/office", methods=["POST"])
@login_required
def update_office():
    """Update official chamber / office contact details."""
    office = _get_or_init_office()
    form = OfficeDetailForm()

    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="office"))

    try:
        office.office_name = form.office_name.data.strip()
        office.address = form.address.data.strip()
        office.phone = form.phone.data.strip()
        office.email = form.email.data.strip().lower()
        office.working_hours = (form.working_hours.data or "").strip() or None
        office.map_url = (form.map_url.data or "").strip() or None
        db.session.commit()
        flash("Office details updated successfully.", "success")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not save office details.", "danger")

    return redirect(url_for("admin.dashboard", tab="office"))


@admin_bp.route("/content", methods=["POST"])
@login_required
def update_site_content():
    """Update website copy, disclaimer, privacy policy, and chamber image."""
    content = _get_or_init_site_content()
    form = SiteContentForm()

    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="content"))

    try:
        if form.chamber_image.data and form.chamber_image.data.filename:
            new_path = save_validated_image(
                form.chamber_image.data,
                current_app.config["UPLOAD_FOLDER"],
                current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                prefix="chamber",
                max_dimension=1600,
            )
            old_path = content.chamber_image
            content.chamber_image = new_path
            remove_uploaded_image(old_path, current_app.config["UPLOAD_FOLDER"])

        content.site_title = form.site_title.data.strip()
        content.tagline = form.tagline.data.strip()
        content.home_intro = form.home_intro.data.strip()
        content.about_overview = form.about_overview.data.strip()
        content.disclaimer_text = form.disclaimer_text.data.strip()
        content.privacy_policy_text = form.privacy_policy_text.data.strip()
        db.session.commit()
        flash("Website content updated successfully.", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not save website content.", "danger")

    return redirect(url_for("admin.dashboard", tab="content"))


@admin_bp.route("/content/remove-image", methods=["POST"])
@login_required
def remove_chamber_image():
    """Remove the uploaded chamber image."""
    form = EmptyActionForm()
    if not form.validate_on_submit():
        flash("Invalid request token.", "danger")
        return redirect(url_for("admin.dashboard", tab="content"))

    content = _get_or_init_site_content()
    if content.chamber_image:
        remove_uploaded_image(content.chamber_image, current_app.config["UPLOAD_FOLDER"])
        content.chamber_image = None
        db.session.commit()
        flash("Chamber image removed.", "info")
    return redirect(url_for("admin.dashboard", tab="content"))


@admin_bp.route("/change-password", methods=["POST"])
@login_required
def change_password():
    """Allow the signed-in administrator to update their password."""
    form = ChangePasswordForm()
    if not form.validate_on_submit():
        for field_errors in form.errors.values():
            for err in field_errors:
                flash(err, "danger")
        return redirect(url_for("admin.dashboard", tab="security"))

    if not current_user.check_password(form.current_password.data):
        flash("Current password is incorrect.", "danger")
        return redirect(url_for("admin.dashboard", tab="security"))

    try:
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash("Administrator password updated successfully.", "success")
    except ValueError as exc:
        db.session.rollback()
        flash(str(exc), "danger")
    except SQLAlchemyError:
        db.session.rollback()
        flash("Could not update password.", "danger")

    return redirect(url_for("admin.dashboard", tab="security"))
