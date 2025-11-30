import os

from flask import Flask, render_template, request, jsonify, send_from_directory
from models import db, User, Session, UpgradeIntent, VinCache, Vehicle, ChatHistory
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


@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    user_id = request.args.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    vehicles = Vehicle.query.filter_by(user_id=user_id).order_by(Vehicle.created_at.desc()).all()
    
    return jsonify({
        'vehicles': [v.to_dict() for v in vehicles]
    })


@app.route('/api/vehicles', methods=['POST'])
def create_vehicle():
    data = request.get_json()
    user_id = data.get('user_id')
    vin = data.get('vin')
    year = data.get('year')
    make = data.get('make')
    model = data.get('model')
    nickname = data.get('nickname')
    
    if not user_id:
        return jsonify({'error': 'user_id is required'}), 400
    
    if not make or not model:
        return jsonify({'error': 'make and model are required'}), 400
    
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if vin:
        vin = vin.upper().strip()
        existing = Vehicle.query.filter_by(user_id=user_id, vin=vin).first()
        if existing:
            return jsonify({'error': 'Vehicle with this VIN already saved'}), 409
    
    vehicle = Vehicle(
        user_id=user_id,
        vin=vin if vin else None,
        year=year,
        make=make,
        model=model,
        nickname=nickname
    )
    db.session.add(vehicle)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'vehicle': vehicle.to_dict()
    }), 201


@app.route('/api/diagnose', methods=['POST'])
def diagnose():
    data = request.get_json()
    user_id = data.get('user_id')
    vin = data.get('vin')
    vehicle_id = data.get('vehicle_id')
    manual_vehicle = data.get('vehicle')
    symptom = data.get('symptom')
    browser_session_id = data.get('session_id', 'default')
    
    if not user_id or not symptom:
        return jsonify({'error': 'user_id and symptom are required'}), 400
    
    if not vin and not vehicle_id and not manual_vehicle:
        return jsonify({'error': 'vin, vehicle_id, or vehicle data is required'}), 400
    
    user = User.query.filter_by(id=user_id).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.usage_count >= FREE_USAGE_LIMIT and not user.is_premium:
        return jsonify({'error': 'Free usage limit reached. Please upgrade to premium.'}), 402
    
    user.usage_count += 1
    
    vehicle_info = None
    session_vin = vin
    
    if vehicle_id:
        saved_vehicle = Vehicle.query.filter_by(id=vehicle_id, user_id=user_id).first()
        if saved_vehicle:
            vehicle_info = {
                'vin': saved_vehicle.vin,
                'year': saved_vehicle.year,
                'make': saved_vehicle.make,
                'model': saved_vehicle.model
            }
            session_vin = saved_vehicle.vin
    elif manual_vehicle:
        vehicle_info = {
            'vin': manual_vehicle.get('vin'),
            'year': manual_vehicle.get('year'),
            'make': manual_vehicle.get('make'),
            'model': manual_vehicle.get('model')
        }
        session_vin = manual_vehicle.get('vin')
    
    session = Session(
        user_id=user.id,
        vin=session_vin,
        symptom=symptom
    )
    db.session.add(session)
    db.session.commit()
    
    if vehicle_info:
        diagnosis = get_diagnosis(
            session_vin, symptom, db, VinCache, vehicle_info,
            session_id=browser_session_id, ChatHistory=ChatHistory
        )
    else:
        diagnosis = get_diagnosis(
            vin, symptom, db, VinCache,
            session_id=browser_session_id, ChatHistory=ChatHistory
        )
    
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
