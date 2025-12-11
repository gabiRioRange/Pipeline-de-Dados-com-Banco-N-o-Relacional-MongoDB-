from fastapi import FastAPI, Query
from database import MongoManager
from typing import Optional, List

app = FastAPI(title="Data Collector API", description="API para consulta de dados no MongoDB")

# Instância global do banco
mongo = MongoManager()

@app.on_event("startup")
def startup_db_client():
    mongo.connect()

@app.get("/")
def read_root():
    return {"message": "API Data Collector Online 🚀", "docs": "/docs"}

@app.get("/buscar")
def buscar_produtos(
    categoria: Optional[str] = Query(None, description="Filtra por categoria"),
    min_preco: Optional[float] = Query(None, description="Preço mínimo")
):
    """Endpoint para busca dinâmica com filtros."""
    resultados = mongo.search_dynamic(categoria, min_preco)
    return {
        "filtros_aplicados": {"categoria": categoria, "min_preco": min_preco},
        "total_encontrado": len(resultados),
        "resultados": resultados
    }

@app.get("/analytics/resumo")
def get_analytics():
    """Retorna agregações complexas (Média, Totais, Máximos) processadas no MongoDB."""
    stats = mongo.get_aggregated_stats()
    return {"analytics": stats}