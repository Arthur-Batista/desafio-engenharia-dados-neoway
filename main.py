# main.py
from playwright.sync_api import sync_playwright
import scraper 
import utils 
import json 
import time
from scraper import extrair_info_artista
from scraper import extrair_dados_albuns
import pandas as pd
# IMPORTAÇÃO MUDOU DE NOME E ARQUIVO
from transformer import transform_to_artist_dict 

def main():
    start_time = time.time()
    
    arquivo_jsonl = 'artistas.jsonl'
    
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True) 

        page = browser.new_page(
            viewport={'width': 1920, 'height': 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
        )
        
        dados_finais_coletados = []

        try:
            
            print("[ACESSANDO] https://www.discogs.com/pt_BR")
            page.goto("https://www.discogs.com/pt_BR", wait_until="load")
            
            explore_button = page.get_by_role("button", name="Explore Discography")
            explore_button.click(timeout=10000, force=True) 
            page.get_by_role("menuitem", name="Most Collected").click(timeout=5000)

            # print("Navegação inicial concluída.")

            artist_urls = scraper.get_artist_urls(
                page=page,
                limit=10 
            )
            
            # --- Começando o ETL ---
            i = 0
            for url in artist_urls:
                i += 1
                try:
                    # Navegando na página artista
                    print(f"\n[PROCESSANDO ARTISTA {i}/{len(artist_urls)}] {url}")
                    page.goto(url, wait_until="domcontentloaded")
                    
                    # 2. Pega o JSON (Extração)
                    json_completo = scraper.get_data_from_json(page)
                    
                    df_artista_individual = extrair_info_artista(json_completo)
                    df_album_individual = extrair_dados_albuns(json_completo, page)

                    # Transformando DFs (tenho mais familiaridade com DFs) em dict final 
                    id_artista = url.split("/")[-1]
                    artista_objeto = transform_to_artist_dict(
                        df_artista_individual, 
                        df_album_individual, 
                        id_artista
                    )
                    
                    if artista_objeto:
                        dados_finais_coletados.append(artista_objeto)
                        print(f"   [FINALIZADO] {artista_objeto['nome_artista']}")
                    else:
                        print(f"   FALHA NA TRANSFORMAÇÃO: {url}")

                except Exception as e_artist:
                    print(f"   ERRO FATAL ao processar artista {url}: {e_artist}")

            if dados_finais_coletados:
                utils.save_to_jsonl(dados_finais_coletados, arquivo_jsonl)
            else:
                print("\n--- FALHA --- Nenhum dado foi coletado para salvar.")

        except Exception as e:
            print(f"\nERRO FATAL NO MAIN: {e}")
        
        finally:
            browser.close()
            end_time = time.time()
            print(f"[CONCLUÍDO] Tempo total: {end_time - start_time:.2f} segundos.")

if __name__ == "__main__":
    main()