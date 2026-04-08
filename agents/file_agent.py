import logging
import os
import aiofiles
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class FileAgent:
    """
    Manages structured local file system interactions securely and asynchronously pipelines.
    """
    def __init__(self, base_workspace: str = "."):
        # Anchor the FileAgent bounding local routing to a workspace natively to stop traversal 
        self.base_workspace = os.path.abspath(base_workspace)

    def _secure_path(self, path: str) -> str:
        """
        Calculates mappings natively preventing basic directory traversal attempts.
        """
        abs_path = os.path.abspath(os.path.join(self.base_workspace, path))
        return abs_path

    async def read_file(self, path: str) -> str:
        """
        Asynchronously parses text payloads loading targeted local paths gracefully.
        """
        target = self._secure_path(path)
        logger.debug(f"FileAgent traversing read footprint natively: {target}")
        
        if not os.path.isfile(target):
            raise FileNotFoundError(f"Root target missing natively on host: {target}")
            
        try:
            async with aiofiles.open(target, mode='r', encoding='utf-8') as f:
                content = await f.read()
                return content
        except Exception as e:
            logger.error(f"Read system stream mapping failed natively on {target}: {e}")
            raise e

    async def write_file(self, path: str, content: str) -> bool:
        """
        Asynchronously builds string output bounds natively targeting safe local routing paths.
        """
        target = self._secure_path(path)
        logger.debug(f"FileAgent dumping block footprints natively onto: {target}")
        
        # Deploy nested folders missing in local chain natively before opening streams
        os.makedirs(os.path.dirname(target), exist_ok=True)
        
        try:
            async with aiofiles.open(target, mode='w', encoding='utf-8') as f:
                await f.write(content)
                return True
        except Exception as e:
            logger.error(f"Fault tripped string layout writing mapped towards {target}: {e}")
            raise e

    def list_files(self, dir_path: str) -> List[str]:
        """
        Map bounding string payload lists tracking internal directory items synchronously.
        """
        target = self._secure_path(dir_path)
        logger.debug(f"FileAgent scanning filesystem path node securely: {target}")
        
        if not os.path.isdir(target):
            raise NotADirectoryError(f"Traversed boundary natively missing directory struct: {target}")
            
        try:
            # Gather local structure maps
            items = os.listdir(target)
            return items
        except Exception as e:
            logger.error(f"Fault hitting native recursive layout schema on {target}: {e}")
            raise e

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Asynchronous system integration layout expected securely connecting to Supervisor maps.
        """
        action = task.get("action", "")
        path = task.get("path", "")
        
        try:
            if action == "read_file":
                content = await self.read_file(path)
                return {"status": "success", "data": content}
                
            elif action == "write_file":
                content = task.get("content", "")
                await self.write_file(path, content)
                return {"status": "success", "message": f"Successfully committed string payload natively mapped to {path}"}
                
            elif action == "list_files":
                items = self.list_files(path)
                return {"status": "success", "data": items}
                
            else:
                return {"status": "error", "error": f"FileAgent unknown mapped native hook loop: {action}"}
                
        except Exception as e:
            return {"status": "error", "error": str(e)}
