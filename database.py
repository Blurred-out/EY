import sqlite3
from datetime import datetime
import json

DB_PATH = "pharma_research.db"

def init_database():
    """Create tables if they don't exist"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Research sessions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS research_sessions (
            id TEXT PRIMARY KEY,
            drug_name TEXT,
            indication TEXT,
            created_at TIMESTAMP,
            status TEXT,
            results TEXT
        )
    """)
    
    # Cached API responses (reduce redundant calls)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cache (
            query_hash TEXT PRIMARY KEY,
            api_source TEXT,
            response TEXT,
            cached_at TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def save_research_session(session_id, drug_name, indication, results):
    """Save research results"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT OR REPLACE INTO research_sessions 
        (id, drug_name, indication, created_at, status, results)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        drug_name,
        indication,
        datetime.now(),
        "completed",
        json.dumps(results)
    ))
    
    conn.commit()
    conn.close()

def get_research_session(session_id):
    """Retrieve research results"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT results FROM research_sessions WHERE id = ?", (session_id,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return json.loads(result[0])
    return None

def cache_api_response(query_hash, api_source, response):
    """Cache API responses to avoid redundant calls"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT OR REPLACE INTO cache 
        (query_hash, api_source, response, cached_at)
        VALUES (?, ?, ?, ?)
    """, (
        query_hash,
        api_source,
        json.dumps(response),
        datetime.now()
    ))
    
    conn.commit()
    conn.close()

def get_cached_response(query_hash):
    """Get cached API response (within 24 hours)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT response FROM cache 
        WHERE query_hash = ? 
        AND datetime(cached_at) > datetime('now', '-24 hours')
    """, (query_hash,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return json.loads(result[0])
    return None

# Initialize on import
init_database()