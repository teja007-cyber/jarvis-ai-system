import os
import yaml
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Centralized configuration management pulling from YAML and OS environment variables.
    Environment variables take precedence over YAML settings.
    """
    _config_data = {}

    @classmethod
    def load_config(cls, path: str = "config.yaml"):
        """Load configuration from a YAML file."""
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    cls._config_data = yaml.safe_load(f) or {}
            except Exception as e:
                print(f"Warning: Failed to load {path}: {e}")
        
        # Refresh all values from env/yaml
        cls.refresh_configs()

    # Base Settings
    DEBUG = os.getenv("JARVIS_DEBUG", "True").lower() in ("true", "1", "yes")
    ENVIRONMENT = os.getenv("JARVIS_ENV", "development")
    
    # API key mappings securely integrated
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    # Dynamic settings (using classmethods for proper class-level access)
    MAX_CONCURRENCY = 10
    DB_PATH = "app_data.db"
    TESSERACT_PATH = ""
    SPACY_MODEL = "en_core_web_sm"
    VOICE_RATE = 150
    VOICE_VOLUME = 1.0

    @classmethod
    def refresh_configs(cls):
        """Update class attributes from environment variables and YAML data."""
        cls.MAX_CONCURRENCY = int(os.getenv("JARVIS_CONCURRENCY", 
                                cls._config_data.get("system", {}).get("max_concurrency", 10)))
        cls.DB_PATH = os.getenv("JARVIS_DB_PATH", 
                                cls._config_data.get("system", {}).get("db_path", "app_data.db"))
        cls.TESSERACT_PATH = os.getenv("JARVIS_TESSERACT_PATH", 
                                cls._config_data.get("agents", {}).get("ocr", {}).get("tesseract_path", ""))
        cls.SPACY_MODEL = os.getenv("JARVIS_SPACY_MODEL", 
                                cls._config_data.get("agents", {}).get("nlp", {}).get("spacy_model", "en_core_web_sm"))
        cls.VOICE_RATE = int(os.getenv("JARVIS_VOICE_RATE", 
                                cls._config_data.get("voice", {}).get("rate", 150)))
        cls.VOICE_VOLUME = float(os.getenv("JARVIS_VOICE_VOLUME", 
                                cls._config_data.get("voice", {}).get("volume", 1.0)))
        
        # Reload API keys in case they were updated in .env after start
        cls.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", cls.OPENAI_API_KEY)
        cls.ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", cls.ANTHROPIC_API_KEY)
        cls.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", cls.GEMINI_API_KEY)

    @classmethod
    def get(cls, keys: str, default: Any = None) -> Any:
        """Get a value from the YAML config using dot notation."""
        parts = keys.split(".")
        data = cls._config_data
        for part in parts:
            if isinstance(data, dict):
                data = data.get(part)
            else:
                return default
        return data if data is not None else default

# Initialize config and load values
Config.load_config()
