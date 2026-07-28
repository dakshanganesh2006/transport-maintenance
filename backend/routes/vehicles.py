# backend/routes/vehicles.py
from flask import Blueprint, request, jsonify
from models import db, Vehicle
from auth import token_required

vehicle_bp = Blueprint('vehicles', __name__)

@vehicle_bp.route('/api/vehicles', methods=['GET'])
@token_required
def get_vehicles(current_user):
    """Retrieve all vehicles with optional status filtering."""
    status_filter = request.args.get('status')
    
    if status_filter:
        vehicles = Vehicle.query.filter_by(status=status_filter).all()
    else:
        vehicles = Vehicle.query.all()
        
    return jsonify([v.to_dict() for v in vehicles]), 200

@vehicle_bp.route('/api/vehicles', methods=['POST'])
@token_required
def add_vehicle(current_user):
    """Register a new vehicle into the fleet."""
    data = request.get_json()
    
    # Input validation
    if not data or not data.get('fleet_number') or not data.get('vehicle_type'):
        return jsonify({'error': 'Fleet number and vehicle type are required.'}), 400
        
    # Check for duplicates
    if Vehicle.query.filter_by(fleet_number=data['fleet_number']).first():
        return jsonify({'error': 'Fleet number already exists.'}), 409

    new_vehicle = Vehicle(
        fleet_number=data['fleet_number'],
        vehicle_type=data['vehicle_type'],
        status=data.get('status', 'Active')
    )
    
    db.session.add(new_vehicle)
    db.session.commit()
    
    return jsonify({'message': 'Vehicle added successfully', 'vehicle': new_vehicle.to_dict()}), 201

@vehicle_bp.route('/api/vehicles/<int:id>', methods=['PUT'])
@token_required
def update_vehicle(current_user, id):
    """Update vehicle status or details."""
    vehicle = Vehicle.query.get_or_404(id)
    data = request.get_json()
    
    if 'status' in data:
        vehicle.status = data['status']
    if 'vehicle_type' in data:
        vehicle.vehicle_type = data['vehicle_type']
        
    db.session.commit()
    return jsonify({'message': 'Vehicle updated successfully', 'vehicle': vehicle.to_dict()}), 200