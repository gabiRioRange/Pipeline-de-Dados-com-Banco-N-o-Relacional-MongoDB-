import requests
from bs4 import BeautifulSoup
from datetime import datetime
from rich.progress import track
from rich.console import Console
from database import MongoManager
import re

console = Console()

# Cabeçalhos para simular um navegador real (evita bloqueios simples)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

def limpar_preco(preco_texto):
    """
    Transforma 'R$ 1.200,50' em float 1200.50
    """
    if not preco_texto:
        return 0.0
    try:
        # Remove R$, pontos e espaços
        limpo = re.sub(r'[^\d,]', '', preco_texto)
        # Troca vírgula por ponto
        limpo = limpo.replace(',', '.')
        return float(limpo)
    except:
        return 0.0

def scrape_mercadolivre(termo_busca):
    """
    Faz a Extração (Scraping) de dados reais do Mercado Livre.
    """
    url = f"https://lista.mercadolivre.com.br/{termo_busca}"
    response = requests.get(url, headers=HEADERS)
    
    if response.status_code != 200:
        console.print(f"[red]Erro ao acessar {url}[/red]")
        return []

    soup = BeautifulSoup(response.content, 'html.parser')
    produtos = []

    # O seletor pode variar, mas este é o padrão atual de listas do ML
    # Buscando os cards de produtos
    itens = soup.find_all('li', class_='ui-search-layout__item')

    for item in itens:
        try:
            # 1. Extração do Título
            titulo_tag = item.find('h2', class_='ui-search-item__title')
            # Fallback para o novo layout 'poly' do ML se o antigo falhar
            if not titulo_tag:
                titulo_tag = item.find('a', class_='poly-component__title')
            
            titulo = titulo_tag.text.strip() if titulo_tag else "Sem Título"

            # 2. Extração do Link
            link_tag = item.find('a', class_='ui-search-link')
            if not link_tag:
                link_tag = item.find('a', class_='poly-component__title') # Novo layout o link está no título
            
            url_produto = link_tag['href'] if link_tag else ""

            # 3. Extração do Preço
            # Tenta achar o container de preço
            preco_container = item.find('div', class_='ui-search-price__second-line')
            if not preco_container:
                 preco_container = item.find('div', class_='poly-price__current') # Novo layout

            preco_tag = preco_container.find('span', class_='andes-money-amount__fraction') if preco_container else None
            
            preco_texto = preco_tag.text if preco_tag else "0"
            preco_final = limpar_preco(preco_texto)

            # Monta o objeto (Documento)
            doc = {
                "titulo": titulo,
                "preco": preco_final,
                "categoria": termo_busca.capitalize(), # Usamos o termo de busca como categoria
                "url": url_produto,
                "data_captura": datetime.now().isoformat()
            }
            produtos.append(doc)

        except Exception as e:
            # Se um produto der erro, pulamos para o próximo sem quebrar o script
            continue

    return produtos

def run_pipeline():
    mongo = MongoManager()
    mongo.connect()
    # Opcional: Limpar o banco antes de começar para não misturar com dados fake
    # mongo.collection.delete_many({}) 
    
    mongo.setup_indexes()

    # Lista de coisas que queremos monitorar
    categorias_alvo = ["iphone", "geladeira", "notebook", "monitor gamer", "cafeteira"]
    
    console.print(f"[bold yellow]🚀 Iniciando Scraper de Dados Reais...[/bold yellow]")

    total_coletado = []

    # Loop de Extração
    for categoria in track(categorias_alvo, description="[green]Scraping ML..."):
        dados_categoria = scrape_mercadolivre(categoria)
        total_coletado.extend(dados_categoria)
        # Inserimos a cada categoria para garantir (micro-batch)
        if dados_categoria:
            mongo.insert_bulk(dados_categoria)

    console.print(f"[bold green]✨ Pipeline Finalizado![/bold green] Total de {len(total_coletado)} produtos reais salvos.")

if __name__ == "__main__":
    run_pipeline()