from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.dialects.postgresql import UUID
import uuid


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = db.Column(db.Text, nullable=False)
    usage_count = db.Column(db.Integer, nullable=False, default=0)
    is_premium = db.Column(db.Boolean, nullable=False, default=False)

    def __repr__(self):
        return f'<User {self.id}>'


class Session(db.Model):
    __tablename__ = 'sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(UUID(as_uuid=True), nullable=False, default=uuid.uuid4)
    vin = db.Column(db.Text, nullable=True)
    symptom = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f'<Session {self.id}>'


class UpgradeIntent(db.Model):
    __tablename__ = 'upgrade_intents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(UUID(as_uuid=True), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f'<UpgradeIntent {self.id}>'


class VinCache(db.Model):
    __tablename__ = 'vin_cache'
    
    vin = db.Column(db.String(17), primary_key=True)
    year = db.Column(db.String(10), nullable=True)
    make = db.Column(db.String(100), nullable=True)
    model = db.Column(db.String(100), nullable=True)
    manufacturer = db.Column(db.String(200), nullable=True)
    vehicle_type = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f'<VinCache {self.vin}>'
    
    def to_dict(self):
        return {
            'vin': self.vin,
            'year': self.year,
            'make': self.make,
            'model': self.model,
            'manufacturer': self.manufacturer,
            'vehicle_type': self.vehicle_type
        }
