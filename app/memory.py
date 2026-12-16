import uuid
from app.db import connection
from app.config import settings

def history(tenant: str, conversation_id: uuid.UUID):
    
    """
    Retrieves recent conversation history for a specific tenant and conversation.

    Fetches the configured number of recent chat messages from PostgreSQL
    and returns them in chronological order for use as conversational context.
    Ensures history is isolated by tenant and conversation ID.
    """
    
    with connection() as conn:
        rows = conn.execute("""SELECT role,content FROM (
            SELECT id,role,content,created_at FROM chat_messages
            WHERE tenant_id=%s AND conversation_id=%s ORDER BY id DESC LIMIT %s
        ) recent ORDER BY id ASC""", (tenant,conversation_id,settings().memory_turns*2)).fetchall()
    return rows

