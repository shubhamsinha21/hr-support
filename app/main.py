import re
import uuid
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from app.observability import initialize

# from app.demo_context import principal, Principal

from app.aws import client
from app.config import settings
from app.db import connection, audit
from app.rag import chat
from app.guardrails import check_input, classify_input
from app.memory import history, save_turn, list_messages
from worker.ingest import process_s3_key

initialize()

BASE=Path(__file__).resolve().parent
app=FastAPI(title='Enterprise Knowledge Assistant',docs_url='/api/docs')
app.mount('/static',StaticFiles(directory=BASE/'static'),name='static')
templates=Jinja2Templates(directory=BASE/'templates')

class Upload(BaseModel):
    filename: str = Field(min_length=1, max_length=180)

class Ask(BaseModel):
    question:str = Field(min_length=3,max_length=2000)
    conversation_id: uuid.UUID | None = None
    
class Feedback(BaseModel):
    document_id: str | None = None
    rating:int = Field(ge=-1, le=1)
    note:str = Field(default='', max_length=500)
    
@app.get('/', response_class=HTMLResponse)
def home(request:Request):
    
    """
    Renders the home page using the index.html template.
    Passes AWS region and demo mode information to the frontend.
    """

    return templates.TemplateResponse('index.html', {'request': request, 'region': settings().aws_region, 
        'mode': 'single-workspace demo'})
    
@app.get('/health/live')
def live(): 
    return {'status': 'alive'}

@app.get('/health/ready')
def ready():
    
    """
    Checks database connectivity to confirm application readiness.
    Returns ready status or raises HTTP 503 if the database is unavailable.
    """
    
    try:
        with connection() as conn: conn.execute('SELECT 1').fetchone()
        return {'status': 'ready'}
    except Exception as exc:
        raise HTTPException(503, 'Database unavailable') from exc
    
@app.post('/api/documents/upload')
def create_upload(body:Upload,p:Principal=Depends(principal)):
    """
    Creates a document record and generates a presigned S3 upload URL.
    Validates file types and records the upload request for later ingestion.
    """
    
    suffix=Path(body.filename).suffix.lower()
    if suffix not in {'.pdf','.docx','.txt','.md'}:
        raise HTTPException(400,'Allowed types: PDF, DOCX, TXT, MD')
    
    doc_id = str(uuid.uuid4())
    key = f'tenants/{p.tenant}/incoming{doc_id}/v1{suffix}'
    
    with connection() as conn:
        conn.execute('''INSERT INTO documents(id,tenant_id,title,owner_sub,allowed_groups,s3_key,status,current_version)
                        VALUES (%s,%s,%s,%s,%s,%s,'pending',1)''',
                        (doc_id,p.tenant,body.filename,p.subject,["workspace"],key))
        audit(conn,p.subject,p.tenant,'upload_requested',{'document_id':doc_id})

    # Browser PUTs to S3; a separate completion request triggers synchronous ingestion.

    url=client('s3').generate_presigned_url('put_object',Params={'Bucket':settings().s3_bucket,
        'Key':key,'ContentType':'application/octet-stream'},ExpiresIn=300)
    return {'document_id':doc_id,'upload_url':url,'headers':{'Content-Type':'application/octet-stream'}}


class CompleteUpload(BaseModel):
    document_id:uuid.UUID
    
@app.post('/api/documents/complete')
def complete_upload(body:CompleteUpload,p:Principal=Depends(principal)):
    
    """
    Completes a document upload and triggers S3 document ingestion.
    Checks document ownership and status before starting the ingestion process.
    """
    
    with connection() as conn:
        row=conn.execute("""SELECT s3_key,status FROM documents WHERE id=%s AND tenant_id=%s""",
                         (body.document_id,p.tenant)).fetchone()
        
    if not row: raise HTTPException(404,'Document not found')
    if row['status']=='ready': return {'status':'ready'}
    if row['status']=='processing': raise HTTPException(409,'Already processing')

    try:
        process_s3_key(row['s3_key'])
    except Exception as exc:
        raise HTTPException(502,'Ingestion failed. Check server logs and document status.') from exc
    return {'status':'ready'}