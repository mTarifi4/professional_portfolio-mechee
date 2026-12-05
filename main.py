import os
from datetime import datetime, date

from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, send_from_directory
from models import db, User, Session, UpgradeIntent, VinCache, Vehicle, ChatHistory, DailyUsage
from demo import DEMO_FORM_DEFAULTS, seed_demo_account

from services.ai_service import AIService
from services.vehicle_service import VehicleService
from services.chat_service import ChatService
from services.youtube_service import YouTubeService
from services.language_service import LanguageService
from services.orchestrator import DiagnosisOrchestrator
from services.transcription_service import TranscriptionService

load_dotenv()

DEMO_MODE = os.environ.get("DEMO_MODE", "").lower() == "true"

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
    if DEMO_MODE:
        seed_demo_account()

ai_service = AIService()
youtube_service = YouTubeService()
language_service = LanguageService()
transcription_service = TranscriptionService()

app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024

FREE_USAGE_LIMIT = 5


def remaining_free_checks(user):
    return max(0, FREE_USAGE_LIMIT - user.usage_count)

# ============================================================
# KILL SWITCH - Daily API call limit (remove this block to disable)
DAILY_CALL_LIMIT = 500
KILL_SWITCH_ENDPOINTS = {'/api/diagnose', '/api/transcribe'}

@app.before_request
def check_daily_limit():
    if request.path not in KILL_SWITCH_ENDPOINTS:
        return None
    today = date.today()
    usage = DailyUsage.query.filter_by(date=today).first()
    if usage and usage.call_count >= DAILY_CALL_LIMIT:
        return jsonify({
            'error': 'Daily service limit reached. Please try again tomorrow.'
        }), 503
    if not usage:
        usage = DailyUsage(date=today, call_count=1)
        db.session.add(usage)
        db.session.commit()
    else:
        db.session.execute(
            db.update(DailyUsage)
            .where(DailyUsage.date == today)
            .values(call_count=DailyUsage.call_count + 1)
        )
        db.session.commit()
# END KILL SWITCH
# ============================================================


def get_orchestrator():
    vehicle_service = VehicleService(db, VinCache, Vehicle)
    chat_service = ChatService(db, ChatHistory)
    return DiagnosisOrchestrator(vehicle_service, chat_service, ai_service, youtube_service, language_service)


@app.route('/')
def index():
    return render_template('index.html', demo=DEMO_FORM_DEFAULTS if DEMO_MODE else None)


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
        'remaining': remaining_free_checks(user),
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

    vehicles = Vehicle.query.filter_by(user_id=user_id).order_by(
        Vehicle.created_at.desc()).all()

    return jsonify({'vehicles': [v.to_dict() for v in vehicles]})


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
            return jsonify({'error':
                            'Vehicle with this VIN already saved'}), 409

    vehicle = Vehicle(user_id=user_id,
                      vin=vin if vin else None,
                      year=year,
                      make=make,
                      model=model,
                      nickname=nickname)
    db.session.add(vehicle)
    db.session.commit()

    return jsonify({'success': True, 'vehicle': vehicle.to_dict()}), 201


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
        return jsonify(
            {'error': 'vin, vehicle_id, or vehicle data is required'}), 400

    user = User.query.filter_by(id=user_id).first()

    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.usage_count >= FREE_USAGE_LIMIT and not user.is_premium:
        return jsonify(
            {'error':
             'Free usage limit reached. Please upgrade to premium.'}), 402

    session_vin = vin
    saved_vehicle = None

    if vehicle_id:
        saved_vehicle = Vehicle.query.filter_by(id=vehicle_id,
                                                user_id=user_id).first()
        if not saved_vehicle:
            return jsonify({'error': 'Vehicle not found or unauthorized'}), 404
        session_vin = saved_vehicle.vin
    elif manual_vehicle:
        session_vin = manual_vehicle.get('vin')

    user.usage_count += 1

    session = Session(user_id=user.id, vin=session_vin, symptom=symptom)
    db.session.add(session)
    db.session.commit()

    orchestrator = get_orchestrator()

    if vehicle_id:
        result = orchestrator.run_with_saved_vehicle(vehicle_id, str(user_id),
                                                     symptom,
                                                     browser_session_id)
    elif manual_vehicle:
        result = orchestrator.run_with_manual_entry(manual_vehicle, symptom,
                                                    browser_session_id)
    else:
        result = orchestrator.run_with_vin(vin, symptom, browser_session_id)

    diagnosis_response = {
        'title': result.get('title'),
        'vehicle_info': result.get('vehicle_info'),
        'sections': result.get('sections', []),
        'language': result.get('language', 'en')
    }

    if result.get('youtube_videos'):
        diagnosis_response['youtube_videos'] = result['youtube_videos']

    return jsonify({
        'diagnosis': diagnosis_response,
        'usage_count': user.usage_count,
        'remaining': remaining_free_checks(user)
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

    print(
        f"[UPGRADE INTENT] User {user.email} (ID: {user.id}) wants to upgrade to premium"
    )

    return jsonify({
        'success': True,
        'message': 'Upgrade intent logged',
        'intent_id': intent.id
    })


@app.route('/api/transcribe', methods=['POST'])
def transcribe():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    language = request.form.get('language', 'en')

    audio_bytes = audio_file.read()
    if len(audio_bytes) == 0:
        return jsonify({'error': 'Empty audio file'}), 400

    result = transcription_service.transcribe(audio_bytes, language, audio_file.filename or "recording.webm")

    if result.get('error'):
        return jsonify({'error': result['error']}), 500

    return jsonify({'text': result['text']})


@app.route('/images/<filename>')
def serve_image(filename):
    return send_from_directory('static/images', filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
