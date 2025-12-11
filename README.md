# 🗄️ Data Collector — Pipeline de Dados NoSQL

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B?style=for-the-badge&logo=mongodb)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker)

> Um pipeline completo para coleta (ETL), armazenamento e análise de dados não estruturados utilizando MongoDB e Python.

## 📌 Sobre o Projeto

Este projeto implementa um sistema de **Engenharia de Dados** capaz de coletar informações da web (Scraping), processá-las e armazená-las em um banco de dados **NoSQL (MongoDB)**.

Diferente de bancos relacionais, o foco aqui é flexibilidade e performance para grandes volumes de dados. O sistema inclui uma API para consulta e análise estatística em tempo real, utilizando o poder do **Aggregation Framework** do Mongo.

### 🚀 Funcionalidades Principais

* **Pipeline ETL Automatizado:** Extração de dados reais (ex: Mercado Livre), limpeza e sanitização de preços/textos.
* **Inserção Massiva (Bulk Insert):** Otimização para alta performance de escrita.
* **Análise de Dados (Analytics):** Agregações complexas processadas diretamente no banco (Média, Máximos, Mínimos, Contagem por Categoria).
* **Busca Dinâmica:** API flexível para filtrar dados por múltiplos critérios.
* **Ambiente Dockerizado:** Banco de dados e interface administrativa (Mongo Express) rodando em containers.
* **Feedback Visual:** Interface de terminal rica (CLI) com barras de progresso usando a biblioteca `Rich`.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.x
* **Banco de Dados:** MongoDB (via Docker)
* **API Framework:** FastAPI + Uvicorn
* **ETL & Scraping:** Beautiful Soup 4, Requests
* **Drivers & Utils:** Pymongo, Dotenv, Rich
* **Infraestrutura:** Docker Compose

---

## 📂 Estrutura do Projeto

```text
data_collector_mongo/
│
├── api.py               # API REST (FastAPI) para consultas e analytics
├── database.py          # Gerenciador de conexão e queries (Singleton)
├── etl_pipeline.py      # Script de Extração, Transformação e Carga (ETL)
├── docker-compose.yml   # Orquestração do MongoDB + Mongo Express
├── requirements.txt     # Dependências do projeto
└── .env                 # Variáveis de ambiente

Com certeza. Como o projeto está funcional e validado, o foco agora é a apresentação.

Abaixo está um README.md profissional, estruturado para destacar as competências de Engenharia de Dados (ETL, NoSQL, Docker) e Backend. Ele reflete exatamente o estado atual do código (com o Scraper do Mercado Livre e as rotas que já criamos).

Você pode copiar o conteúdo abaixo e salvar como README.md na raiz do projeto.
Markdown

# 🗄️ Data Collector — Pipeline de Dados NoSQL

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![MongoDB](https://img.shields.io/badge/MongoDB-4EA94B?style=for-the-badge&logo=mongodb)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker)

> Um pipeline completo para coleta (ETL), armazenamento e análise de dados não estruturados utilizando MongoDB e Python.

## 📌 Sobre o Projeto

Este projeto implementa um sistema de **Engenharia de Dados** capaz de coletar informações da web (Scraping), processá-las e armazená-las em um banco de dados **NoSQL (MongoDB)**.

Diferente de bancos relacionais, o foco aqui é flexibilidade e performance para grandes volumes de dados. O sistema inclui uma API para consulta e análise estatística em tempo real, utilizando o poder do **Aggregation Framework** do Mongo.

### 🚀 Funcionalidades Principais

* **Pipeline ETL Automatizado:** Extração de dados reais (ex: Mercado Livre), limpeza e sanitização de preços/textos.
* **Inserção Massiva (Bulk Insert):** Otimização para alta performance de escrita.
* **Análise de Dados (Analytics):** Agregações complexas processadas diretamente no banco (Média, Máximos, Mínimos, Contagem por Categoria).
* **Busca Dinâmica:** API flexível para filtrar dados por múltiplos critérios.
* **Ambiente Dockerizado:** Banco de dados e interface administrativa (Mongo Express) rodando em containers.
* **Feedback Visual:** Interface de terminal rica (CLI) com barras de progresso usando a biblioteca `Rich`.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.x
* **Banco de Dados:** MongoDB (via Docker)
* **API Framework:** FastAPI + Uvicorn
* **ETL & Scraping:** Beautiful Soup 4, Requests
* **Drivers & Utils:** Pymongo, Dotenv, Rich
* **Infraestrutura:** Docker Compose

---

## 📂 Estrutura do Projeto

```text
data_collector_mongo/
│
├── api.py               # API REST (FastAPI) para consultas e analytics
├── database.py          # Gerenciador de conexão e queries (Singleton)
├── etl_pipeline.py      # Script de Extração, Transformação e Carga (ETL)
├── docker-compose.yml   # Orquestração do MongoDB + Mongo Express
├── requirements.txt     # Dependências do projeto
└── .env                 # Variáveis de ambiente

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
📡 Endpoints da API
Método	Rota	Descrição
GET	/buscar	Busca produtos com filtros opcionais (categoria, min_preco).
GET	/analytics/resumo	Retorna estatísticas agregadas (média de preços, totais) agrupadas por categoria.
GET	/	Health check da API.
🧠 Lógica de Agregação (MongoDB)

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

👨‍💻 Autor

Gabriel Desenvolvedor Python & Estudante de Ciência da Computação