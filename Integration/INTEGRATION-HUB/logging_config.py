"""
Configuration du logging centralisé pour INTEGRATION-HUB
Logging structuré avec rotation, niveaux et formatage professionnel
"""

import logging
import logging.handlers
import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from config import settings

class JSONFormatter(logging.Formatter):
    """Formateur JSON pour logs structurés"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Formate le log en JSON"""
        log_entry = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Ajouter des champs supplémentaires si présents
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
        if hasattr(record, 'ip_address'):
            log_entry['ip_address'] = record.ip_address
        if hasattr(record, 'endpoint'):
            log_entry['endpoint'] = record.endpoint
        if hasattr(record, 'method'):
            log_entry['method'] = record.method
        if hasattr(record, 'status_code'):
            log_entry['status_code'] = record.status_code
        if hasattr(record, 'response_time'):
            log_entry['response_time'] = record.response_time
        
        # Ajouter l'exception si présente
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)

class ColoredFormatter(logging.Formatter):
    """Formateur coloré pour la console"""
    
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Vert
        'WARNING': '\033[33m',   # Jaune
        'ERROR': '\033[31m',     # Rouge
        'CRITICAL': '\033[35m',  # Magenta
        'RESET': '\033[0m'       # Reset
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Formate le log avec couleurs"""
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        # Format: [TIMESTAMP] LEVEL - MODULE.FUNCTION:LINE - MESSAGE
        formatted = (
            f"{color}[{datetime.fromtimestamp(record.created).strftime('%H:%M:%S')}] "
            f"{record.levelname:<8}{reset} - "
            f"{record.module}.{record.funcName}:{record.lineno} - "
            f"{record.getMessage()}"
        )
        
        if record.exc_info:
            formatted += f"\n{self.formatException(record.exc_info)}"
        
        return formatted

def setup_logging():
    """Configure le système de logging"""
    
    # Créer le répertoire de logs
    log_dir = Path(settings.LOG_FILE).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configuration du logger racine
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # Supprimer les handlers existants
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # ========== HANDLER CONSOLE ==========
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    if settings.DEBUG:
        console_formatter = ColoredFormatter()
    else:
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # ========== HANDLER FICHIER PRINCIPAL ==========
    file_handler = logging.handlers.RotatingFileHandler(
        filename=settings.LOG_FILE,
        maxBytes=settings.LOG_MAX_SIZE,
        backupCount=settings.LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    if settings.DEBUG:
        file_formatter = logging.Formatter(settings.LOG_FORMAT)
    else:
        file_formatter = JSONFormatter()
    
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)
    
    # ========== HANDLER ERREURS ==========
    error_handler = logging.handlers.RotatingFileHandler(
        filename=str(Path(settings.LOG_FILE).parent / "errors.log"),
        maxBytes=settings.LOG_MAX_SIZE,
        backupCount=settings.LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(JSONFormatter())
    root_logger.addHandler(error_handler)
    
    # ========== HANDLER ACCÈS ==========
    access_handler = logging.handlers.RotatingFileHandler(
        filename=str(Path(settings.LOG_FILE).parent / "access.log"),
        maxBytes=settings.LOG_MAX_SIZE,
        backupCount=settings.LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    access_handler.setLevel(logging.INFO)
    access_handler.setFormatter(JSONFormatter())
    
    # Logger spécifique pour les accès
    access_logger = logging.getLogger("access")
    access_logger.addHandler(access_handler)
    access_logger.setLevel(logging.INFO)
    access_logger.propagate = False
    
    # ========== CONFIGURATION LOGGERS SPÉCIFIQUES ==========
    
    # Logger pour les requêtes HTTP
    http_logger = logging.getLogger("http")
    http_logger.setLevel(logging.INFO)
    
    # Logger pour la base de données
    db_logger = logging.getLogger("database")
    db_logger.setLevel(logging.INFO)
    
    # Logger pour les tracks
    track_logger = logging.getLogger("tracks")
    track_logger.setLevel(logging.INFO)
    
    # Logger pour la sécurité
    security_logger = logging.getLogger("security")
    security_handler = logging.handlers.RotatingFileHandler(
        filename=str(Path(settings.LOG_FILE).parent / "security.log"),
        maxBytes=settings.LOG_MAX_SIZE,
        backupCount=settings.LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    security_handler.setFormatter(JSONFormatter())
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.WARNING)
    security_logger.propagate = False
    
    # Réduire le niveau de logging pour certaines bibliothèques
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)
    
    # Log de démarrage
    logger = logging.getLogger(__name__)
    logger.info(
        "Système de logging initialisé",
        extra={
            "log_level": settings.LOG_LEVEL,
            "log_file": settings.LOG_FILE,
            "debug_mode": settings.DEBUG
        }
    )

def get_logger(name: str) -> logging.Logger:
    """Retourne un logger configuré"""
    return logging.getLogger(name)

def log_request(
    method: str,
    path: str,
    status_code: int,
    response_time: float,
    ip_address: str = None,
    user_id: str = None,
    request_id: str = None
):
    """Log une requête HTTP"""
    access_logger = logging.getLogger("access")
    access_logger.info(
        f"{method} {path} - {status_code}",
        extra={
            "method": method,
            "path": path,
            "status_code": status_code,
            "response_time": response_time,
            "ip_address": ip_address,
            "user_id": user_id,
            "request_id": request_id
        }
    )

def log_security_event(
    event_type: str,
    description: str,
    ip_address: str = None,
    user_id: str = None,
    severity: str = "WARNING"
):
    """Log un événement de sécurité"""
    security_logger = logging.getLogger("security")
    level = getattr(logging, severity.upper(), logging.WARNING)
    
    security_logger.log(
        level,
        f"SECURITY: {event_type} - {description}",
        extra={
            "event_type": event_type,
            "ip_address": ip_address,
            "user_id": user_id,
            "severity": severity
        }
    )

def log_database_operation(
    operation: str,
    table: str,
    duration: float = None,
    rows_affected: int = None,
    error: str = None
):
    """Log une opération de base de données"""
    db_logger = logging.getLogger("database")
    
    if error:
        db_logger.error(
            f"DB Error: {operation} on {table} - {error}",
            extra={
                "operation": operation,
                "table": table,
                "error": error
            }
        )
    else:
        db_logger.info(
            f"DB: {operation} on {table}",
            extra={
                "operation": operation,
                "table": table,
                "duration": duration,
                "rows_affected": rows_affected
            }
        )

def log_track_operation(
    track: str,
    operation: str,
    status: str,
    duration: float = None,
    details: Dict[str, Any] = None
):
    """Log une opération sur un track"""
    track_logger = logging.getLogger("tracks")
    
    track_logger.info(
        f"Track {track}: {operation} - {status}",
        extra={
            "track": track,
            "operation": operation,
            "status": status,
            "duration": duration,
            "details": details or {}
        }
    )

# Initialiser le logging au démarrage du module
setup_logging()
