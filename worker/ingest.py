import io
import logging
from pathlib import Path
from docx import Document
from pypdf import PdfReader
from app.aws import client, embed
from app.vector import upsert
from app.config import settings
from app.db import connection, audit
from app.observability import trace, initialize

initialize()

logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
log=logging.getLogger('xyz.worker')

def parse(blob:bytes, suffix:str):
    
    """
    Extracts text content from supported document formats.

    Supports PDF and DOCX files, preserving page numbers for PDF documents.
    For other file types, decodes the content as UTF-8 text.
    Returns extracted text along with the corresponding page number.
    """

    if suffix==".pdf":
        reader=PdfReader(io.BytesIO(blob))
        return [(i+1,page.extract_text() or '') for i,page in enumerate(reader.pages)]
    
    if suffix==".docx":
        doc= Document(io.BytesIO(blob))
        return [(1, '\n'.join(p.text for p in doc.paragraphs))]
    return [1, blob.decode('utf-8')]