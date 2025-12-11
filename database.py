import os
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import PyMongoError
from dotenv import load_dotenv
from rich.console import Console

# Carregar variáveis de ambiente
load_dotenv()
console = Console()

class MongoManager:
    def __init__(self):
        self.uri = os.getenv("MONGO_URI")
        self.db_name = os.getenv("DB_NAME")
        self.collection_name = os.getenv("COLLECTION_NAME")
        self.client = None
        self.db = None
        self.collection = None

    def connect(self):
        try:
            self.client = MongoClient(self.uri)
            self.db = self.client[self.db_name]
            self.collection = self.db[self.collection_name]
            console.print(f"[bold green]✔ Conexão com MongoDB '{self.db_name}' estabelecida![/bold green]")
        except PyMongoError as e:
            console.print(f"[bold red]❌ Erro ao conectar ao MongoDB: {e}[/bold red]")
            raise e

    def setup_indexes(self):
        """Cria índices para otimizar buscas e ordenação."""
        if self.collection is not None:
            # Índices simples e compostos
            self.collection.create_index([("categoria", ASCENDING)])
            self.collection.create_index([("preco", ASCENDING)])
            self.collection.create_index([("data_captura", DESCENDING)])
            console.print("[blue]ℹ Índices criados/verificados com sucesso.[/blue]")

    def insert_bulk(self, data_list):
        """Inserção massiva de documentos."""
        if not data_list:
            return
        try:
            result = self.collection.insert_many(data_list)
            console.print(f"[bold green]✔ Sucesso![/bold green] {len(result.inserted_ids)} documentos inseridos.")
        except PyMongoError as e:
            console.print(f"[bold red]❌ Erro na inserção em massa: {e}[/bold red]")

    def get_aggregated_stats(self):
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