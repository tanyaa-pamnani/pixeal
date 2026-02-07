from web3 import Web3
import json
import hashlib
from datetime import datetime
import os 
from dotenv import load_dotenv

load_dotenv()

class BlockchainService:
    def __init__(self):
        # Load configuration
        self.ALCHEMY_URL = os.getenv('ALCHEMY_URL')
        self.PRIVATE_KEY = os.getenv('PRIVATE_KEY')
        
        # Load contract details
        with open('contract_address.txt', 'r') as f:
            self.contract_address = f.read().strip()
        
        with open('contract_abi.json', 'r') as f:
            self.contract_abi = json.load(f)
        
        # Connect to Web3
        self.web3 = Web3(Web3.HTTPProvider(self.ALCHEMY_URL))
        self.account = self.web3.eth.account.from_key(self.PRIVATE_KEY)
        
        # Create contract instance
        self.contract = self.web3.eth.contract(
            address=self.contract_address,
            abi=self.contract_abi
        )
    
    def calculate_image_hash(self, image_bytes):
        """Calculate SHA-256 hash of image"""
        return hashlib.sha256(image_bytes).hexdigest()
    
    def register_image(self, image_hash, tag_id):
        """Register image on blockchain"""
        try:
            # Build transaction
            transaction = self.contract.functions.registerImage(
                image_hash, 
                tag_id
            ).build_transaction({
                'from': self.account.address,
                'nonce': self.web3.eth.get_transaction_count(self.account.address),
                'gas': 500000,
                'gasPrice': self.web3.eth.gas_price*2
            })
            
            # Sign and send
            signed_txn = self.account.sign_transaction(transaction)
            tx_hash = self.web3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            # Wait for confirmation
            tx_receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
            
            return {
                'success': True,
                'transaction_hash': self.web3.to_hex(tx_hash),
                'block_number': tx_receipt['blockNumber'],
                'gas_used': tx_receipt['gasUsed']
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_image_details(self, image_hash):
        """Retrieve image details from blockchain"""
        try:
            result = self.contract.functions.getImage(image_hash).call()
            
            if result[0]:  # If image exists
                return {
                    'found': True,
                    'image_hash': result[0],
                    'tag_id': result[1],
                    'owner': result[2],
                    'timestamp': result[3],
                    'registered_date': datetime.fromtimestamp(result[3]).strftime('%Y-%m-%d %H:%M:%S')
                }
            else:
                return {'found': False}
        except Exception as e:
            return {
                'found': False,
                'error': str(e)
            }
    
    def is_registered(self, image_hash):
        """Check if image is registered"""
        try:
            return self.contract.functions.isRegistered(image_hash).call()
        except:
            return False
    
    def get_total_images(self):
        """Get total registered images"""
        try:
            return self.contract.functions.getTotalImages().call()
        except:
            return 0
