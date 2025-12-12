#!/usr/bin/env python3
"""
Blockchain Gateway
Handles communication between IoT sensors and blockchain smart contract
Includes retry logic, error handling, and performance monitoring
"""

import json
import time
import os
from pathlib import Path
from web3 import Web3
from web3.exceptions import ContractLogicError, TimeExhausted
from dotenv import load_dotenv
from .utils import format_reading, validate_reading, check_thresholds

load_dotenv()

class BlockchainGateway:
    def __init__(self, max_retries=3, retry_delay=2):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Load configuration
        self.blockchain_url = os.getenv('BLOCKCHAIN_URL', 'http://127.0.0.1:7545')
        self.contract_address = os.getenv('CONTRACT_ADDRESS')
        self.private_key = os.getenv('PRIVATE_KEY')
        self.account_address = os.getenv('ACCOUNT_ADDRESS')
        
        # Use default Ganache account if not configured
        if not self.private_key or not self.account_address:
            print("⚠️  Using default Ganache account")
            self.private_key = "0xbd0b3ccce2223ee80d5d0476e8fdc0005c71531f741b1ec333e88c0d786fc319"
            self.account_address = "0x257875B07714C10354B0dF6599B9e77adB7De6ba"
        
        # Initialize Web3
        self.w3 = Web3(Web3.HTTPProvider(self.blockchain_url))
        
        if not self.w3.is_connected():
            raise Exception(f"Failed to connect to blockchain at {self.blockchain_url}")
        
        # Load contract
        self._load_contract()
        
        print(f"✅ Blockchain Gateway initialized")
        print(f"   Network: {self.blockchain_url}")
        print(f"   Account: {self.account_address}")
        print(f"   Contract: {self.contract_address}")
    
    def _load_contract(self):
        """Load smart contract ABI and create contract instance"""
        deployment_file = Path(__file__).parent.parent / "blockchain" / "build" / "deployment.json"
        
        if not deployment_file.exists():
            raise Exception(f"Deployment file not found: {deployment_file}\nPlease run blockchain/deploy.py first")
        
        with open(deployment_file, 'r') as f:
            deployment_data = json.load(f)
        
        self.contract_address = deployment_data['contract_address']
        abi = deployment_data['abi']
        
        # Create contract instance
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(self.contract_address),
            abi=abi
        )
    
    def send_reading(self, reading):
        """
        Send sensor reading to blockchain with retry logic
        Returns transaction data including hash, block number, gas used, latency
        """
        # Validate reading
        is_valid, error_msg = validate_reading(reading)
        if not is_valid:
            raise ValueError(f"Invalid reading: {error_msg}")
        
        # Check thresholds (for local alerts)
        alerts = check_thresholds(reading)
        if alerts:
            for alert in alerts:
                print(f"⚠️  ALERT [{alert['severity']}]: {alert['message']}")
        
        # Format for contract
        formatted = format_reading(reading)
        
        # Send with retry logic
        for attempt in range(self.max_retries):
            try:
                start_time = time.time()
                
                # Build transaction
                nonce = self.w3.eth.get_transaction_count(self.account_address)
                
                transaction = self.contract.functions.recordReading(
                    formatted['temperature'],
                    formatted['humidity'],
                    formatted['light'],
                    formatted['vibration'],
                    formatted['timestamp'],
                    formatted['hash']
                ).build_transaction({
                    'from': self.account_address,
                    'nonce': nonce,
                    'gas': 500000,
                    'gasPrice': self.w3.eth.gas_price
                })
                
                # Sign transaction
                signed_txn = self.w3.eth.account.sign_transaction(
                    transaction,
                    private_key=self.private_key
                )
                
                # Send transaction
                tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
                
                # Wait for receipt
                tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
                
                end_time = time.time()
                latency_ms = int((end_time - start_time) * 1000)
                
                # Check for events (alerts from contract)
                if tx_receipt['logs']:
                    self._process_events(tx_receipt)
                
                return {
                    'tx_hash': tx_hash.hex(),
                    'block_number': tx_receipt['blockNumber'],
                    'gas_used': tx_receipt['gasUsed'],
                    'latency_ms': latency_ms,
                    'status': 'success'
                }
                
            except (ContractLogicError, TimeExhausted) as e:
                print(f"⚠️  Attempt {attempt + 1}/{self.max_retries} failed: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    raise Exception(f"Failed to send reading after {self.max_retries} attempts: {e}")
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                raise
    
    def _process_events(self, tx_receipt):
        """Process events from transaction receipt"""
        try:
            # Get ReadingRecorded event
            reading_event = self.contract.events.ReadingRecorded().process_receipt(tx_receipt)
            for event in reading_event:
                print(f"📝 Reading recorded on blockchain - ID: {event['args']['id']}")
            
            # Get AlertTriggered events
            alert_events = self.contract.events.AlertTriggered().process_receipt(tx_receipt)
            for event in alert_events:
                print(f"🚨 BLOCKCHAIN ALERT: {event['args']['alertType']} - {event['args']['message']}")
        except Exception as e:
            # Events processing is optional
            pass
    
    def get_reading(self, reading_id):
        """Retrieve a reading from blockchain"""
        try:
            reading = self.contract.functions.getReading(reading_id).call()
            return {
                'id': reading[0],
                'temperature': reading[1] / 10,  # Unscale
                'humidity': reading[2] / 10,
                'light': reading[3],
                'vibration': reading[4],
                'timestamp': reading[5],
                'hash': reading[6],
                'device': reading[7],
                'block_number': reading[8],
                'block_timestamp': reading[9]
            }
        except Exception as e:
            raise Exception(f"Failed to retrieve reading {reading_id}: {e}")
    
    def get_latest_readings(self, count=20):
        """Get latest N readings from blockchain"""
        try:
            reading_ids = self.contract.functions.getLatestReadings(count).call()
            readings = []
            for reading_id in reading_ids:
                try:
                    reading = self.get_reading(reading_id)
                    readings.append(reading)
                except:
                    pass
            return readings
        except Exception as e:
            print(f"⚠️  Error getting latest readings: {e}")
            return []
    
    def get_total_readings(self):
        """Get total number of readings on blockchain"""
        try:
            return self.contract.functions.getTotalReadings().call()
        except Exception as e:
            print(f"⚠️  Error getting total readings: {e}")
            return 0
    
    def verify_reading(self, reading_id, data_hash):
        """Verify data integrity"""
        try:
            return self.contract.functions.verifyReading(reading_id, data_hash).call()
        except Exception as e:
            print(f"⚠️  Error verifying reading: {e}")
            return False

def main():
    """Test the gateway"""
    print("Testing Blockchain Gateway...")
    
    gateway = BlockchainGateway()
    
    # Test reading
    test_reading = {
        'device_id': 'TEST-001',
        'timestamp': '2024-01-01T12:00:00',
        'temperature': 5.5,
        'humidity': 45.0,
        'light': 0,
        'vibration': 5.0,
        'hash': 'test_hash_123'
    }
    
    print("\nSending test reading...")
    result = gateway.send_reading(test_reading)
    print(f"✅ Success: {result}")
    
    print(f"\nTotal readings on blockchain: {gateway.get_total_readings()}")

if __name__ == "__main__":
    main()

