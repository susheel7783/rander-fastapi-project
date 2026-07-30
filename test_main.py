from fastapi.testclient import TestClient
from main import app

# TestClient is a class provided by FastAPI that allows you to simulate HTTP requests to your FastAPI application for testing purposes. It provides methods like get, post, put, delete, etc., to send requests to the application and receive responses.
client = TestClient(app)

#Test Home API
def test_home():
    response = client.get("/pytest2")
    #Status code check
    assert response.status_code == 200
    #Response data check
    assert response.json() == {"message":"Hello Hari"}

#Test ADD API
def test_add():
    response = client.get("/add?a=5&b=3")

    assert response.status_code == 200
    assert response.json() == {"result": 8}

# assert used to check the expected output with the actual output. If the assertion fails, it will raise an AssertionError and the test will be marked as failed.

# for testing run pytest in another terminal and it will automatically detect the test_main.py file and run the tests. 