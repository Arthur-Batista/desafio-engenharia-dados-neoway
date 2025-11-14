# transformer.py
import pandas as pd
import json
import numpy as np
from typing import Dict, Any, Optional

def transform_to_artist_dict(df_artista: pd.DataFrame, 
                               df_album: pd.DataFrame, 
                               id_artista: str) -> Optional[Dict[str, Any]]:
    """
    Nessa função é processado os dataframes (tenho mais familiaridade com DFs)
    Processa os DataFrames de UM artista e seus álbuns,
    e RETORNA um único dicionário Python pronto para ser salvo.
    """
    try:
        # Tratando os dados do artista
        artist_row = df_artista.iloc[0]
        membros_str = artist_row.get('Membros do artista') or ''
        sites_str = artist_row.get('Sites do artista') or ''

        membros_lista = [m.strip() for m in membros_str.split(',') if m.strip()]
        sites_lista = [s.strip() for s in sites_str.split(',') if s.strip()]

        artista_obj = {
            "artist_id": id_artista,
            "genero": artist_row.get('Gênero'),
            "nome_artista": artist_row.get('Nome do artista'),
            "membros": membros_lista,
            "sites": sites_lista,
            "albuns": []
        }
        
        # Se não houver álbuns ja encerra o processo
        if df_album is None or df_album.empty:
            return artista_obj

        # Tratando os dados do album
        
        df_dez_album_nomes = df_album["Álbum"].drop_duplicates().head(10)
        df_album_final = df_album[df_album["Álbum"].isin(df_dez_album_nomes)]
        df_album_final = df_album_final.dropna(subset=['Nome da Faixa'])
        df_album_final = df_album_final.copy() 
        df_album_final['Ano'] = pd.to_numeric(df_album_final['Ano'], errors='coerce').fillna(0).astype('Int64').astype(str).replace('<NA>', None)
        df_album_final['Duração'] = pd.to_numeric(df_album_final['Duração'], errors='coerce').fillna(pd.NA)

        df_album_final = df_album_final.rename(columns={
            'ID_Album': 'id_album',
            'Álbum': 'nome_album',
            'Ano': 'ano_lancamento',
            'Gravadora': 'gravadora',
            'Posição da faixa': 'posicao_faixa',
            'Nome da Faixa': 'nome_faixa',
            'Estilos': 'estilos',
            'Duração': 'duracao'
        })

        cols_grupo_album = ['id_album', 'nome_album', 'ano_lancamento', 'gravadora', 'estilos']
        
        for (id_album, nome_album, ano, gravadora, estilos), df_faixas in df_album_final.groupby(cols_grupo_album):
            
            faixas_list = []
            for _, row in df_faixas.sort_values(by='posicao_faixa').iterrows():
                faixas_list.append({
                    "posicao_faixa": str(row['posicao_faixa']), # Garante que é string
                    "nome_faixa": row['nome_faixa'],
                    "duracao": row['duracao'] if pd.notna(row['duracao']) else None
                })

            album_obj = {
                "id_album": id_album,
                "nome_album": nome_album,
                "ano_lancamento": ano,
                "gravadora": gravadora,
                "estilos": estilos,
                "faixas": faixas_list
            }
            
            artista_obj['albuns'].append(album_obj)
        
        return artista_obj

    except Exception as e:
        print(f"   ERRO FATAL no transform_to_artist_dict para {id_artista}: {e}")
        return None