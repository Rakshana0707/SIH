import hashlib
import json
import time
from datetime import datetime

class Block:
    def __init__(self, index, transactions, timestamp, previous_hash):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()
    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty):
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        print(f"Block mined: {self.hash}")

class TouristBlockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 2
        self.pending_transactions = []
        self.mining_reward = 10

    def create_genesis_block(self):
        return Block(0, [], time.time(), "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_transaction(self, transaction):
        self.pending_transactions.append(transaction)

    def mine_pending_transactions(self):
        block = Block(
            len(self.chain),
            self.pending_transactions,
            time.time(),
            self.get_latest_block().hash
        )
        block.mine_block(self.difficulty)
        self.chain.append(block)
        self.pending_transactions = []

    def create_tourist_id(self, tourist_data):
        """Create a blockchain-based digital tourist ID"""
        transaction = {
            "type": "TOURIST_REGISTRATION",
            "data": {
                "name": tourist_data["name"],
                "passport": tourist_data["passport"],
                "phone": tourist_data["phone"],
                "emergency_contact": tourist_data["emergency_contact"],
                "itinerary": tourist_data["itinerary"],
                "registration_time": datetime.now().isoformat(),
                "valid_until": tourist_data.get("valid_until", "2024-12-31")
            },
            "timestamp": time.time()
        }
        
        # Generate unique tourist ID
        tourist_id = hashlib.sha256(
            f"{tourist_data['passport']}{tourist_data['name']}{time.time()}".encode()
        ).hexdigest()[:16]
        
        transaction["tourist_id"] = tourist_id
        self.add_transaction(transaction)
        self.mine_pending_transactions()
        
        return tourist_id

    def log_location_update(self, tourist_id, location_data):
        """Log location updates on blockchain"""
        transaction = {
            "type": "LOCATION_UPDATE",
            "tourist_id": tourist_id,
            "data": {
                "latitude": location_data["lat"],
                "longitude": location_data["lng"],
                "timestamp": datetime.now().isoformat(),
                "zone_alerts": location_data.get("alerts", [])
            }
        }
        
        self.add_transaction(transaction)
        return True

    def log_incident(self, tourist_id, incident_data):
        """Log security incidents on blockchain"""
        transaction = {
            "type": "SECURITY_INCIDENT",
            "tourist_id": tourist_id,
            "data": {
                "incident_type": incident_data["type"],
                "location": incident_data["location"],
                "description": incident_data["description"],
                "timestamp": datetime.now().isoformat(),
                "status": "ACTIVE"
            }
        }
        
        self.add_transaction(transaction)
        self.mine_pending_transactions()
        return True

    def verify_tourist_id(self, tourist_id):
        """Verify if tourist ID exists in blockchain"""
        for block in self.chain:
            for transaction in block.transactions:
                if (transaction.get("type") == "TOURIST_REGISTRATION" and 
                    transaction.get("tourist_id") == tourist_id):
                    return {
                        "valid": True,
                        "data": transaction["data"],
                        "block_index": block.index
                    }
        return {"valid": False}

    def get_tourist_history(self, tourist_id):
        """Get complete history of a tourist from blockchain"""
        history = []
        for block in self.chain:
            for transaction in block.transactions:
                if transaction.get("tourist_id") == tourist_id:
                    history.append({
                        "block_index": block.index,
                        "transaction": transaction,
                        "block_hash": block.hash
                    })
        return history

    def is_chain_valid(self):
        """Validate the blockchain integrity"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            if current_block.hash != current_block.calculate_hash():
                return False
            
            if current_block.previous_hash != previous_block.hash:
                return False
        
        return True

# Example usage and testing
if __name__ == "__main__":
    # Initialize blockchain
    tourist_blockchain = TouristBlockchain()
    
    # Register a tourist
    tourist_data = {
        "name": "John Doe",
        "passport": "AB1234567",
        "phone": "+91-9876543210",
        "emergency_contact": "+91-9876543211",
        "itinerary": "Guwahati -> Kaziranga -> Shillong",
        "valid_until": "2024-06-30"
    }
    
    tourist_id = tourist_blockchain.create_tourist_id(tourist_data)
    print(f"Tourist ID created: {tourist_id}")
    
    # Log location update
    location_data = {
        "lat": 26.1445,
        "lng": 91.7362,
        "alerts": ["Entering medium risk zone"]
    }
    tourist_blockchain.log_location_update(tourist_id, location_data)
    
    # Log incident
    incident_data = {
        "type": "PANIC_BUTTON",
        "location": "26.1445,91.7362",
        "description": "Emergency assistance requested"
    }
    tourist_blockchain.log_incident(tourist_id, incident_data)
    
    # Verify tourist ID
    verification = tourist_blockchain.verify_tourist_id(tourist_id)
    print(f"Tourist verification: {verification}")
    
    # Get tourist history
    history = tourist_blockchain.get_tourist_history(tourist_id)
    print(f"Tourist history: {len(history)} transactions")
    
    # Validate blockchain
    print(f"Blockchain valid: {tourist_blockchain.is_chain_valid()}")
    
    # Print blockchain info
    print(f"Blockchain length: {len(tourist_blockchain.chain)} blocks")
    for i, block in enumerate(tourist_blockchain.chain):
        print(f"Block {i}: {len(block.transactions)} transactions, Hash: {block.hash[:16]}...")