import pytest

@pytest.fixture
def base_url():
    return "http://localhost"

@pytest.fixture
def usuario_valido():
    return {
        "nombre_usuario": "carlos_encargado1",
        "contraseña": "123456"
    }

@pytest.fixture
def libro_ejemplo():
    return {
        "id_libro": 1,
        "ano_publicacion": 2024
    }
