# backend/app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import datetime
import os
from blockchain import TransportBlockchain
from routes.vehicles import vehicle_bp
from routes.reports import reports_bp
from auth import token_required

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = 'production_enterprise_secret_key_change_in_env'

# ---------------------------------------------------------
# DATABASE CONFIGURATION
# ---------------------------------------------------------
db_url = os.environ.get('DATABASE_URL', 'sqlite:///transport_maintenance.db')

if db_url and db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

from models import db 
db.init_app(app)

with app.app_context():
    db.create_all()

# ---------------------------------------------------------
# BLOCKCHAIN INITIALIZATION
# ---------------------------------------------------------
system_blockchain = TransportBlockchain()

app.register_blueprint(vehicle_bp)
app.register_blueprint(reports_bp)

# ---------------------------------------------------------
# AUTHENTICATION & MAINTENANCE ROUTES
# ---------------------------------------------------------
@app.route('/api/auth/login', methods=['POST'])
def login():
    auth = request.get_json()
    if auth and auth.get('username') == 'admin' and auth.get('password') == 'password123':
        token = jwt.encode({
            'username': auth.get('username'),
            'role': 'Admin',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=12)
        }, app.config['SECRET_KEY'], algorithm="HS256")
        return jsonify({'token': token})
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/api/maintenance/record', methods=['POST'])
@token_required
def record_maintenance(current_user):
    data = request.get_json()
    if not all(k in data for k in ("vehicle_id", "mechanic_id", "description")):
        return jsonify({"error": "Missing required fields"}), 400

    maintenance_payload = {
        "vehicle_id": data['vehicle_id'],
        "mechanic_id": data['mechanic_id'],
        "description": data['description'],
        "authorized_by": current_user
    }
    new_block = system_blockchain.add_block(maintenance_payload)
    
    return jsonify({
        "message": "Maintenance recorded securely on ledger.",
        "block_hash": new_block.hash,
        "previous_hash": new_block.previous_hash
    }), 201

# ---------------------------------------------------------
# BLOCKCHAIN ROUTES
# ---------------------------------------------------------
@app.route('/api/blockchain/verify', methods=['GET'])
@token_required
def verify_ledger(current_user):
    is_valid = system_blockchain.is_chain_valid()
    return jsonify({
        "status": "Secure" if is_valid else "Compromised",
        "chain_length": len(system_blockchain.chain),
        "is_valid": is_valid
    }), 200

@app.route('/api/blockchain/chain', methods=['GET'])
@token_required
def get_chain(current_user):
    """Returns the full blockchain for UI visualization."""
    chain_data = []
    for block in system_blockchain.chain:
        chain_data.append({
            'index': block.index,
            'timestamp': block.timestamp,
            'maintenance_data': block.maintenance_data,
            'previous_hash': block.previous_hash,
            'hash': block.hash
        })
    return jsonify({
        'length': len(chain_data),
        'chain': chain_data
    }), 200

@app.route('/api/blockchain/validate', methods=['GET'])
@token_required
def validate_chain(current_user):
    """Forces an integrity check on the ledger."""
    is_valid = system_blockchain.is_chain_valid()
    return jsonify({
        'is_valid': is_valid,
        'message': 'Blockchain is mathematically secure and intact.' if is_valid else 'CRITICAL: Data tampering detected in the ledger!'
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)