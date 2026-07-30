from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
def test_health(): assert client.get('/health').json() == {'status':'healthy'}
def test_project_is_tenant_scoped():
    tenant = str(uuid4()); headers={'X-Tenant-ID':tenant}
    created = client.post('/api/v1/projects',headers=headers,json={'name':'RAG assistant','description':'Secure knowledge assistant'})
    assert created.status_code == 201
    assert len(client.get('/api/v1/projects',headers=headers).json()) == 1
    assert client.get('/api/v1/projects',headers={'X-Tenant-ID':str(uuid4())}).json() == []
def test_completion_requires_tenant():
    assert client.post('/api/v1/playground/completions',json={'prompt':'hello','model':'gpt-4o-mini'}).status_code == 422
