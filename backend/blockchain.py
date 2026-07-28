# backend/blockchain.py
import hashlib
import json
from time import time

class Block:
    def __init__(self, index, timestamp, maintenance_data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.maintenance_data = maintenance_data # Dictionary of vehicle/mechanic details
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "maintenance_data": self.maintenance_data,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

class TransportBlockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, time(), {"info": "Genesis Block - Transport System Initiated"}, "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, maintenance_data):
        latest_block = self.get_latest_block()
        new_block = Block(
            index=len(self.chain),
            timestamp=time(),
            maintenance_data=maintenance_data,
            previous_hash=latest_block.hash
        )
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            if current_block.hash != current_block.calculate_hash():
                return False
            if current_block.previous_hash != previous_block.hash:
                return False
        return True