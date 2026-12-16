# Create and Verify the Database Schema

"""Initialize Atlas tables in Render PostgreSQL from infra/schema.sql.
Usage (from project root): python scripts/init_db.py
Safe to rerun: the supplied schema uses CREATE ... IF NOT EXISTS.
"""

from pathlib import Path
import sys

import psycopg
from dotenv import load_dotenv
import os

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
SCHEMA = ROOT / 'infra' / 'schema.sql'
REQUIRED = ('documents', 'feedback', 'audit_events', 'approvals', 'chat_messages')
