import pytest
from api.main import app
from fastapi.testclient import TestClient
from get_file_version_dir import get_file_version_dir


def override_get_file_version_dir():
    return "/jude"

# app.dependency_overrides[get_file_version_dir] = override_get_file_version_dir

@pytest.fixture
def client():
    print("Hey! override: " , app.dependency_overrides)
    return TestClient(app)


