"""Demo-mode defaults: a ready-to-use account with a saved vehicle, and a symptom
that routes to a built-in Tesla Model Y service procedure."""
from models import db, User, Vehicle

DEMO_EMAIL = "demo@mechee.app"
DEMO_VEHICLE = {
    "vin": "7SAYGDEE1PA123456",
    "year": "2023",
    "make": "Tesla",
    "model": "Model Y",
}
DEMO_FORM_DEFAULTS = {
    "email": DEMO_EMAIL,
    "symptom": "TPMS warning light is on and the rear left tire pressure sensor "
               "shows no reading. I need to replace the sensor.",
}


def seed_demo_account():
    """Ensure the demo user and its saved vehicle exist, with a full set of free checks."""
    user = User.query.filter_by(email=DEMO_EMAIL).first()
    if not user:
        user = User(email=DEMO_EMAIL)
        db.session.add(user)
        db.session.flush()
    user.usage_count = 0

    if not Vehicle.query.filter_by(user_id=user.id, vin=DEMO_VEHICLE["vin"]).first():
        db.session.add(Vehicle(user_id=user.id, **DEMO_VEHICLE))

    db.session.commit()
