import sys
import os
import json
import pytest

# Add the absolute path to 'src' to sys.path
src_path = '/Users/namanjoshi/Workplace/AI-Powered-Customer-Analytics-And-Retention-Platform/Main/src'
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Print the sys.path to check if 'src' is now in the path
print(sys.path)

# Now import the Flask app from the correct path
from  src.api.predict_api import app # Import Flask app from the src directory

@pytest.fixture
def client():
    """Fixture to create a test client for making requests to the app"""
    with app.test_client() as client:
        yield client

def test_home(client):
    """Test the home route"""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Customer Churn Prediction API" in response.data

def test_predict_success(client):
    """Test a successful prediction"""
    test_data = {"features": [25, 1, 50.5, 1, 0, 1, 0, 1, 1, 0]}
    response = client.post("/predict", data=json.dumps(test_data), content_type="application/json")
    assert response.status_code == 200
    data = response.get_json()
    assert "churn_probability" in data
    assert "churn_prediction" in data

def test_predict_missing_data(client):
    """Test prediction with missing features"""
    response = client.post("/predict", data=json.dumps({}), content_type="application/json")
    assert response.status_code == 400  # Expecting bad request

def test_predict_invalid_data(client):
    """Test prediction with invalid data type (e.g., non-numeric values in 'features')"""
    test_data = {"features": "invalid_input"}  # Invalid input type
    response = client.post("/predict", data=json.dumps(test_data), content_type="application/json")
    assert response.status_code == 400  # Should return bad request error

def test_predict_invalid_features_length(client):
    """Test prediction with an incorrect number of features"""
    test_data = {"features": [25, 1, 50.5, 1]}  # Wrong length of features
    response = client.post("/predict", data=json.dumps(test_data), content_type="application/json")
    assert response.status_code == 400  # Expecting bad request error for incorrect feature length

def test_predict_empty_features(client):
    """Test prediction with an empty 'features' list"""
    test_data = {"features": []}  # Empty list of features
    response = client.post("/predict", data=json.dumps(test_data), content_type="application/json")
    assert response.status_code == 400  # Expecting bad request error
