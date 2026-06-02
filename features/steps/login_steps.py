import requests
from behave import given, when, then

BASE_URL = "http://127.0.0.1:5000"

@given("the login page is available")
def step_impl(context):
    response = requests.get(f"{BASE_URL}/login")
    assert response.status_code == 200
    assert "<form" in response.text

@when("I submit valid credentials")
def step_impl(context):
    payload = {"username": "admin", "password": "password123"}
    context.response = requests.post(f"{BASE_URL}/api/login", json=payload)

@when("I submit invalid credentials")
def step_impl(context):
    payload = {"username": "admin", "password": "wrongpassword"}
    context.response = requests.post(f"{BASE_URL}/api/login", json=payload)

@then("I should receive a successful login response")
def step_impl(context):
    assert context.response.status_code == 200
    data = context.response.json()
    assert data["success"] is True
    assert data["message"] == "Login successful"

@then("I should receive an invalid credentials response")
def step_impl(context):
    assert context.response.status_code == 401
    data = context.response.json()
    assert data["success"] is False
    assert data["message"] == "Invalid credentials"
