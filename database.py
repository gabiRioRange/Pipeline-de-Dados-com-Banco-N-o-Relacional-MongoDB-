import logging
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError
from config import settings
from models import Produto
from typing import List, Dict, Any

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MongoManager:
    def __init__(self):
        self.uri = settings.mongo_uri
        self.db_name = settings.db_name
        self.collection_name = settings.collection_name
        self.client = None
        self.db = None
        self.collection = None

    def connect(self):
        try:
            self.client = MongoClient(self.uri)
            self.db = self.client[self.db_name]
            self.collection = self.db[self.collection_name]
            logger.info(f"Conexão com MongoDB '{self.db_name}' estabelecida com sucesso")
        except PyMongoError as e:
            logger.error(f"Erro ao conectar ao MongoDB: {e}")
            raise e

    def setup_indexes(self):
        """Cria índices para otimizar buscas e ordenação."""
        if self.collection is not None:
            try:
                # Índices simples e compostos
                self.collection.create_index([("categoria", ASCENDING)])
                self.collection.create_index([("preco", ASCENDING)])
                self.collection.create_index([("data_captura", DESCENDING)])
                logger.info("Índices criados/verificados com sucesso")
            except PyMongoError as e:
                logger.error(f"Erro ao criar índices: {e}")

    def insert_bulk(self, data_list: List[Dict[str, Any]]):
        """Inserção massiva de documentos com validação."""
        if not data_list:
            logger.warning("Lista de dados vazia para inserção")
            return

        # Validar dados antes da inserção
        validated_data = []
        for item in data_list:
            try:
                produto = Produto(**item)
                validated_data.append(produto.model_dump())
            except Exception as e:
                logger.warning(f"Dado inválido pulado: {e}")

        if not validated_data:
            logger.error("Nenhum dado válido para inserção")
            return

        try:
            result = self.collection.insert_many(validated_data)
            logger.info(f"Sucesso! {len(result.inserted_ids)} documentos inseridos")
        except PyMongoError as e:
            logger.error(f"Erro na inserção em massa: {e}")

    def get_aggregated_stats(self) -> List[Dict[str, Any]]:
        """Pipeline de Agregação: Média de preços e contagem por categoria."""
        pipeline = [
            {
                "$group": {
                    "_id": "$categoria",
                    "media_preco": {"$avg": "$preco"},
                    "total_produtos": {"$sum": 1},
                    "preco_minimo": {"$min": "$preco"},
                    "preco_maximo": {"$max": "$preco"}
                }
            },
            {
                "$sort": {"media_preco": -1}  # Ordenar por média de preço decrescente
            },
            {
                "$project": {
                    "categoria": "$_id",
                    "_id": 0,
                    "media_preco": 1,
                    "total_produtos": 1,
                    "preco_minimo": 1,
                    "preco_maximo": 1
                }
            }
        ]
        try:
            result = list(self.collection.aggregate(pipeline))
            logger.info(f"Agregação executada com sucesso, retornando {len(result)} categorias")
            return result
        except PyMongoError as e:
            logger.error(f"Erro na agregação: {e}")
            return []

    def search_dynamic(self, categoria=None, min_preco=None) -> List[Dict[str, Any]]:
        """Busca dinâmica com filtros opcionais."""
        query = {}
        if categoria:
            query["categoria"] = {"$regex": categoria, "$options": "i"} # Case insensitive
        if min_preco:
            query["preco"] = {"$gte": float(min_preco)}

        try:
            # Retorna sem o _id
            result = list(self.collection.find(query, {"_id": 0}).limit(50))
            logger.info(f"Busca executada, retornando {len(result)} resultados")
            return result
        except PyMongoError as e:
            logger.error(f"Erro na busca: {e}")
            return []
        pipeline = [
            {
                "$group": {
                    "_id": "$categoria",
                    "media_preco": {"$avg": "$preco"},
                    "total_produtos": {"$sum": 1},
                    "preco_minimo": {"$min": "$preco"},
                    "preco_maximo": {"$max": "$preco"}
                }
            },
            {
                "$sort": {"media_preco": -1}  # Ordenar por média de preço decrescente
            },
            {
                "$project": {
                    "categoria": "$_id",
                    "_id": 0,
                    "media_preco": {"$round": ["$media_preco", 2]}, # Arredondar
                    "total_produtos": 1,
                    "preco_minimo": 1,
                    "preco_maximo": 1
                }
            }
        ]
        return list(self.collection.aggregate(pipeline))

    def search_dynamic(self, categoria=None, min_preco=None):
        """Busca dinâmica com filtros opcionais."""
        query = {}
        if categoria:
            query["categoria"] = {"$regex": categoria, "$options": "i"} # Case insensitive
        if min_preco:
            query["preco"] = {"$gte": float(min_preco)}

        # Retorna sem o _id (ou converte para string se necessário)
        return list(self.collection.find(query, {"_id": 0}).limit(50))