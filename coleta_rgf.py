import urllib.request
import urllib.error
import json
import csv
import time
import urllib.parse
import os

municipios = {
    'Banabuiú': 2301851, 
    'Boa Viagem': 2302404, 
    'Choró': 2303931, 
    'Ibaretama': 2305266,
    'Madalena': 2307635,
    'Quixadá': 2311306,
    'Quixeramobim': 2311405
}

anos = [2024, 2025]
poder = 'E'
periodicidades = {
    'Q': [1, 2, 3],
    'S': [1, 2]
}
tipos_demonstrativo = ['RGF', 'RGF Simplificado']

url_base = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/rgf"
todos_registros = []
consultas_realizadas = 0
maior_num_registros = 0
consulta_maior_num_registros = None

colunas_preferidas = ['exercicio', 'instituicao', 'cod_ibge', 'uf', 'populacao', 'periodo', 'periodicidade', 'co_poder', 'anexo', 'rotulo', 'coluna', 'cod_conta', 'conta', 'valor']
csv_file = "dados_rgf_quixeramobim.csv"

# Remove arquivo se existir
if os.path.exists(csv_file):
    os.remove(csv_file)

header_written = False

for municipio, id_ente in municipios.items():
    print(f"[{municipio}] Iniciando coleta...", flush=True)
    for ano in anos:
        for periodicidade, periodos in periodicidades.items():
            for periodo in periodos:
                for tipo_dem in tipos_demonstrativo:
                    params = {
                        'an_exercicio': ano,
                        'in_periodicidade': periodicidade,
                        'nr_periodo': periodo,
                        'co_tipo_demonstrativo': tipo_dem,
                        'id_ente': id_ente,
                        'co_poder': poder
                    }
                    
                    query_string = urllib.parse.urlencode(params)
                    url = f"{url_base}?{query_string}"
                    consultas_realizadas += 1
                    
                    max_retries = 3
                    sucesso = False
                    
                    for attempt in range(max_retries):
                        try:
                            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                            with urllib.request.urlopen(req, timeout=10) as response:
                                data = json.loads(response.read().decode('utf-8'))
                                items = data.get('items', [])
                                
                                if items:
                                    todos_registros.extend(items)
                                    
                                    if len(items) > maior_num_registros:
                                        maior_num_registros = len(items)
                                        consulta_maior_num_registros = params
                                    
                                    # Append to CSV
                                    with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
                                        writer = csv.DictWriter(f, fieldnames=colunas_preferidas, extrasaction='ignore')
                                        if not header_written:
                                            writer.writeheader()
                                            header_written = True
                                        for registro in items:
                                            writer.writerow(registro)
                                            
                                print(f"[{municipio}] {ano} {periodicidade}{periodo} {tipo_dem} -> {len(items)} registros", flush=True)
                                sucesso = True
                                time.sleep(0.3)
                                break 
                        except Exception as e:
                            print(f"[{municipio}] Erro: {ano} {periodicidade}{periodo} {tipo_dem} - {e}", flush=True)
                            time.sleep(1)
                    
                    if not sucesso:
                        print(f"[{municipio}] Falhou todas as tentativas para {ano} {periodicidade}{periodo} {tipo_dem}", flush=True)

print("\n--- RESUMO DA COLETA ---", flush=True)
print(f"Total de consultas realizadas: {consultas_realizadas}", flush=True)
print(f"Total de registros coletados: {len(todos_registros)}", flush=True)
print(f"Consulta que retornou mais registros: {consulta_maior_num_registros} ({maior_num_registros} registros)", flush=True)

registros_por_municipio = {}
for reg in todos_registros:
    inst = reg.get('instituicao', str(reg.get('cod_ibge')))
    registros_por_municipio[inst] = registros_por_municipio.get(inst, 0) + 1

print("\nRegistros por município:", flush=True)
for mun, count in registros_por_municipio.items():
    print(f"{mun}: {count}", flush=True)
