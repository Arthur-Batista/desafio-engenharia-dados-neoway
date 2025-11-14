# scraper.py
import json 
from playwright.sync_api import Page
from typing import List, Dict, Any, Optional
from utils import is_valid_artist_url
import pandas as pd

LINK_PREFIXO = "https://www.discogs.com"

def get_artist_urls(page: Page, limit: int) -> List[str]:

    # Fiz o try pois já ocorreu mudança de semântica no html do site 
    # try:
    #     pagina_genero = page.get_by_role("link", name="Rock").nth(0)
    #     pagina_genero.click() 
        
    # except:
    #     pagina_genero = page.get_by_role("button", name="Rock").nth(0)
    #     pagina_genero.click()

    page.locator('a:has-text("Rock"), button:has-text("Rock")').first.click()

        
    # page.wait_for_selector(".card-artist-name") 
    print("[ACESSANDO GÊNERO ROCK]")
    
    artistas_encontrados = set()
    
    while len(artistas_encontrados) < limit:
        try:
            # Pode ser que tenha menos que 10 artistas únicos em uma página
            # Com esse while loop o bot continua buscando até atingir o limite (nesse caso 10)
            while len(artistas_encontrados) < limit:
                page.wait_for_selector('[role="list"]', timeout=10000)
                artist_links_locator = page.locator('div[role="list"] a[href^="/artist/"]')

                artist_data = artist_links_locator.evaluate_all(
                    """
                    elements => elements.map(el => ({
                        name: el.innerText.trim(),
                        href: el.href
                    }))
                    """
                )


                for artist in artist_data:
                    if len(artistas_encontrados) >= 10:
                        break


                    href = artist["href"]
                    if is_valid_artist_url(href):
                        artistas_encontrados.add(href)



                if len(artistas_encontrados) >= limit:
                    break 
                    
                try:
                    next_button = page.get_by_role("link", name="Próxima").nth(0)
                    next_button.click()
                    page.wait_for_selector(".card-artist-name", timeout=10000)
                
                
                    
                except Exception as e:
                    break
            
        except:

            page.wait_for_selector('[role="list"]', timeout=10000)
            artist_links_locator = page.locator('div[role="list"] a[href^="/artist/"]')

            # Com o evaluate é executado um script dentro da página que captura
            # o nome (innerText) e o link (href) de TODOS os elementos de uma só vez.
            artist_data = artist_links_locator.evaluate_all(
                """
                elements => elements.map(el => ({
                    name: el.innerText.trim(),
                    href: el.href
                }))
                """
            )

                
            if is_valid_artist_url(artist['href']):
                artistas_encontrados.add(artist['href'])

            if len(artistas_encontrados) >= limit:
                break 
                
            
            try:
                next_button = page.get_by_role("link", name="Next").nth(0)
                next_button.click()
                page.wait_for_selector('[role="listitem"]', timeout=10000)
                
            except Exception as e:
                break

            

    return list(artistas_encontrados)[:limit]

def get_data_from_json(page: Page) -> Dict[str, Any]:
    """
    Função auxiliar que localiza e parseia o JSON principal '#dsdata'.
    """

    json_ld_selector = "#dsdata"
    page.wait_for_selector(json_ld_selector, state='attached', timeout=5000)
    json_ld_string = page.locator(json_ld_selector).text_content()
    return json.loads(json_ld_string)


def extrair_dados_albuns(json_completo, page):
    """
    Carrega o JSON do artista, encontra todos os álbuns e extrai
    os detalhes das faixas de cada um.
    """
    
    PREFIXO_URL = "https://www.discogs.com"
    data = json_completo

    # Acessar o Dicionário de Dados Principal -
    data_root = data.get('data', {})
    if not data_root:
        print("Dicionário 'data' não encontrado no JSON.")
        return None
    
    # Encontrar a Chave do Artista Principal
    artist_key = None
    for key in data_root.keys():
        if key.startswith('Artist:'):
            artist_key = key
            break
            
    if not artist_key:
        print("Chave principal do artista não encontrada.")
        return None
        
    artist_data = data_root[artist_key]
    print(f"[EXTRAÇÃO DE ÁLBUNS] {artist_data.get('name')}\n")

    # Encontrar a Chave dos Grupos de Lançamentos
    releaseGroups_key = None
    for key in artist_data.keys():
        if key.startswith('releases2') and '"Main"' in key:
            releaseGroups_key = key
            break

    if not releaseGroups_key:
        print("Chave 'releases2(..., \"Main\")' não encontrada.")
        return None
        
    release_groups = artist_data[releaseGroups_key].get('releaseGroups', [])
    release_groups = release_groups[:10]
    
    info_album = []

    # Iterar sobre cada Grupo de Lançamento 
    for group in release_groups:
        if group.get('releaseType') != 'Albums':
            continue
        release_ref_key = group.get('displayRelease', {}).get('__ref')
        if not release_ref_key or release_ref_key not in data_root:
            print(f"Referência de release não encontrada: {release_ref_key}")
            continue
        release_object = data_root[release_ref_key]

        # Extrair Dados do Álbum 
        album_nome = release_object.get('title')
        release_date = release_object.get('released', 'Desconhecido')
        album_ano = release_date.split('-')[0] if release_date and '-' in release_date else release_date
        
        labels_list = release_object.get('labelsNew', [])
        album_gravadora = labels_list[0].get('displayName') if labels_list else "Não especificada"

        album_url = release_object.get('siteUrl', 'URL não disponível')
        id_album = album_url.split("/")[-1]
        album_url = f"{PREFIXO_URL}{album_url}"
        
        try:
            page.goto(album_url)
        except:
            page.goto(album_url, wait_until="domcontentloaded")

        json_completo = get_data_from_json(page)
        list_data_track = extract_track_info(json_completo)

        # Iterar sobre as Faixas do Álbum ---
        for faixa_info in list_data_track:
            
            info_album.append({
                "ID_Album": id_album,
                "Ano": album_ano,
                "Álbum": album_nome,
                "Gravadora": album_gravadora,
                "Nome da Faixa": faixa_info['faixa_titulo'],
                "Duração": faixa_info['faixa_duracao_segundos'],
                "Posição da faixa": faixa_info['faixa_posicao'],
                # "Gêneros": faixa_info['genero'],
                "Estilos": faixa_info['estilos']
            })

    if not info_album:
        print("Nenhuma faixa de álbum encontrada.")
        return

    df_albuns = pd.DataFrame(info_album)
    
    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_colwidth', None)
    pd.set_option('display.width', 1000)

    return df_albuns
    

def extrair_info_artista(json_completo):
    try:
        data_root = json_completo.get('data', {})
        if not data_root:
            print("Erro: Estrutura JSON principal 'data' não encontrada.")
            return None

        # Encontrar a chave do artista dinamicamente a partir do 'ROOT_QUERY'
        root_query = data_root.get("ROOT_QUERY", {})
        artist_key = None
        for key, value in root_query.items():
            # Procura por uma chave de referência que comece com 'Artist:'
            if isinstance(value, dict) and value.get('__ref', '').startswith('Artist:'):
                artist_key = value['__ref']
                break
        
        if not artist_key or artist_key not in data_root:
            print(f"Erro: Não foi possível encontrar a chave de referência do artista. Chave procurada: {artist_key}")
            return None

        # Acessar os dados do artista usando a chave encontrada
        artist_data = data_root[artist_key]

        # Começando as extrações das informações necessárias
        
        nome_artista = artist_data.get("name")
        sites_list = artist_data.get("urls", [])
        sites_str = ", ".join(sites_list) if sites_list else None
        membros_referencias = artist_data.get("members", [])
        nomes_membros = []
        
        # Itera sobre a lista de referências de membros
        for ref_dict in membros_referencias:
            ref_key = ref_dict.get('artist', {}).get('__ref')
            if ref_key and ref_key in data_root:
                membro_objeto = data_root[ref_key]
                nome_membro = membro_objeto.get("name")
                if nome_membro:
                    nomes_membros.append(nome_membro)
        
        membros_str = ", ".join(nomes_membros) if nomes_membros else None

        genero = "Rock" # Gênero escolhido

        df = pd.DataFrame([{
            "Gênero": genero,
            "Nome do artista": nome_artista,
            "Membros do artista": membros_str,
            "Sites do artista": sites_str
        }])
        
        return df

    except Exception as e:
        print(f"Ocorreu um erro inesperado ao processar o JSON: {e}")
        return None
    
def extract_track_info(json_completo):
    try:
        
        data = json_completo

        # Encontrar a chave do release principal dinamicamente
        root_query = data.get("data", {}).get("ROOT_QUERY", {})
        if not root_query:
             print("Erro: Estrutura JSON inesperada. 'data' ou 'ROOT_QUERY' não encontrado.")
             return []

        release_key = None
        for key, value in root_query.items():
            # Verificando se o valor é um dicionário, tem a chave '__ref' e se o valor dessa chave começa com 'Release:'
            if isinstance(value, dict) and '__ref' in value and value['__ref'].startswith('Release:'):
                release_key = value['__ref']
                break

        # Verificando se a chave do release foi encontrada e se ela existe no dicionário 'data'
        if not release_key or release_key not in data.get("data", {}):
            print(f"Erro: Não foi possível encontrar a chave do release principal. Chave procurada: {release_key}")
            return []

        release_data = data["data"][release_key]

        # Extraindo informações que serão uma só para todo o álbum
        genres = release_data.get("genres", [])
        styles = release_data.get("styles", [])
        # genres_str = ", ".join(genres)
        styles_str = ", ".join(styles)

        # Extraindo informações de cada faixa
        track_refs = release_data.get("tracks", [])
        if not track_refs:
            print("Nenhuma referência de faixa encontrada no JSON.")
            return []

        all_tracks_data = []

        # Itera sobre a lista de referências de faixas
        for track_ref_obj in track_refs:
            track_key = track_ref_obj.get("__ref")
            
            # Verifica se a chave de referência existe e se os dados da faixa correspondente estão presentes
            if not track_key or track_key not in data.get("data", {}):
                print(f"Aviso: Referência de faixa '{track_key}' não encontrada nos dados. Pulando.")
                continue  

            track_data = data["data"][track_key]
            track_info = {
                # "genero": genres_str,
                "estilos": styles_str,
                "faixa_titulo": track_data.get("title"),
                "faixa_posicao": track_data.get("position"),
                "faixa_duracao_segundos": track_data.get("durationInSeconds"),
            }
            all_tracks_data.append(track_info)

        if not all_tracks_data:
            print("Nenhuma faixa foi processada com sucesso.")
            return []

        return all_tracks_data
    except Exception as e:
        print(f"Ocorreu um erro inesperado durante o processamento: {e}")
        return []