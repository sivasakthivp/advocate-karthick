"""Tests for admin authentication, authorization, CRUD operations, CSRF, and uploads."""

import io
from PIL import Image

from app.extensions import db
from app.models import Advocate, OfficeDetail, PracticeArea, Qualification, SiteContent
from tests.conftest import extract_csrf_token, login_as_admin


def _create_png_bytes() -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (64, 64), color=(65, 45, 21))
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_admin_requires_authentication_and_no_public_registration(client):
    """Unauthenticated requests must redirect to login and no registration route exists."""
    resp = client.get("/admin/dashboard", follow_redirects=False)
    assert resp.status_code == 302
    assert "/admin/login" in resp.headers["Location"]

    reg_resp = client.get("/admin/register")
    assert reg_resp.status_code == 404


def test_admin_login_logout_and_rate_limiting(client):
    """Verify login succeeds with valid credentials, fails safely, and locks after repeated failures."""
    # Test open redirect prevention on next=
    login_page = client.get("/admin/login?next=https://evil.example/phish")
    token = extract_csrf_token(login_page.data)
    ok_resp = client.post(
        "/admin/login?next=https://evil.example/phish",
        data={
            "csrf_token": token,
            "username": "chamber_admin",
            "password": "StrongTestPass123!",
        },
        follow_redirects=False,
    )
    assert ok_resp.status_code == 302
    assert ok_resp.headers["Location"].endswith("/admin/dashboard")

    # Logout via CSRF-protected POST
    dash = client.get("/admin/dashboard")
    logout_token = extract_csrf_token(dash.data)
    out_resp = client.post("/admin/logout", data={"csrf_token": logout_token}, follow_redirects=True)
    assert b"You have been signed out." in out_resp.data

    # Trigger rate limit (LOGIN_MAX_ATTEMPTS = 3 in fixture)
    for attempt in range(3):
        page = client.get("/admin/login")
        tok = extract_csrf_token(page.data)
        fail_resp = client.post(
            "/admin/login",
            data={
                "csrf_token": tok,
                "username": "chamber_admin",
                "password": "wrong-password",
            },
        )
        if attempt < 2:
            assert fail_resp.status_code == 200
            assert b"Invalid username or password." in fail_resp.data
        else:
            assert fail_resp.status_code == 429
            assert b"Too many failed login attempts" in fail_resp.data


def test_csrf_protection_rejects_missing_token(client):
    """Verify POST routes reject requests missing a valid CSRF token."""
    login_as_admin(client)
    resp = client.post(
        "/admin/office",
        data={
            "office_name": "Bypass Attempt",
            "address": "123 Street",
            "phone": "1234567890",
            "email": "test@example.in",
        },
    )
    assert resp.status_code == 400


def test_admin_crud_workflow(app, client):
    """Verify profile, qualification, practice area, office, and content CRUD operations."""
    dash = login_as_admin(client)
    assert dash.status_code == 200
    token = extract_csrf_token(dash.data)

    # 1. Update Advocate Profile with valid PNG upload
    png_data = _create_png_bytes()
    prof_resp = client.post(
        "/admin/profile",
        data={
            "csrf_token": token,
            "full_name": "Adv. Meera Kulkarni",
            "email": "meera@kulkarni-chambers.in",
            "phone": "+91-98200-00001",
            "enrolment_number": "MAH/1234/2015",
            "bar_council": "Bar Council of Maharashtra & Goa",
            "biography": "Updated verified biography for High Court civil practice.",
            "profile_image": (io.BytesIO(png_data), "portrait.png"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"Advocate profile updated successfully." in prof_resp.data

    with app.app_context():
        adv = Advocate.query.first()
        assert adv.full_name == "Adv. Meera Kulkarni"
        assert adv.profile_image is not None
        assert adv.profile_image.startswith("images/uploads/advocate_")

    # 2. Add & Delete Qualification
    qual_resp = client.post(
        "/admin/qualifications/add",
        data={
            "csrf_token": token,
            "degree": "Diploma in Cyber Law",
            "institution": "Asian School of Cyber Laws",
            "completion_year": 2020,
        },
        follow_redirects=True,
    )
    assert b"Qualification added." in qual_resp.data

    with app.app_context():
        added_q = Qualification.query.filter_by(degree="Diploma in Cyber Law").first()
        assert added_q is not None
        q_id = added_q.id

    del_q_resp = client.post(
        f"/admin/qualifications/{q_id}/delete",
        data={"csrf_token": token},
        follow_redirects=True,
    )
    assert b"Qualification removed." in del_q_resp.data

    # 3. Add, Update, Toggle, Delete Practice Area
    add_pa = client.post(
        "/admin/practice-areas/add",
        data={
            "csrf_token": token,
            "title": "Arbitration & Conciliation",
            "description": "Domestic arbitration proceedings under the Arbitration and Conciliation Act.",
            "display_order": 9,
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert b"Arbitration &amp; Conciliation" in add_pa.data

    with app.app_context():
        pa = PracticeArea.query.filter_by(title="Arbitration & Conciliation").first()
        assert pa is not None
        pa_id = pa.id

    upd_pa = client.post(
        f"/admin/practice-areas/{pa_id}/update",
        data={
            "csrf_token": token,
            "title": "Arbitration Practice",
            "description": "Commercial arbitration and conciliation representation.",
            "display_order": 10,
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert b"updated." in upd_pa.data

    tog_pa = client.post(
        f"/admin/practice-areas/{pa_id}/toggle",
        data={"csrf_token": token},
        follow_redirects=True,
    )
    assert b"hidden." in tog_pa.data

    del_pa = client.post(
        f"/admin/practice-areas/{pa_id}/delete",
        data={"csrf_token": token},
        follow_redirects=True,
    )
    assert b"deleted." in del_pa.data

    # 4. Update Office Details & reject unsafe map_url
    bad_office = client.post(
        "/admin/office",
        data={
            "csrf_token": token,
            "office_name": "Kulkarni Chambers",
            "address": "Suite 12, High Court Annexe, Mumbai",
            "phone": "+91-22-22001100",
            "email": "office@kulkarni-chambers.in",
            "working_hours": "Mon-Fri 10am-6pm",
            "map_url": "javascript:alert(1)",
        },
        follow_redirects=True,
    )
    assert b"Map URL must begin with http:// or https://." in bad_office.data

    good_office = client.post(
        "/admin/office",
        data={
            "csrf_token": token,
            "office_name": "Kulkarni Chambers",
            "address": "Suite 12, High Court Annexe, Mumbai",
            "phone": "+91-22-22001100",
            "email": "office@kulkarni-chambers.in",
            "working_hours": "Mon-Fri 10am-6pm",
            "map_url": "https://maps.google.com/?q=Mumbai+High+Court",
        },
        follow_redirects=True,
    )
    assert b"Office details updated successfully." in good_office.data

    with app.app_context():
        office = OfficeDetail.query.first()
        assert office.office_name == "Kulkarni Chambers"

    # 5. Update Site Content
    content_resp = client.post(
        "/admin/content",
        data={
            "csrf_token": token,
            "site_title": "Kulkarni Law Chambers",
            "tagline": "Advocate High Court | Informational Portal",
            "home_intro": "Updated factual introduction for Kulkarni Law Chambers.",
            "about_overview": "Updated factual overview of educational and Bar particulars.",
            "disclaimer_text": "Updated Bar Council Rule 36 compliant disclaimer text exceeding fifty characters.",
            "privacy_policy_text": "Updated privacy policy explaining minimal log retention and user rights.",
        },
        follow_redirects=True,
    )
    assert b"Website content updated successfully." in content_resp.data
    with app.app_context():
        sc = SiteContent.query.first()
        assert sc.site_title == "Kulkarni Law Chambers"


def test_file_upload_security_rejects_spoofed_and_oversized_files(client):
    """Verify non-image content disguised as JPG and >2MB uploads are blocked."""
    dash = login_as_admin(client)
    token = extract_csrf_token(dash.data)

    # Spoofed text file pretending to be .jpg
    spoof_resp = client.post(
        "/admin/profile",
        data={
            "csrf_token": token,
            "full_name": "Adv. Test",
            "email": "test@example.in",
            "enrolment_number": "MAH/1111/2020",
            "bar_council": "Bar Council of Maharashtra & Goa",
            "profile_image": (io.BytesIO(b"not-a-real-jpeg-file"), "fake.jpg"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert b"not a valid image" in spoof_resp.data

    # Oversized payload (> 2 MB)
    oversized = b"x" * (2 * 1024 * 1024 + 1024)
    big_resp = client.post(
        "/admin/profile",
        data={
            "csrf_token": token,
            "profile_image": (io.BytesIO(oversized), "huge.png"),
        },
        content_type="multipart/form-data",
    )
    assert big_resp.status_code == 413


def test_admin_change_password_and_cli_commands(app, client):
    """Verify password rotation and Flask CLI seed commands."""
    dash = login_as_admin(client)
    token = extract_csrf_token(dash.data)

    wrong_resp = client.post(
        "/admin/change-password",
        data={
            "csrf_token": token,
            "current_password": "IncorrectPassword",
            "new_password": "NewStrongPassword456!",
            "confirm_password": "NewStrongPassword456!",
        },
        follow_redirects=True,
    )
    assert b"Current password is incorrect." in wrong_resp.data

    ok_resp = client.post(
        "/admin/change-password",
        data={
            "csrf_token": token,
            "current_password": "StrongTestPass123!",
            "new_password": "NewStrongPassword456!",
            "confirm_password": "NewStrongPassword456!",
        },
        follow_redirects=True,
    )
    assert b"Administrator password updated successfully." in ok_resp.data

    runner = app.test_cli_runner()
    seed_res = runner.invoke(args=["seed-data"])
    assert seed_res.exit_code == 0
    assert "Default compliant content verified/seeded." in seed_res.output

