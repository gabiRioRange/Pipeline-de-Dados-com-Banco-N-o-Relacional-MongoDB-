from fastapi import FastAPI, Query, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from database import MongoManager
from models import Produto, AnalyticsResponse, SearchFilters
from config import settings
from typing import Optional, List
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Data Collector API", description="API para consulta de dados no MongoDB com autenticação")

# Instância global do banco
mongo = MongoManager()

# Segurança
security = HTTPBearer()
from passlib.context import CryptContext

# Usuário hardcoded para demonstração (em produção, usar banco de dados)
# Hash bcrypt pré-gerado para "admin" (gerado com passlib)
DEMO_USER = {
    "username": "admin",
    "password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPjYQmHqU3G3e"  # "admin"
}

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, settings.secret_key, algorithms=[settings.algorithm])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token inválido")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")

@app.on_event("startup")
def startup_db_client():
    mongo.connect()
    logger.info("API iniciada e conectada ao banco de dados")

@app.post("/auth/login")
def login(credentials: dict):
    """Endpoint para autenticação e geração de token JWT."""
    username = credentials.get("username")
    password = credentials.get("password")
    
    # Verificação simples para demo (em produção, use bcrypt)
    if username != DEMO_USER["username"] or password != "admin":
        raise HTTPException(status_code=401, detail="Credenciais inválidas")

    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/")
def read_root():
    return {"message": "API Data Collector Online 🚀", "docs": "/docs", "auth_required": True}

@app.get("/buscar")
def buscar_produtos(
    filters: SearchFilters = Depends(),
    current_user: str = Depends(verify_token)
):
    """Endpoint para busca dinâmica com filtros."""
    logger.info(f"Busca realizada por usuário: {current_user}, filtros: {filters.dict()}")
    resultados = mongo.search_dynamic(filters.categoria, filters.min_preco)
    return {
        "filtros_aplicados": filters.dict(exclude_unset=True),
        "total_encontrado": len(resultados),
        "resultados": resultados
    }

@app.get("/analytics/resumo", response_model=List[AnalyticsResponse])
def get_analytics(current_user: str = Depends(verify_token)):
    """Retorna agregações complexas (Média, Totais, Máximos) processadas no MongoDB."""
    logger.info(f"Analytics solicitado por usuário: {current_user}")
    stats = mongo.get_aggregated_stats()
    return stats