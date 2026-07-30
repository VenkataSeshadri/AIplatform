from contextlib import asynccontextmanager
from uuid import UUID, uuid4
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

PROJECTS: dict[UUID, dict] = {}

class TenantContext(BaseModel): tenant_id: UUID
class ProjectCreate(BaseModel): name: str = Field(min_length=2,max_length=120); description: str = Field(min_length=1,max_length=500)
class Project(ProjectCreate): id: UUID; status: str = 'DRAFT'
class CompletionRequest(BaseModel): prompt: str = Field(min_length=1,max_length=12000); model: str
class CompletionResponse(BaseModel): output: str; model: str

def tenant_context(x_tenant_id: str = Header(...)) -> TenantContext:
    try: return TenantContext(tenant_id=UUID(x_tenant_id))
    except ValueError: raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='X-Tenant-ID must be a UUID')

@asynccontextmanager
async def lifespan(_: FastAPI):
    yield

app = FastAPI(title='AI Platform API',version='0.1.0',lifespan=lifespan)

@app.get('/health')
def health(): return {'status':'healthy'}

@app.post('/api/v1/projects',response_model=Project,status_code=201)
def create_project(request: ProjectCreate, tenant: TenantContext = Depends(tenant_context)):
    project = Project(id=uuid4(),**request.model_dump())
    PROJECTS[project.id] = {**project.model_dump(), 'tenant_id':tenant.tenant_id}
    return project

@app.get('/api/v1/projects',response_model=list[Project])
def list_projects(tenant: TenantContext = Depends(tenant_context)):
    return [Project(**item) for item in PROJECTS.values() if item['tenant_id'] == tenant.tenant_id]

@app.post('/api/v1/playground/completions',response_model=CompletionResponse)
def completion(request: CompletionRequest, _: TenantContext = Depends(tenant_context)):
    subject = request.prompt.strip()[:160]
    return CompletionResponse(model=request.model,output=f'Enterprise AI plan for: {subject}\n\n1. Define governed outcomes and measurable success criteria.\n2. Assemble approved knowledge sources with tenant isolation.\n3. Evaluate responses against safety, accuracy, and cost guardrails.\n4. Deploy behind an audited endpoint and monitor adoption.')
