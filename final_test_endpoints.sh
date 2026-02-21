#!/bin/bash

BASE_URL="http://127.0.0.1:8000"
TIMESTAMP=$(date +%s)
PHONE_NUMBER=$((1000000000 + TIMESTAMP % 9000000000))

echo "==================================
"
echo "FINAL API ENDPOINT TESTING"
echo "=================================="
echo ""

# Test 1: Register Customer
echo "Test 1: POST /register - Register new customer"
echo "----------------------------------------"
curl -s -X POST $BASE_URL/register \
  -H "Content-Type: application/json" \
  -d "{
    \"first_name\": \"FinalTest\",
    \"last_name\": \"User\",
    \"age\": 32,
    \"monthly_income\": 90000,
    \"phone_number\": $PHONE_NUMBER
  }"
echo -e "\n\n"

# Test 2: Check Eligibility - Good Credit Customer
echo "Test 2: POST /check-eligibility - Customer with good credit"
echo "----------------------------------------"
curl -s -X POST $BASE_URL/check-eligibility \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 108,
    "loan_amount": 200000,
    "interest_rate": 10,
    "tenure": 12
  }'
echo -e "\n\n"

# Test 3: Check Eligibility - High EMI Ratio
echo "Test 3: POST /check-eligibility - Customer with high EMI ratio"
echo "----------------------------------------"
curl -s -X POST $BASE_URL/check-eligibility \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 500000,
    "interest_rate": 10,
    "tenure": 24
  }'
echo -e "\n\n"

# Test 4: Create Loan - Approved
echo "Test 4: POST /create-loan - Create approved loan"
echo "----------------------------------------"
curl -s -X POST $BASE_URL/create-loan \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 108,
    "loan_amount": 200000,
    "interest_rate": 10,
    "tenure": 12
  }'
echo -e "\n\n"

# Test 5: Create Loan - Rejected (Low Credit)
echo "Test 5: POST /create-loan - Attempt to create loan for customer with low credit"
echo "----------------------------------------"
curl -s -X POST $BASE_URL/create-loan \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 103,
    "loan_amount": 300000,
    "interest_rate": 10,
    "tenure": 12
  }'
echo -e "\n\n"

# Test 6: View Specific Loan
echo "Test 6: GET /view-loan/<loan_id> - View specific loan"
echo "----------------------------------------"
curl -s -X GET $BASE_URL/view-loan/1
echo -e "\n\n"

# Test 7: View All Loans for Customer
echo "Test 7: GET /view-loans/<customer_id> - View all loans for customer"
echo "----------------------------------------"
curl -s -X GET $BASE_URL/view-loans/1
echo -e "\n\n"

# Test 8: View Loans for Customer with Multiple Loans
echo "Test 8: GET /view-loans/<customer_id> - Customer with multiple loans"
echo "----------------------------------------"
curl -s -X GET $BASE_URL/view-loans/108
echo -e "\n\n"

echo "=================================="
echo "ALL TESTS COMPLETED"
echo "=================================="
