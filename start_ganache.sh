#!/bin/bash
# Start Ganache local blockchain
# This script starts a local Ethereum blockchain for development

echo "🚀 Starting Ganache Local Blockchain..."
echo "========================================"
echo ""
echo "Network ID: 5777"
echo "Port: 7545"
echo "Accounts: 10"
echo ""
echo "Press Ctrl+C to stop"
echo ""

ganache-cli \
  --port 7545 \
  --networkId 5777 \
  --accounts 10 \
  --defaultBalanceEther 1000 \
  --gasLimit 8000000 \
  --gasPrice 20000000000

echo ""
echo "✅ Ganache stopped"

