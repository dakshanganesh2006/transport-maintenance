# backend/models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'Users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('Admin', 'Manager', 'Mechanic', 'Inspector'), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)

class Vehicle(db.Model):
    __tablename__ = 'Vehicles'
    id = db.Column(db.Integer, primary_key=True)
    fleet_number = db.Column(db.String(20), unique=True, nullable=False)
    vehicle_type = db.Column(db.Enum('Bus', 'Train', 'Tram'), nullable=False)
    status = db.Column(db.Enum('Active', 'Maintenance', 'Decommissioned'), default='Active')
    last_service_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "fleet_number": self.fleet_number,
            "vehicle_type": self.vehicle_type,
            "status": self.status,
            "last_service_date": str(self.last_service_date) if self.last_service_date else None
        }

class Mechanic(db.Model):
    __tablename__ = 'Mechanics'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('Users.id'), nullable=False)
    specialization = db.Column(db.String(100))
    certification_level = db.Column(db.String(50))
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "specialization": self.specialization,
            "certification_level": self.certification_level
        }