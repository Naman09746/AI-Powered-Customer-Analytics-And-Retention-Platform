#!/bin/bash

echo "🔹 Test Case 1: Likely to Stay (Churn = 0)"
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" \
     -d '{"features": [30, 0, 65.0, 0, 1, 1, 0, 1, 1, 1]}'

echo -e "\n-------------------------\n"

echo "🔹 Test Case 2: Likely to Churn (Churn = 1)"
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" \
     -d '{"features": [22, 1, 20.5, 1, 0, 0, 1, 0, 0, 1]}'

echo -e "\n-------------------------\n"

echo "🔹 Test Case 3: Borderline Case"
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" \
     -d '{"features": [40, 1, 45.3, 1, 1, 1, 1, 1, 0, 0]}'

echo -e "\n-------------------------\n"

echo "🔹 Test Case 4: Invalid Input (Missing Features)"
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" \
     -d '{"features": [30, 1, 50.0, 0]}'

echo -e "\n-------------------------\n"

echo "🔹 Test Case 5: Edge Case (All Zeros)"
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" \
     -d '{"features": [0, 0, 0.0, 0, 0, 0, 0, 0, 0, 0]}'

echo -e "\n✅ All test cases executed!"
