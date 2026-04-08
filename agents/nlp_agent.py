import logging
import asyncio
import functools
from typing import Dict, Any, List
from .base_agent import BaseAgent

try:
    import spacy
except ImportError:
    spacy = None

logger = logging.getLogger(__name__)

class NLPAgent(BaseAgent):
    """
    Agent responsible for processing text, extracting entities, and analyzing linguistic structure.
    """
    def __init__(self, model_name: str = "en_core_web_sm"):
        super().__init__("nlp_agent")
        self.nlp = None
        self.model_name = model_name
        
        if spacy:
            try:
                self.nlp = spacy.load(model_name)
                logger.info(f"NLPAgent loaded model: '{model_name}'")
            except Exception as e:
                logger.warning(f"NLPAgent failed to load model '{model_name}': {e}.")
        else:
            logger.warning("Spacy not found. NLPAgent running in mock mode.")

    def _sync_analyze_text(self, text: str) -> Dict[str, Any]:
        if not self.nlp:
            return {"word_count": len(text.split()), "char_count": len(text), "status": "mock"}
        doc = self.nlp(text)
        return {"word_count": len(doc), "sentences": len(list(doc.sents)), "status": "success"}

    def _sync_extract_entities(self, text: str) -> List[Dict[str, Any]]:
        if not self.nlp:
            return [{"text": "MockEntity", "label": "MOCK"}]
        doc = self.nlp(text)
        return [{"text": ent.text, "label": ent.label_, "start": ent.start_char, "end": ent.end_char} for ent in doc.ents]

    async def analyze_text(self, text: str) -> Dict[str, Any]:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, functools.partial(self._sync_analyze_text, text))
        
    async def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, functools.partial(self._sync_extract_entities, text))

    async def process_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        action = task.get("action", "")
        text = task.get("text", task.get("payload", "")) # Support both for backward compatibility
        
        if not text:
            return self.error("No text provided for NLP task")

        try:
            if action == "analyze_text":
                res = await self.analyze_text(text)
                return self.success(res)
            elif action == "extract_entities":
                res = await self.extract_entities(text)
                return self.success(res)
            else:
                return self.error(f"Unknown action: {action}")
        except Exception as e:
            return self.error(str(e))
