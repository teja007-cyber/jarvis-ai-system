import logging
import sys
import os

def setup_logger(name: str = "Jarvis") -> logging.Logger:
    """
    Configures and returns a consistently formatted logger instance.
    """
    logger = logging.getLogger(name)
    
    # Avoid attaching duplicate handlers if called multiple times explicitly
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # System Console Output
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # Local File Storage Output
        try:
            os.makedirs("logs", exist_ok=True)
            file_handler = logging.FileHandler("logs/jarvis_system.log")
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except OSError:
             # Failsafe if running natively in highly restricted environments gracefully
             pass

    return logger
