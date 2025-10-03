"""
Middleware d'authentification pour INTEGRATION-HUB
Gestion des tokens JWT, sessions et autorisation
"""

import jwt
import bcrypt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import logging

from config import settings

logger = logging.getLogger(__name__)

# Schémas Pydantic
class TokenData(BaseModel):
    user_id: str
    username: str
    email: str
    is_admin: bool = False
    expires_at: datetime

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

# Security scheme
security = HTTPBearer(auto_error=False)

class AuthenticationManager:
    """Gestionnaire d'authentification"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS
        
        # Utilisateurs en mémoire pour développement
        # En production, utiliser la base de données
        self.users_db = {
            "admin": {
                "user_id": "admin-001",
                "username": "admin",
                "email": "admin@integration-hub.local",
                "password_hash": self._hash_password("admin123"),
                "is_admin": True,
                "is_active": True,
                "created_at": datetime.now()
            },
            "user": {
                "user_id": "user-001",
                "username": "user",
                "email": "user@integration-hub.local",
                "password_hash": self._hash_password("user123"),
                "is_admin": False,
                "is_active": True,
                "created_at": datetime.now()
            }
        }
        
        logger.info("Gestionnaire d'authentification initialisé")
    
    def _hash_password(self, password: str) -> str:
        """Hash un mot de passe avec bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Vérifie un mot de passe"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def create_access_token(self, user_data: Dict[str, Any]) -> str:
        """Crée un token d'accès JWT"""
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        payload = {
            "user_id": user_data["user_id"],
            "username": user_data["username"],
            "email": user_data["email"],
            "is_admin": user_data.get("is_admin", False),
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def create_refresh_token(self, user_data: Dict[str, Any]) -> str:
        """Crée un token de rafraîchissement"""
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        
        payload = {
            "user_id": user_data["user_id"],
            "username": user_data["username"],
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "refresh"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> Optional[TokenData]:
        """Vérifie et décode un token JWT"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Vérifier le type de token
            if payload.get("type") != "access":
                return None
            
            # Extraire les données
            user_id = payload.get("user_id")
            username = payload.get("username")
            email = payload.get("email")
            is_admin = payload.get("is_admin", False)
            expires_at = datetime.fromtimestamp(payload.get("exp"))
            
            if not user_id or not username:
                return None
            
            return TokenData(
                user_id=user_id,
                username=username,
                email=email,
                is_admin=is_admin,
                expires_at=expires_at
            )
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token expiré")
            return None
        except jwt.JWTError as e:
            logger.warning(f"Token invalide: {e}")
            return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authentifie un utilisateur"""
        user = self.users_db.get(username)
        if not user:
            return None
        
        if not user.get("is_active", True):
            return None
        
        if not self._verify_password(password, user["password_hash"]):
            return None
        
        # Log de sécurité
        from logging_config import log_security_event
        log_security_event(
            event_type="USER_LOGIN",
            description=f"Connexion utilisateur: {username}",
            user_id=user["user_id"],
            severity="INFO"
        )
        
        return user
    
    def login(self, username: str, password: str) -> Optional[TokenResponse]:
        """Connecte un utilisateur et retourne les tokens"""
        user = self.authenticate_user(username, password)
        if not user:
            return None
        
        access_token = self.create_access_token(user)
        refresh_token = self.create_refresh_token(user)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=self.access_token_expire_minutes * 60
        )
    
    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """Rafraîchit un token d'accès"""
        try:
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=[self.algorithm])
            
            if payload.get("type") != "refresh":
                return None
            
            user_id = payload.get("user_id")
            username = payload.get("username")
            
            # Récupérer l'utilisateur
            user = self.users_db.get(username)
            if not user or user["user_id"] != user_id:
                return None
            
            # Créer un nouveau token d'accès
            return self.create_access_token(user)
            
        except jwt.ExpiredSignatureError:
            logger.warning("Refresh token expiré")
            return None
        except jwt.JWTError as e:
            logger.warning(f"Refresh token invalide: {e}")
            return None

# Instance globale
auth_manager = AuthenticationManager()

# Dépendances FastAPI
async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[TokenData]:
    """Récupère l'utilisateur actuel depuis le token"""
    if not credentials:
        return None
    
    token_data = auth_manager.verify_token(credentials.credentials)
    return token_data

async def require_auth(
    current_user: Optional[TokenData] = Depends(get_current_user)
) -> TokenData:
    """Requiert une authentification valide"""
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token d'authentification requis",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return current_user

async def require_admin(
    current_user: TokenData = Depends(require_auth)
) -> TokenData:
    """Requiert des privilèges administrateur"""
    if not current_user.is_admin:
        # Log de sécurité
        from logging_config import log_security_event
        log_security_event(
            event_type="UNAUTHORIZED_ADMIN_ACCESS",
            description=f"Tentative d'accès admin non autorisée",
            user_id=current_user.user_id,
            severity="WARNING"
        )
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Privilèges administrateur requis"
        )
    
    return current_user

# Middleware d'authentification optionnel
class OptionalAuthMiddleware:
    """Middleware d'authentification optionnel"""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        """Traite la requête avec authentification optionnelle"""
        
        # Ajouter les informations d'authentification au scope si disponibles
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            auth_header = headers.get(b"authorization")
            
            if auth_header:
                try:
                    scheme, token = auth_header.decode().split(" ", 1)
                    if scheme.lower() == "bearer":
                        token_data = auth_manager.verify_token(token)
                        if token_data:
                            scope["user"] = token_data
                except Exception:
                    pass  # Ignorer les erreurs d'authentification
        
        await self.app(scope, receive, send)

def create_test_tokens() -> Dict[str, str]:
    """Crée des tokens de test pour le développement"""
    admin_user = auth_manager.users_db["admin"]
    user_user = auth_manager.users_db["user"]
    
    return {
        "admin_token": auth_manager.create_access_token(admin_user),
        "user_token": auth_manager.create_access_token(user_user)
    }
