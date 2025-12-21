import pytest
from models import Produto, ProdutoCreate, AnalyticsResponse
from database import MongoManager
from config import settings
from datetime import datetime
import mongomock

@pytest.fixture
def mock_mongo():
    """Fixture para mock do MongoDB."""
    with mongomock.MongoClient() as client:
        db = client[settings.db_name]
        collection = db[settings.collection_name]
        yield collection

@pytest.fixture
def sample_produto():
    """Fixture com dados de produto de exemplo."""
    return {
        "titulo": "iPhone 13",
        "preco": 4500.00,
        "categoria": "Iphone",
        "url": "https://mercado.com/iphone13",
        "data_captura": datetime.now().isoformat()
    }

class TestProdutoModel:
    def test_produto_valido(self, sample_produto):
        """Testa criação de produto válido."""
        produto = Produto(**sample_produto)
        assert produto.titulo == "iPhone 13"
        assert produto.preco == 4500.00
        assert produto.categoria == "Iphone"

    def test_produto_preco_negativo(self):
        """Testa validação de preço negativo."""
        with pytest.raises(ValueError):
            Produto(
                titulo="Produto Teste",
                preco=-100.0,
                categoria="Teste",
                url="http://teste.com",
                data_captura=datetime.now().isoformat()
            )

    def test_produto_titulo_vazio(self):
        """Testa validação de título vazio."""
        with pytest.raises(ValueError):
            Produto(
                titulo="",
                preco=100.0,
                categoria="Teste",
                url="http://teste.com",
                data_captura=datetime.now().isoformat()
            )

class TestMongoManager:
    def test_insert_bulk_valido(self, mock_mongo, sample_produto):
        """Testa inserção em massa de dados válidos."""
        # Mock da conexão
        manager = MongoManager()
        manager.collection = mock_mongo

        dados = [sample_produto]
        manager.insert_bulk(dados)

        # Verifica se foi inserido
        assert mock_mongo.count_documents({}) == 1

    def test_insert_bulk_invalido(self, mock_mongo):
        """Testa inserção de dados inválidos."""
        manager = MongoManager()
        manager.collection = mock_mongo

        dados_invalidos = [{"titulo": "", "preco": -10.0}]  # Dados inválidos
        manager.insert_bulk(dados_invalidos)

        # Não deve inserir dados inválidos
        assert mock_mongo.count_documents({}) == 0

    def test_search_dynamic(self, mock_mongo, sample_produto):
        """Testa busca dinâmica."""
        manager = MongoManager()
        manager.collection = mock_mongo

        # Insere dados de teste
        mock_mongo.insert_one(sample_produto)

        # Busca por categoria
        resultados = manager.search_dynamic(categoria="Iphone")
        assert len(resultados) == 1
        assert resultados[0]["titulo"] == "iPhone 13"

        # Busca por preço mínimo
        resultados = manager.search_dynamic(min_preco=4000.0)
        assert len(resultados) == 1

        # Busca sem resultados
        resultados = manager.search_dynamic(categoria="Não existe")
        assert len(resultados) == 0

    def test_aggregated_stats(self, mock_mongo, sample_produto):
        """Testa agregação de estatísticas."""
        manager = MongoManager()
        manager.collection = mock_mongo

        # Insere múltiplos produtos
        produtos = [
            sample_produto,
            {**sample_produto, "titulo": "iPhone 14", "preco": 5500.0},
            {**sample_produto, "titulo": "Geladeira", "preco": 2500.0, "categoria": "Geladeira"}
        ]

        for produto in produtos:
            mock_mongo.insert_one(produto)

        stats = manager.get_aggregated_stats()

        # Deve ter estatísticas para as categorias
        categorias = [s["categoria"] for s in stats]
        assert "Iphone" in categorias
        assert "Geladeira" in categorias

        # Verifica estatísticas da categoria Iphone
        iphone_stats = next(s for s in stats if s["categoria"] == "Iphone")
        assert iphone_stats["total_produtos"] == 2
        assert iphone_stats["media_preco"] == 5000.0  # (4500 + 5500) / 2