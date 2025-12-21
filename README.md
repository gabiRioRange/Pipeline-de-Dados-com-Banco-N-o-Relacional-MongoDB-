# 🗄️ Data Collector — Pipeline de Dados NoSQL

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B?style=for-the-badge&logo=mongodb)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker)

> Um pipeline completo para coleta (ETL), armazenamento e análise de dados não estruturados utilizando MongoDB e Python.

## 📌 Sobre o Projeto

Este projeto implementa um sistema de **Engenharia de Dados** capaz de coletar informações da web (Scraping), processá-las e armazená-las em um banco de dados **NoSQL (MongoDB)**.

Diferente de bancos relacionais, o foco aqui é flexibilidade e performance para grandes volumes de dados. O sistema inclui uma API para consulta e análise estatística em tempo real, utilizando o poder do **Aggregation Framework** do Mongo.

## 🚀 Funcionalidades Principais

* **Pipeline ETL Automatizado:** Extração de dados reais (Scraping) com retry e rate limiting
* **Inserção Massiva (Bulk Insert):** Otimização para alta performance de escrita
* **Análise de Dados (Analytics):** Agregações complexas processadas diretamente no banco (Média, Máximos, Mínimos, Contagem por Categoria)
* **Busca Dinâmica:** API flexível para filtrar dados por múltiplos critérios
* **Autenticação JWT:** Segurança para endpoints da API
* **Validação de Dados:** Modelos Pydantic para garantia de integridade
* **Logs Estruturados:** Logging completo para monitoramento
* **Testes Unitários:** Cobertura de testes com pytest
* **Ambiente Dockerizado:** Banco de dados e interface administrativa (Mongo Express) rodando em containers
* **Feedback Visual:** Interface de terminal rica (CLI) com barras de progresso usando a biblioteca `Rich`

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.10+
* **Banco de Dados:** MongoDB (via Docker)
* **API Framework:** FastAPI + Uvicorn + JWT Authentication
* **ETL & Scraping:** Beautiful Soup 4, Requests, Tenacity (retry)
* **Validação:** Pydantic
* **Drivers & Utils:** Pymongo, Dotenv, Rich, PassLib
* **Testes:** pytest, mongomock
* **Infraestrutura:** Docker Compose

---

## 📂 Estrutura do Projeto

```text
data_collector_mongo/
│
├── api.py               # API REST (FastAPI) com autenticação JWT
├── database.py          # Gerenciador de conexão e queries (Singleton)
├── etl_pipeline.py      # Script de Extração, Transformação e Carga (ETL)
├── config.py            # Configurações centralizadas com Pydantic
├── models.py            # Modelos de dados e validação Pydantic
├── test_main.py         # Testes unitários com pytest
├── docker-compose.yml   # Orquestração do MongoDB + Mongo Express
├── requirements.txt     # Dependências do projeto
├── .env                 # Variáveis de ambiente
└── README.md            # Documentação
```
⚡ Como Executar
1. Pré-requisitos

Certifique-se de ter instalado:

    Docker & Docker Compose

    Python 3.10+

2. Configuração do Ambiente

Clone o repositório e instale as dependências:

Bash

# Clone o projeto
    git clone [https://github.com/gabiRioRange/data-collector-mongo.git](https://github.com/gabiRioRange/data-collector-mongo.git)
    
    cd data-collector-mongo

# Crie um ambiente virtual

    python -m venv .venv

# Ative o ambiente (Windows)

    .venv\Scripts\activate

# Instale as bibliotecas

    pip install -r requirements.txt

3. Subindo o Banco de Dados

Inicie os containers do MongoDB e do Mongo Express:
Bash

    docker compose up -d

MongoDB: Porta 27017

Mongo Express (Interface Visual): http://localhost:8081

        Login: admin

        Senha: pass

4. Rodando o Pipeline ETL

Execute o script para coletar dados reais (Scraping) e popular o banco:
Bash

    python etl_pipeline.py

Você verá uma barra de progresso no terminal enquanto os dados são coletados e inseridos.
5. Iniciando a API

Suba o servidor para consultar os dados:
Bash

    uvicorn api:app --reload

Acesse a documentação interativa em: http://127.0.0.1:8000/docs

**Autenticação:** Use o endpoint `/auth/login` com usuário `admin` e senha `admin123` para obter um token JWT.

6. Executando Testes

Execute os testes unitários:
Bash

    pytest test_main.py -v

## 📡 Endpoints da API

Método	Rota	Descrição	Autenticação

    POST	/auth/login	Autenticação e geração de token JWT	Não
    GET	/buscar	Busca produtos com filtros opcionais (categoria, min_preco)	Sim
    GET	/analytics/resumo	Retorna estatísticas agregadas agrupadas por categoria	Sim
    GET	/	Health check da API	Não

## 🧠 Lógica de Agregação (MongoDB)

Um dos diferenciais do projeto é o uso do pipeline de agregação para processamento performático. Exemplo da lógica utilizada:
JavaScript

    [
      { "$group": {
          "_id": "$categoria",
          "media_preco": { "$avg": "$preco" },
          "total_produtos": { "$sum": 1 }
      }},
      { "$sort": { "media_preco": -1 }}
    ]

## � Melhorias Implementadas

### Segurança
- **Autenticação JWT:** Todos os endpoints sensíveis requerem token de acesso
- **Validação de Dados:** Modelos Pydantic garantem integridade dos dados

### Robustez
- **Retry Automático:** Mecanismo de retry com backoff exponencial para scraping
- **Rate Limiting:** Controle de frequência de requests para evitar bloqueios
- **Logs Estruturados:** Logging completo com níveis apropriados

### Qualidade de Código
- **Testes Unitários:** Cobertura de testes com pytest e mongomock
- **Configuração Centralizada:** Settings gerenciados via Pydantic
- **Tratamento de Erros:** Exceções apropriadas e mensagens claras

### Performance
- **Validação Pré-Inserção:** Dados validados antes de enviar ao banco
- **Micro-batching:** Inserção otimizada por categoria

## �👨‍💻 Autor

Gabriel Desenvolvedor Python & Estudante de Ciência da Computação
