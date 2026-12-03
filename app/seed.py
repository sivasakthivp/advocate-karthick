"""Initial compliant database seeding and Flask CLI helpers."""

from __future__ import annotations

from app.extensions import db
from app.models import (
    Advocate,
    OfficeDetail,
    PracticeArea,
    Qualification,
    SiteContent,
)

DEFAULT_PRACTICE_AREAS = [
    (
        "Civil Law",
        "Representation and procedural assistance in civil suits, injunctions, contractual disputes, "
        "recovery proceedings, and appellate matters before civil courts.",
        1,
    ),
    (
        "Criminal Law",
        "Legal representation in criminal trials, bail applications, quashing petitions, "
        "revision proceedings, and criminal appeals under applicable statutory codes.",
        2,
    ),
    (
        "Family Law",
        "Matters relating to matrimonial proceedings, restitution, judicial separation, "
        "maintenance, guardianship, custody, and succession under applicable personal and statutory laws.",
        3,
    ),
    (
        "Property Law",
        "Title verification, partition suits, landlord-tenant proceedings, easement disputes, "
        "registration queries, and immovable property litigation.",
        4,
    ),
    (
        "Corporate Law",
        "Advisory and documentation support for commercial contracts, regulatory filings, "
        "shareholder agreements, and commercial dispute resolution.",
        5,
    ),
    (
        "Consumer Protection",
        "Filing and defending complaints before District, State, and National Consumer Disputes "
        "Redressal Commissions under the Consumer Protection Act.",
        6,
    ),
    (
        "Labour and Employment Law",
        "Proceedings involving employment contracts, service conditions, industrial disputes, "
        "statutory compliance, and representation before labour forums.",
        7,
    ),
    (
        "Constitutional Law",
        "Writ petitions, public law remedies, administrative law challenges, and enforcement of "
        "constitutional and statutory rights before High Courts and appellate forums.",
        8,
    ),
]

DEFAULT_DISCLAIMER = (
    "In accordance with the rules of the Bar Council of India, advocates are prohibited from "
    "soliciting work or advertising in any form. This website is maintained solely as an "
    "informational resource containing factual particulars regarding the advocate, chamber "
    "contact details, and general areas of legal practice.\n\n"
    "1. General Information Only: All material published on this website is intended purely "
    "for general informational purposes and must not be construed as legal advice or a legal opinion.\n\n"
    "2. No Advocate-Client Relationship: Accessing, browsing, or using information provided on "
    "this website does not create an advocate-client relationship between the visitor and the advocate.\n\n"
    "3. Confidentiality Notice: Visitors are advised not to transmit confidential, privileged, or "
    "sensitive case documents through unverified electronic channels or ordinary web forms.\n\n"
    "4. Individual Consultation Required: Legal outcomes depend on the specific facts, applicable "
    "statutes, and judicial precedents of each matter. Visitors should seek formal, individual "
    "legal consultation before acting upon any information."
)

DEFAULT_PRIVACY_POLICY = (
    "This Privacy Policy outlines how information is handled when you visit this informational "
    "advocate website, in alignment with applicable Indian data-protection principles.\n\n"
    "1. Information Collected: This website is primarily informational and does not operate public "
    "user registration or lead-capture forms. Standard server logs (such as IP address, browser type, "
    "and request timestamp) may be recorded automatically by hosting infrastructure for security and "
    "diagnostic purposes.\n\n"
    "2. Purpose of Collection: Technical access logs are used solely to maintain website availability, "
    "prevent unauthorized access, and safeguard administrative authentication.\n\n"
    "3. Data Retention: Server access logs and administrative session records are retained only for "
    "the duration reasonably required for security auditing and statutory compliance.\n\n"
    "4. Third-Party Services: External map links or embedded map services, if accessed by the user, "
    "are governed by the respective third-party provider's privacy terms.\n\n"
    "5. User Rights: Visitors may contact the chamber using the official email address published on "
    "the Contact page to request clarification, correction, or erasure of any personal communication "
    "data shared directly with the office.\n\n"
    "6. Data Protection Practices: Administrative access is protected by cryptographic password "
    "hashing, CSRF protection, encrypted transport (HTTPS in production), and restricted database access.\n\n"
    "7. Contact Information: Any privacy-related inquiry may be directed to the official chamber "
    "email listed on the Contact page."
)


def ensure_default_content() -> None:
    """
    Populate initial factual baseline records when the database tables are empty.
    All placeholder content should be reviewed and updated by the advocate via the Admin Dashboard.
    """
    if Advocate.query.first() is None:
        advocate = Advocate(
            full_name="Adv. Rajeshwari Deshmukh",
            email="chambers@advocate-example.in",
            phone="+91-00000-00000",
            enrolment_number="MAH/0000/2014",
            bar_council="Bar Council of Maharashtra & Goa",
            biography=(
                "Enrolled with the State Bar Council, practicing before District Courts and the "
                "High Court in civil, constitutional, property, and commercial matters. "
                "Update this verified biography from the Administrator Dashboard."
            ),
        )
        db.session.add(advocate)
        db.session.flush()

        db.session.add_all(
            [
                Qualification(
                    advocate_id=advocate.id,
                    degree="LL.M. (Constitutional & Administrative Law)",
                    institution="Government Law College, Mumbai",
                    completion_year=2016,
                ),
                Qualification(
                    advocate_id=advocate.id,
                    degree="LL.B.",
                    institution="University of Mumbai",
                    completion_year=2014,
                ),
                Qualification(
                    advocate_id=advocate.id,
                    degree="B.A. (Political Science)",
                    institution="University of Pune",
                    completion_year=2011,
                ),
            ]
        )

    if PracticeArea.query.first() is None:
        for title, description, order in DEFAULT_PRACTICE_AREAS:
            db.session.add(
                PracticeArea(
                    title=title,
                    description=description,
                    display_order=order,
                    is_active=True,
                )
            )

    if OfficeDetail.query.first() is None:
        db.session.add(
            OfficeDetail(
                office_name="Shri Vari Law Association",
                address="Chinnaya Complex, First Floor,Kirythiga Plaza Opp, Five Road, Salem - 636 005, Tamil Nadu, India",
                phone="+91-63747 82471",
                email="[EMAIL_ADDRESS]",
                working_hours="Monday to Friday: 10:00 AM - 6:00 PM | Saturday: 10:00 AM - 2:00 PM",
                map_url="",
            )
        )

    if SiteContent.query.first() is None:
        db.session.add(
            SiteContent(
                site_title="Shri Vari Law Association",
                tagline="Advocate & Legal Practitioner | Informational Chamber Portal",
                home_intro=(
                    "Welcome to the official informational portal of the Shri Vari Law Association. "
                    "This website provides verified professional particulars, Bar enrolment details, areas of "
                    "legal practice, and official chamber contact information in accordance with "
                    "applicable Bar Council of India norms."
                ),
                about_overview=(
                    "The chamber maintains a disciplined practice rooted in statutory research, "
                    "procedural thoroughness, and professional ethics. Please review all "
                    "educational credentials, Bar enrolment details, and office particulars below."
                ),
                disclaimer_text=DEFAULT_DISCLAIMER,
                privacy_policy_text=DEFAULT_PRIVACY_POLICY,
            )
        )

    db.session.commit()
