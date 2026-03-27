#!/bin/bash

# Base URL
URL="http://localhost:8080/api/gpio"

echo "Testing GET /api/gpio (Read all pins)..."
curl -s -X GET "$URL" | python3 -m json.tool
echo "---------------------------------------------------"

# Output Pin to test (using BCM 14 / Physical 8)
PIN=14

echo "Testing POST /api/gpio/$PIN (Turn ON)..."
curl -s -X POST -H "Content-Type: application/json" -d '{"state": 1}' "$URL/$PIN" | python3 -m json.tool
echo "---------------------------------------------------"

echo "Waiting 2 seconds..."
sleep 2

echo "Testing POST /api/gpio/$PIN (Turn OFF)..."
curl -s -X POST -H "Content-Type: application/json" -d '{"state": 0}' "$URL/$PIN" | python3 -m json.tool
echo "---------------------------------------------------"
