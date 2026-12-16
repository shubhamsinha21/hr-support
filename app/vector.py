from app.observability import trace
import logging
import time
from functools import lru_cache
from pinecone import Pinecone, ServerlessSpec
from app.config import settings

log = logging.getLogger(__name__)

@lru_cache(maxsize=1)
def index():
    
    """
    Initializes and returns a Pinecone index, caching the result for reuse.

    Validates the required Pinecone configuration and checks whether the
    configured index exists. Creates the index if it does not exist,
    handling concurrent creation safely.

    Verifies that the index dimension and similarity metric match the
    application configuration, then waits until the index is ready.
    """

    s = settings()

    if not s.pinecone_api_key:
        raise RuntimeError("PINECONE_API_KEY is missing from .env")

    if not s.pinecone_index_name:
        raise RuntimeError("PINECONE_INDEX_NAME is missing from .env")
    pc = Pinecone(api_key=s.pinecone_api_key)
    name = s.pinecone_index_name

    # Describe rather than list: avoids listing every index and works for existing indexes.
    try:
        info = pc.describe_index(name)

    except Exception as exc:
        # Only create on an actual 404; never hide auth/network failures.

        if getattr(exc, 'status', None) != 404:
            raise
        log.info('Creating Pinecone index %s (dimension=%d, metric=cosine)', name, s.embed_dim)

        try:
            pc.create_index(name=name, dimension=s.embed_dim, metric='cosine',
                spec=ServerlessSpec(cloud=s.pinecone_cloud, region=s.pinecone_region))

        except Exception as create_exc:
            # Another process may have created the index concurrently.
            if getattr(create_exc, 'status', None) != 409:
                raise
        info = pc.describe_index(name)

    if int(info.dimension) != s.embed_dim:
        raise ValueError(f'Pinecone index {name} dimension={info.dimension}, expected {s.embed_dim}. '
                         'Use a different index name or matching EMBED_DIM.')

    if str(info.metric).lower() != 'cosine':
        raise ValueError(f'Pinecone index {name} must use cosine metric, got {info.metric}')

    deadline = time.monotonic() + s.pinecone_ready_timeout
    
    while not pc.describe_index(name).status['ready']:
        if time.monotonic() >= deadline:
            raise TimeoutError(f'Pinecone index {name} was not ready within {s.pinecone_ready_timeout}s')
        time.sleep(3)
        
    log.info('Pinecone index %s ready', name)
    return pc.Index(name)

def namespace(tenant):
    """
    Generates a tenant-specific Pinecone namespace.

    Prefixes the tenant identifier to isolate vector data
    belonging to different tenants within the same index.
    """
    
    return 'tenant-' + tenant
        
@trace("upsert")
def upsert(tenant, records):
    """
    Stores or updates vector records in the configured Pinecone index.

    Uses a tenant-specific namespace to keep vector data isolated
    between tenants and traces the upsert operation for observability.
    """
    
    return index().upsert(vectors=records, namespace=namespace(tenant))
        