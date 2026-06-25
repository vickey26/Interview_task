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