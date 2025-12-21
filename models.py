from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime

class Produto(BaseModel):
    titulo: str = Field(..., min_length=1, description="Título do produto")
    preco: float = Field(..., ge=0, description="Preço do produto")
    categoria: str = Field(..., min_length=1, description="Categoria do produto")
    url: str = Field(..., description="URL do produto")
    data_captura: str = Field(..., description="Data de captura ISO format")

    @field_validator('preco')
    @classmethod
    def preco_deve_ser_positivo(cls, v):
        if v < 0:
            raise ValueError('Preço deve ser positivo')
        return v

    @field_validator('titulo')
    @classmethod
    def titulo_nao_vazio(cls, v):
        if not v.strip():
            raise ValueError('Título não pode ser vazio')
        return v.strip()

class ProdutoCreate(BaseModel):
    titulo: str
    preco: float
    categoria: str
    url: str

class AnalyticsResponse(BaseModel):
    categoria: str
    media_preco: float
    total_produtos: int
    preco_minimo: float
    preco_maximo: float

class SearchFilters(BaseModel):
    categoria: Optional[str] = None
    min_preco: Optional[float] = None