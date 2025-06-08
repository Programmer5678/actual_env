import pytest
from api.main import app
from fastapi.testclient import TestClient
from api.dependencies import Dependencies, get_dependencies

def override_get_dependencies():
    return Dependencies(file_version_dir="file_version_dir_test", db_name="cdb_test")

app.dependency_overrides[get_dependencies] = override_get_dependencies

@pytest.fixture
def client():
    return TestClient(app)


