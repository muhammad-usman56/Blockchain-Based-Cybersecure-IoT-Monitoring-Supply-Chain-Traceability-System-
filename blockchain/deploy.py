#!/usr/bin/env python3
"""
Blockchain Smart Contract Deployment Script
Deploys SupplyChainSensorLogger to Ganache or testnet
"""

import json
import sys
import os
from pathlib import Path
from web3 import Web3
from solcx import compile_standard, install_solc
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Load environment variables
load_dotenv()

def compile_contract():
    """Compile the Solidity smart contract"""
    print("📦 Installing Solidity compiler...")
    install_solc('0.8.0')
    
    contract_path = Path(__file__).parent / "contracts" / "SupplyChainLogger.sol"
    
    print(f"📄 Reading contract from: {contract_path}")
    with open(contract_path, 'r') as file:
        contract_source = file.read()
    
    print("🔨 Compiling contract...")
    compiled_sol = compile_standard(
        {
            "language": "Solidity",
            "sources": {"SupplyChainLogger.sol": {"content": contract_source}},
            "settings": {
                "outputSelection": {
                    "*": {
                        "*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]
                    }
                }
            },
        },
        solc_version="0.8.0",
    )
    
    # Save compiled contract
    output_dir = Path(__file__).parent / "build"
    output_dir.mkdir(exist_ok=True)
    
    with open(output_dir / "SupplyChainLogger.json", 'w') as f:
        json.dump(compiled_sol, f, indent=2)
    
    print("✅ Contract compiled successfully!")
    return compiled_sol

def deploy_contract(compiled_sol, blockchain_url, private_key, account_address):
    """Deploy the compiled contract to blockchain"""
    print(f"\n🌐 Connecting to blockchain: {blockchain_url}")
    w3 = Web3(Web3.HTTPProvider(blockchain_url))
    
    if not w3.is_connected():
        raise Exception("❌ Failed to connect to blockchain!")
    
    print(f"✅ Connected! Chain ID: {w3.eth.chain_id}")
    print(f"📍 Deploying from account: {account_address}")
    
    # Get contract data
    contract_data = compiled_sol['contracts']['SupplyChainLogger.sol']['SupplyChainSensorLogger']
    bytecode = contract_data['evm']['bytecode']['object']
    abi = contract_data['abi']
    
    # Create contract
    Contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    
    # Get nonce
    nonce = w3.eth.get_transaction_count(account_address)
    
    # Build transaction
    print("🔨 Building deployment transaction...")
    transaction = Contract.constructor().build_transaction({
        'from': account_address,
        'nonce': nonce,
        'gas': 3000000,
        'gasPrice': w3.eth.gas_price
    })
    
    # Sign transaction
    print("🔏 Signing transaction...")
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    
    # Send transaction
    print("📤 Sending deployment transaction...")
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    
    print(f"⏳ Waiting for transaction receipt... (TX: {tx_hash.hex()})")
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    contract_address = tx_receipt.contractAddress
    print(f"\n🎉 Contract deployed successfully!")
    print(f"📍 Contract Address: {contract_address}")
    print(f"⛽ Gas Used: {tx_receipt.gasUsed}")
    print(f"📦 Block Number: {tx_receipt.blockNumber}")
    
    # Save deployment info
    deployment_info = {
        "contract_address": contract_address,
        "abi": abi,
        "transaction_hash": tx_hash.hex(),
        "block_number": tx_receipt.blockNumber,
        "gas_used": tx_receipt.gasUsed,
        "deployer": account_address
    }
    
    output_dir = Path(__file__).parent / "build"
    with open(output_dir / "deployment.json", 'w') as f:
        json.dump(deployment_info, f, indent=2)
    
    print(f"\n💾 Deployment info saved to: {output_dir / 'deployment.json'}")
    print(f"\n⚠️  UPDATE YOUR .env FILE:")
    print(f"CONTRACT_ADDRESS={contract_address}")
    
    return contract_address, abi

def main():
    """Main deployment function"""
    print("=" * 60)
    print("🚀 BLOCKCHAIN SMART CONTRACT DEPLOYMENT")
    print("=" * 60)
    
    # Compile contract
    compiled_sol = compile_contract()
    
    # Get configuration
    blockchain_url = os.getenv('BLOCKCHAIN_URL', 'http://127.0.0.1:7545')
    private_key = os.getenv('PRIVATE_KEY')
    account_address = os.getenv('ACCOUNT_ADDRESS')
    
    if not private_key or not account_address:
        print("\n⚠️  WARNING: No private key or account address in .env file")
        print("Using Ganache defaults for local deployment...")
        # Default Ganache first account
        private_key = "0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d"
        account_address = "0x90F8bf6A479f320ead074411a4B0e7944Ea8c9C1"
    
    # Deploy contract
    contract_address, abi = deploy_contract(
        compiled_sol,
        blockchain_url,
        private_key,
        account_address
    )
    
    print("\n" + "=" * 60)
    print("✅ DEPLOYMENT COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    main()

