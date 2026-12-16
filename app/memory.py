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

def save_turn(tenant: str, conversation_id: uuid.UUID, question: str, response: str):

    """
    Persists a user question and assistant response in PostgreSQL.

    Stores both conversation turns in the chat_messages table, associating
    them with the specified tenant and conversation ID to maintain
    tenant-isolated conversation history.
    """
    
    with connection() as conn:
        conn.execute("""INSERT INTO chat_messages(tenant_id,conversation_id,role,content)
                        VALUES (%s,%s,'user',%s),(%s,%s,'assistant',%s)""",
                        (tenant,conversation_id,question,tenant,conversation_id,response))
        
def list_messages(tenant: str, conversation_id: uuid.UUID):

    """
    Retrieves conversation messages for a specific tenant and conversation.

    Fetches up to 100 messages from PostgreSQL in chronological order,
    including the message role, content, and creation timestamp.
    Ensures conversation data remains tenant-isolated.
    """

    with connection() as conn:
        return conn.execute("""SELECT role,content,created_at FROM chat_messages
          WHERE tenant_id=%s AND conversation_id=%s ORDER BY id ASC LIMIT 100""",
          (tenant, conversation_id)).fetchall()