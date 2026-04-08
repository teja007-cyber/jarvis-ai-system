import logging
import sqlite3
import json
import asyncio
from typing import Dict, Any, List
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)

class DatabaseAgent(BaseAgent):
    """
    Agent responsible for database operations using SQLite.
    """
    def __init__(self, db_path: str = "app_data.db"):
        super().__init__("database_agent")
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS records (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        collection_name TEXT NOT NULL,
                        data_payload TEXT NOT NULL,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
                logger.debug("Database initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    async def insert(self, collection: str, data: Any) -> int:
        data_str = json.dumps(data) if isinstance(data, (dict, list)) else str(data)
        
        # Run synchronous sqlite code in a thread pool to avoid blocking the event loop
        def _sync_insert():
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO records (collection_name, data_payload) VALUES (?, ?)", 
                    (collection, data_str)
                )
                conn.commit()
                return cursor.lastrowid
        
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, _sync_insert)

    async def query(self, collection: str, query_filter: str = "") -> List[Dict[str, Any]]:
        def _sync_query():
            results = []
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row 
                cursor = conn.cursor()
                search_term = f"%{query_filter}%"
                cursor.execute(
                    "SELECT id, collection_name, data_payload, timestamp FROM records WHERE collection_name = ? AND data_payload LIKE ? ORDER BY id DESC", 
                    (collection, search_term)
                )
                for row in cursor.fetchall():
                    payload_val = row["data_payload"]
                    try:
                        payload_data = json.loads(payload_val)
                    except json.JSONDecodeError:
                        payload_data = payload_val
                    results.append({
                        "id": row["id"],
                        "data": payload_data,
                        "timestamp": row["timestamp"]
                    })
            return results
        
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, _sync_query)
        
    async def update(self, record_id: int, new_data: Any) -> bool:
        data_str = json.dumps(new_data) if isinstance(new_data, (dict, list)) else str(new_data)
            
        def _sync_update():
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE records SET data_payload = ?, timestamp = CURRENT_TIMESTAMP WHERE id = ?", 
                    (data_str, record_id)
                )
                conn.commit()
                return cursor.rowcount > 0
        
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, _sync_update)

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        action = task.get("action", "")
        payload = task.get("payload", {})
        
        try:
            if action == "insert":
                collection = task.get("collection", payload.get("collection", "default"))
                data = task.get("data", payload.get("data", {}))
                rec_id = await self.insert(collection, data)
                return self.success({"inserted_id": rec_id})
                
            elif action == "query":
                collection = task.get("collection", payload.get("collection", "default"))
                query_str = task.get("query_filter", payload.get("query_filter", ""))
                results = await self.query(collection, query_str)
                return self.success(results)
                
            elif action == "update":
                rec_id = task.get("record_id", payload.get("record_id", -1))
                data = task.get("data", payload.get("data", {}))
                success = await self.update(rec_id, data)
                return self.success({"updated": success})
                
            else:
                return self.error(f"Unknown database action: {action}")
                
        except Exception as e:
            return self.error(str(e))
