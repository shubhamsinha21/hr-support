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
    
