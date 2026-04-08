import logging
import sqlite3
import json
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class LongMemoryAgent:
    """
    Provides persistent, long-term memory for Jarvis using a localized SQLite DB.
    """
    def __init__(self, db_path: str = "memory.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the persistent SQLite schema."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS memories (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        payload TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
                logger.debug("LongMemoryAgent SQLite database natively initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize memory SQLite database: {e}")

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous interface method expected by the Supervisor.
        """
        action = task.get("action", "")
        payload = task.get("payload")
        
        if action == "save_memory":
            self.save_memory(payload)
            return {"status": "success", "message": "Memory systematically stored persistently."}
            
        elif action == "search_memory":
            query = task.get("query", "")
            results = self.search_memory(query)
            return {"status": "success", "data": results}
            
        else:
            return {"status": "error", "error": f"LongMemoryAgent cannot functionally handle action: {action}"}

    def save_memory(self, data: Any) -> None:
        """
        Write serialized structured or unstructured objects to persistent storage natively.
        """
        if not data:
            return
            
        # Serialize arrays/mappings natively to JSON string blobs
        if isinstance(data, (dict, list)):
            data_str = json.dumps(data)
        else:
            data_str = str(data)
            
        logger.info(f"Saving new context to native DB: {data_str[:50]}...")
            
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO memories (payload) VALUES (?)", (data_str,))
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to write into permanent sqlite memory: {e}")

    def search_memory(self, query: str) -> List[Dict[str, Any]]:
        """
        Extracts long-term history chunks based on brute-force substring filtering.
        (Expandable into vector embeddings logic later)
        """
        logger.info(f"Searching resilient long-term memory for: '{query}'")
        results = []
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row 
                cursor = conn.cursor()
                
                search_term = f"%{query}%"
                cursor.execute(
                    "SELECT id, payload, timestamp FROM memories WHERE payload LIKE ? ORDER BY timestamp DESC LIMIT 50", 
                    (search_term,)
                )
                
                for row in cursor.fetchall():
                    payload_val = row["payload"]
                    try:
                        payload_data = json.loads(payload_val)
                    except json.JSONDecodeError:
                        payload_data = payload_val
                        
                    results.append({
                        "id": row["id"],
                        "data": payload_data,
                        "timestamp": row["timestamp"]
                    })
                    
        except sqlite3.Error as e:
            logger.error(f"Failed querying sqlite system DB store: {e}")
            
        return results
