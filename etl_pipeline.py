import requests
from bs4 import BeautifulSoup
from datetime import datetime
from rich.progress import track
from rich.console import Console
from database import MongoManager
from models import Produto
from config import settings
import re
import time
import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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

@retry(
    stop=stop_after_attempt(settings.max_retries),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    retry=retry_if_exception_type(requests.RequestException)
)
def make_request(url: str) -> requests.Response:
    """Faz requisição HTTP com retry automático."""
    response = requests.get(url, headers=HEADERS, timeout=settings.timeout)
    response.raise_for_status()
    return response

def scrape_product_urls(urls):
    """
    Faz scraping de URLs específicas de produtos.
    """
    produtos = []

    for url in track(urls, description="[green]Scraping URLs..."):
        try:
            logger.info(f"Processando URL: {url}")
            produto = scrape_single_product(url)
            if produto:
                produtos.append(produto)
                logger.info(f"Produto extraído: {produto['titulo'][:50]}...")
            else:
                logger.warning(f"Nenhum produto extraído de: {url}")

        except Exception as e:
            logger.error(f"Erro ao processar URL {url}: {e}")
            continue

    return produtos

def scrape_single_product(url):
    """
    Extrai informações de um produto de uma URL específica.
    """
    try:
        response = make_request(url)
        soup = BeautifulSoup(response.content, 'html.parser')

        # Detectar o site baseado na URL
        if 'terabyteshop' in url:
            return scrape_terabyteshop(soup, url)
        elif 'pichau' in url:
            return scrape_pichau(soup, url)
        elif 'mercadolivre' in url:
            return scrape_mercadolivre_single(soup, url)
        elif 'amazon' in url:
            return scrape_amazon(soup, url)
        elif 'fgtec' in url:
            return scrape_fgtec(soup, url)
        elif 'kabum' in url:
            return scrape_kabum(soup, url)
        else:
            logger.warning(f"Site não suportado: {url}")
            return None

    except Exception as e:
        logger.error(f"Erro ao fazer scraping de {url}: {e}")
        return None

def scrape_terabyteshop(soup, url):
    """Extrai dados do Terabyte Shop."""
    try:
        # Título
        titulo_elem = soup.find('h1', class_='tit-prod')
        titulo = titulo_elem.text.strip() if titulo_elem else "Produto Terabyte Shop"

        # Preço
        preco_elem = soup.find('div', class_='val-prod')
        if preco_elem:
            preco_texto = preco_elem.find('strong')
            preco = limpar_preco(preco_texto.text if preco_texto else "0")
        else:
            preco = 0.0

        return {
            "titulo": titulo,
            "preco": preco,
            "categoria": "Processador",
            "url": url,
            "data_captura": datetime.now().isoformat(),
            "fonte": "Terabyte Shop"
        }
    except Exception as e:
        logger.error(f"Erro no scraping Terabyte Shop: {e}")
        return None

def scrape_pichau(soup, url):
    """Extrai dados da Pichau."""
    try:
        # Título
        titulo_elem = soup.find('h1', {'data-cy': 'product-title'})
        titulo = titulo_elem.text.strip() if titulo_elem else "Produto Pichau"

        # Preço
        preco_elem = soup.find('div', {'data-cy': 'product-price'})
        if preco_elem:
            preco_texto = preco_elem.find('span', class_='price')
            preco = limpar_preco(preco_texto.text if preco_texto else "0")
        else:
            preco = 0.0

        return {
            "titulo": titulo,
            "preco": preco,
            "categoria": "Processador",
            "url": url,
            "data_captura": datetime.now().isoformat(),
            "fonte": "Pichau"
        }
    except Exception as e:
        logger.error(f"Erro no scraping Pichau: {e}")
        return None

def scrape_mercadolivre_single(soup, url):
    """Extrai dados do Mercado Livre (produto único)."""
    try:
        # Título
        titulo_elem = soup.find('h1', class_='ui-pdp-title')
        titulo = titulo_elem.text.strip() if titulo_elem else "Produto Mercado Livre"

        # Preço
        preco_elem = soup.find('span', class_='andes-money-amount__fraction')
        preco = limpar_preco(preco_elem.text if preco_elem else "0")

        return {
            "titulo": titulo,
            "preco": preco,
            "categoria": "Processador",
            "url": url,
            "data_captura": datetime.now().isoformat(),
            "fonte": "Mercado Livre"
        }
    except Exception as e:
        logger.error(f"Erro no scraping Mercado Livre: {e}")
        return None

def scrape_amazon(soup, url):
    """Extrai dados da Amazon."""
    try:
        # Título
        titulo_elem = soup.find('span', id='productTitle')
        titulo = titulo_elem.text.strip() if titulo_elem else "Produto Amazon"

        # Preço
        preco_elem = soup.find('span', class_='a-price-whole')
        if preco_elem:
            centavos_elem = soup.find('span', class_='a-price-fraction')
            preco_texto = f"{preco_elem.text},{centavos_elem.text if centavos_elem else '00'}"
            preco = limpar_preco(preco_texto)
        else:
            preco = 0.0

        return {
            "titulo": titulo,
            "preco": preco,
            "categoria": "Processador",
            "url": url,
            "data_captura": datetime.now().isoformat(),
            "fonte": "Amazon"
        }
    except Exception as e:
        logger.error(f"Erro no scraping Amazon: {e}")
        return None

def scrape_fgtec(soup, url):
    """Extrai dados da FGTEC."""
    try:
        # Título
        titulo_elem = soup.find('h1', class_='product-title')
        titulo = titulo_elem.text.strip() if titulo_elem else "Produto FGTEC"

        # Preço
        preco_elem = soup.find('span', class_='price')
        preco = limpar_preco(preco_elem.text if preco_elem else "0")

        return {
            "titulo": titulo,
            "preco": preco,
            "categoria": "Processador",
            "url": url,
            "data_captura": datetime.now().isoformat(),
            "fonte": "FGTEC"
        }
    except Exception as e:
        logger.error(f"Erro no scraping FGTEC: {e}")
        return None

def scrape_kabum(soup, url):
    """Extrai dados do Kabum."""
    try:
        # Título
        titulo_elem = soup.find('h1', {'data-cy': 'product-title'})
        titulo = titulo_elem.text.strip() if titulo_elem else "Produto Kabum"

        # Preço
        preco_elem = soup.find('span', class_='price-current')
        preco = limpar_preco(preco_elem.text if preco_elem else "0")

        return {
            "titulo": titulo,
            "preco": preco,
            "categoria": "Processador",
            "url": url,
            "data_captura": datetime.now().isoformat(),
            "fonte": "Kabum"
        }
    except Exception as e:
        logger.error(f"Erro no scraping Kabum: {e}")
        return None

def scrape_mercadolivre(termo_busca):
    """
    Faz a Extração (Scraping) de dados reais do Mercado Livre com melhorias.
    """
    url = f"https://lista.mercadolivre.com.br/{termo_busca}"

    try:
        logger.info(f"Iniciando scraping para categoria: {termo_busca}")
        response = make_request(url)
    except requests.RequestException as e:
        logger.error(f"Erro ao acessar {url}: {e}")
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

            # Validação básica antes de criar o documento
            if preco_final <= 0 or not titulo or titulo == "Sem Título":
                continue

            # Monta o objeto (Documento)
            doc = {
                "titulo": titulo,
                "preco": preco_final,
                "categoria": termo_busca.capitalize(), # Usamos o termo de busca como categoria
                "url": url_produto,
                "data_captura": datetime.now().isoformat()
            }

            # Validar com Pydantic
            try:
                Produto(**doc)
                produtos.append(doc)
            except Exception as e:
                logger.warning(f"Produto inválido pulado: {e}")

        except Exception as e:
            # Se um produto der erro, pulamos para o próximo sem quebrar o script
            logger.warning(f"Erro ao processar produto: {e}")
            continue

    logger.info(f"Extraídos {len(produtos)} produtos válidos para categoria {termo_busca}")
    return produtos

def run_pipeline_urls():
    """Pipeline para testar URLs específicas de produtos."""
    mongo = MongoManager()
    mongo.connect()
    mongo.setup_indexes()

    # URLs dos produtos fornecidas pelo usuário
    urls_produtos = [
        "https://www.terabyteshop.com.br/produto/27326/processador-amd-ryzen-5-8600g-43ghz-50ghz-turbo-6-cores-12-threads-am5-com-cooler-amd-wraith-stealth-100-100001237box?p=139255&utm_source=meupcnet&utm_medium=afiliados&utm_campaign=meupcnet",
        "https://www.pichau.com.br/processador-amd-ryzen-5-8600g-6-core-12-threads-4-3ghz-5-0ghz-turbo-cache-22mb-am5-100-100001237box?utm_source=meupcnet&utm_medium=afiliados&utm_campaign=meupcnet",
        "https://www.mercadolivre.com.br/social/meupcnet?matt_word=meupcnet&matt_tool=14133480&forceInApp=true&ref=BKrGiHR465UNvYDMEhdgqmSg26r2eUMCxS1Dd8ZRMQ2zhBZATr5OPT%2BEnv%2B63LWw65RWQ2o%2FNJ3ldX0Cuax42UhKBzlZGSjW%2BAUouJAUMXqQHhlkS6udeAslbrK5wIZC6vGzL8LvaVBtL7F4RC49jJErp%2FE2NNBzVuxtwSPtSTvl6xqWhi0RnF5V8uSfThbTvLyn3t4%3D",
        "https://www.amazon.com.br/dp/B0CQ4GYTTX?tag=craftmybox-20&linkCode=ogi&th=1&psc=1&aod=1",
        "https://www.fgtec.com.br/processador-amd-ryzen-5-8600g-4-3ghz-5-0ghz-max-turbo-am5-100-100001237box?utm_source=meupcnet&utm_medium=afiliados&utm_campaign=meupcnet",
        "https://www.kabum.com.br/produto/520365/processador-amd-ryzen-5-8600g-4-3-ghz-5-0ghz-max-turbo-cache-6mb-6-nucleos-12-threads-am5-video-integrado-100-100001237box"
    ]

    console.print(f"[bold yellow]🚀 Iniciando Scraper de URLs Específicas...[/bold yellow]")
    console.print(f"Total de URLs a processar: {len(urls_produtos)}")

    # Extrair dados das URLs
    produtos_coletados = scrape_product_urls(urls_produtos)

    # Filtrar produtos válidos (com preço > 0)
    produtos_validos = [p for p in produtos_coletados if p and p.get('preco', 0) > 0]

    console.print(f"[blue]📊 Produtos coletados: {len(produtos_coletados)}[/blue]")
    console.print(f"[green]✅ Produtos válidos: {len(produtos_validos)}[/green]")

    # Mostrar resumo dos produtos
    for produto in produtos_validos:
        console.print(f"• {produto['fonte']}: R$ {produto['preco']:.2f} - {produto['titulo'][:60]}...")

    # Inserir no banco se houver produtos válidos
    if produtos_validos:
        mongo.insert_bulk(produtos_validos)
        console.print(f"[bold green]💾 {len(produtos_validos)} produtos salvos no MongoDB![/bold green]")
    else:
        console.print("[red]❌ Nenhum produto válido para salvar[/red]")

    logger.info(f"Pipeline URLs concluído: {len(produtos_validos)} produtos válidos coletados")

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

        # Rate limiting: pausa entre categorias
        if categoria != categorias_alvo[-1]:  # Não pausa na última
            time.sleep(settings.request_delay)

    console.print(f"[bold green]✨ Pipeline Finalizado![/bold green] Total de {len(total_coletado)} produtos reais salvos.")
    logger.info(f"Pipeline ETL concluído com {len(total_coletado)} produtos coletados")

if __name__ == "__main__":
    # Para testar URLs específicas, use run_pipeline_urls()
    run_pipeline_urls()