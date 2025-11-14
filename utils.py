# utils.py
import json
from typing import List, Dict, Any

def is_valid_artist_url(url: str) -> bool:
    """Verifica se uma URL de artista é válida (ex: não é 'Various')."""
    if not url:
        return False
    return "various" not in url.lower()

def save_to_jsonl(data_list: List[Dict[str, Any]], filename: str):

    try:
        print(f"\nSalvando {len(data_list)} artistas em {filename}...")
        with open(filename, 'w', encoding='utf-8') as f:
            for item in data_list:
                # Converte o dicionário em uma string JSON
                json_string = json.dumps(item, ensure_ascii=False)
                # Escreve a string JSON seguida por uma nova linha
                f.write(json_string + '\n')
        print("[ARQUIVO SALVO COM SUCESSO]: artistas.jsonl")
    except IOError as e:
        print(f"Erro ao salvar arquivo JSONL: {e}")
    except Exception as e:
        print(f"Um erro inesperado ocorreu ao salvar o JSONL: {e}")