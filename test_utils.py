from utils import is_valid_artist_url

def test_filtro_various_artists():
    
    assert is_valid_artist_url("/artist/123-Pink-Floyd") == True
    assert is_valid_artist_url("/artist/456-Various-Artists") == False
    assert is_valid_artist_url("/artist/789-various") == False

def test_filtro_url_vazia_ou_nula():
    assert is_valid_artist_url("") == False
    assert is_valid_artist_url(None) == False