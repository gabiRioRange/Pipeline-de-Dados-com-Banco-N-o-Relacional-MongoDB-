from api import app, mongo
from fastapi.testclient import TestClient

# Conectar ao MongoDB
mongo.connect()

client = TestClient(app)

# Login
response = client.post('/auth/login', json={'username': 'admin', 'password': 'admin'})
token = response.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

print('=== DADOS COLETADOS DOS PRODUTOS ===')
print()

print('📊 ANALYTICS POR CATEGORIA:')
response = client.get('/analytics/resumo', headers=headers)
analytics = response.json()
print(f'Total de categorias encontradas: {len(analytics)}')
for item in analytics:
    categoria = item['categoria']
    media = item['media_preco']
    total = item['total_produtos']
    print(f'• {categoria}: R$ {media:.2f} (média), {total} produtos')

print()
print('🔍 BUSCA DE PROCESSADORES:')
response = client.get('/buscar?categoria=Processador', headers=headers)
data = response.json()
print(f'Total de produtos encontrados: {data["total_encontrado"]}')

print()
print('📋 DETALHES DOS PRODUTOS:')
for produto in data['resultados']:
    fonte = produto.get('fonte', 'Desconhecida')
    preco = produto['preco']
    titulo = produto['titulo'][:50]
    print(f'• {fonte}: R$ {preco:.2f} - {titulo}...')

print()
print('✅ Teste concluído com sucesso!')