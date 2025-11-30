import os

from flask import Flask, render_template, request, jsonify, send_from_directory
from models import db, User, Session, UpgradeIntent, VinCache
from utils import get_diagnosis

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "a secret key"
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
db.init_app(app)

with app.app_context():
    db.create_all()

FREE_USAGE_LIMIT = 5


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    
    if not email:
        return jsonify({'error': 'Email is required'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user:
        user = User(email=email)
        db.session.add(user)
        db.session.commit()
    
    return jsonify({
        'user_id': str(user.id),
        'email': user.email,
        'usage_count': user.usage_count,
        'is_premium': user.is_premium
    })


@app.route('/api/diagnose', methods=['POST'])
def diagnose():
    data = request.get_json()
    user_id = data.get('user_id')
    vin = data.get('vin')
    symptom = data.get('symptom')
    
    if not user_id or not vin or not symptom:
        return jsonify({'error': 'user_id, vin, and symptom are required'}), 400
    
    user = User.query.filter_by(id=user_id).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.usage_count >= FREE_USAGE_LIMIT and not user.is_premium:
        return jsonify({'error': 'Free usage limit reached. Please upgrade to premium.'}), 402
    
    user.usage_count += 1
    
    session = Session(
        user_id=user.id,
        vin=vin,
        symptom=symptom
    )
    db.session.add(session)
    db.session.commit()
    
    diagnosis = get_diagnosis(vin, symptom, db, VinCache)
    
    return jsonify({
        'diagnosis': diagnosis,
        'usage_count': user.usage_count,
        'remaining': max(0, FREE_USAGE_LIMIT - user.usage_count)
    })


@app.route('/api/upgrade-intent', methods=['POST'])
def upgrade_intent():
    data = request.get_json()
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    
    user = User.query.filter_by(id=user_id).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    intent = UpgradeIntent(user_id=user.id)
    db.session.add(intent)
    db.session.commit()
    
    print(f"[UPGRADE INTENT] User {user.email} (ID: {user.id}) wants to upgrade to premium")
    
    return jsonify({
        'success': True,
        'message': 'Upgrade intent logged',
        'intent_id': intent.id
    })


@app.route('/images/<filename>')
def serve_image(filename):
    return send_from_directory('static/images', filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
