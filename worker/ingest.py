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

def chunks(text, size=1200, overlap=180):
    
    """
    Splits text into smaller overlapping chunks for embedding and retrieval.
    Normalizes whitespace before splitting the text into chunks of the
    specified size. Uses overlap between consecutive chunks to preserve
    context across chunk boundaries.
    """

    text=' '.join(text.split())
    pos=0
    while pos<len(text):
        yield text[pos:pos+size]
        
        if pos+size>=len(text): break
        pos+=size-overlap
    
@trace("process_s3_key")
def process_s3_key(key):
    
    """
    Processes an uploaded S3 document and indexes its content in Pinecone.
    
    Retrieves the document record, validates its processing status, downloads
    the file from S3, extracts and chunks its text, and generates embeddings.
    Stores the resulting vectors in the tenant-specific Pinecone namespace
    with document metadata and access-control information.

    Updates the document status throughout processing, records successful
    ingestion in the audit log, and marks failed operations accordingly.
    """
    
    s = settings()
    
    with connection() as conn:
        doc = conn.execute('SELECT * FROM documents WHERE s3_key=%s FOR UPDATE', (key,)).fetchone()
        if not doc or doc['status']=='ready': return
        if doc['status'] not in ('pending', 'failed'): return
        conn.execute("UPDATE documents SET status='processing' WHERE id=%s",(doc['id'],))
    
    try:
        obj = client('s3').get_object(Bucket=s.s3_bucket,Key=key)
        if obj['ContentLength']>s.max_upload_bytes: raise ValueError('Upload too large')
        
        blob=obj['Body'].read(s.max_upload_bytes+1)
        if len(blob)>s.max_upload_bytes: raise ValueError('Upload too large')
        
        if Path(key).suffix.lower()=="pdf" and not blob.startswith(b'%PDF'): raise ValueError('Invalid PDF')
        pages=parse(blob,Path(key).suffix.lower())
        parts=[(page,part) for page,text in pages for part in chunks(text)]

        if not parts: raise ValueError('No extractable text; scanned PDFs need Textract OCR')

        vectors = []
        
        for i, (page, part) in enumerate(parts):
            vectors.append({'id': f'{doc["id"]}: {doc["current_version"]}:{i}',
                'values':embed(part),'metadata':{'document_id':str(doc['id']),
                'title': doc['title'], 'page': page, 'text': part,
                'owner_sub':doc['owner_sub'],'allowed_groups':doc['allowed_groups']}})

         # Keep batches small; Pinecone metadata must fit the index's limits.

        for i in range(0,len(vectors),50): upsert(doc['tenant_id'],vectors[i:i+50])
        with connection() as conn:
            conn.execute("UPDATE documents SET status='ready' WHERE id=%s",(doc['id'],))
            audit(conn,doc['owner_sub'],doc['tenant_id'],'ingest_ready',{'document_id':str(doc['id']),'chunks':len(parts)})
        log.info('Ingested document %s chunks=%d',doc['id'],len(parts))

    except Exception:
        log.exception('Ingestion failed for key %s', key)
        with connection() as conn:
            conn.execute("UPDATE documents SET status='failed' WHERE id=%s",(doc['id'],))
        raise