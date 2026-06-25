**Languages used
Python

** how to run the csv comparison tool
"""
cd "c:\Users\Vignesh\OneDrive\Documents\Interview_task\CSV_header_comparison_tool"
python compare_headers.py "expected_orders.csv" "actual_orders.csv"
"""

** command to run the test cases
"""
cd "c:\Users\Vignesh\OneDrive\Documents\Interview_task\CSV_header_comparison_tool"
python test_compare_headers.py
"""

*** SQL answers
-- SQL Task 1 — Price Changes
-- Find products whose price changed from yesterday to today
SELECT 
    t.product_id,
    t.product_name,
    y.price AS old_price,
    t.price AS new_price
FROM products_today t
INNER JOIN products_yesterday y
    ON t.product_id = y.product_id
WHERE t.price != y.price
ORDER BY t.product_id;

-- SQL Task 2 — New Products
-- Find products that are new today (exist in today but not yesterday)
SELECT 
    t.product_id,
    t.product_name,
    t.price,
    t.status
FROM products_today t
LEFT JOIN products_yesterday y
    ON t.product_id = y.product_id
WHERE y.product_id IS NULL
ORDER BY t.product_id;

-- SQL Task 3 — Missing Products
-- Find products that existed yesterday but are missing today
SELECT 
    y.product_id,
    y.product_name,
    y.price,
    y.status
FROM products_yesterday y
LEFT JOIN products_today t
    ON y.product_id = t.product_id
WHERE t.product_id IS NULL
ORDER BY y.product_id;

-- SQL Task 4 — Status Changes
-- Find products whose status changed from yesterday to today
SELECT 
    t.product_id,
    t.product_name,
    y.status AS old_status,
    t.status AS new_status
FROM products_today t
INNER JOIN products_yesterday y
    ON t.product_id = y.product_id
WHERE t.status != y.status
ORDER BY t.product_id;

*** API Answers
**using robot framework
*** Settings ***
Library    RequestsLibrary

*** Test Cases ***
Verify Order Is Paid
    Create Session    api    https://api.example.com

    ${response}=    GET On Session
    ...    api
    ...    /api/orders/ORD-1001

    Status Should Be    200    ${response}

    ${json}=    Set Variable    ${response.json()}

    Should Be Equal    ${json["status"]}    PAID

**using python

import requests

def test_get_order_details():
    # Arrange
    base_url = "https://api.example.com"
    order_id = "ORD-1001"

    # Act
    response = requests.get(f"{base_url}/api/orders/{order_id}")

    # Assert
    assert response.status_code == 200

    response_json = response.json()
    assert response_json["status"] == "PAID"

    print("Test Passed!")

test_get_order_details()

*** AI usage statements
Used ICEPOT framework with iterative prompting to complete all the task. Reviewed the results once it has generated the output

*** Prompt used for csv header comparison tool:
Context:
As a Senior Test Engineer who has 7 years of experience with python you have the @file:Files_to_compare  as context
Instructions:
Create a small command-line tool that compares the headers of two CSV files.
You may use:
Python
Do not use a heavy CSV parsing library for this exercise. The input is intentionally simple.
Coding Task 1 — Header Comparison
Write a script/program that:
1. Accepts two CSV file paths as input.
2. Reads only the first row from each file.
3. Splits the first row into headers.
4. Trims whitespace around each header.
5. Compares the two header lists.
6. Prints:
- headers only in the expected file
- headers only in the actual file
- headers present in both files
- whether the common headers appear in the same relative order
Example command for Python:
python compare_headers.py expected_orders.csv actual_orders.csv

Expected Console Output
The exact formatting is flexible, but the output should clearly show something like:
Only in expected_orders.csv:
amount
created_at
country
Only in actual_orders.csv:
total_amount
processed_at
country_code
Common headers:
order_id
customer_id
currency
status
Common headers in same relative order:
true

*** Prompt used for SQL task
Context:
   As a Senior Test Engineer who has 7 years of experience with SQL you have the @file:SQL_tables_for_context  as context
Instructions:
SQL Task 1 — Price Changes
Write a SQL query to find products whose price changed from yesterday to today.
Expected output columns:
product_id, product_name, old_price, new_price
