"""Testes automatizados da aplicação EcoFrankfurt."""

from __future__ import annotations

from pathlib import Path
import sys

import pytest

# Garante import dos módulos do projeto a partir da raiz.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app as flask_app
import database


@pytest.fixture()
def client(tmp_path: Path):
    """Cria cliente de teste Flask com banco temporário isolado."""
    db_path = tmp_path / "test_ecofrankfurt.db"
    flask_app.config.update(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_path),
            "WTF_CSRF_ENABLED": False,
        }
    )
    database.init_db(str(db_path))

    with flask_app.test_client() as test_client:
        yield test_client


def login(client):
    """Realiza login com credenciais válidas para facilitar cenários."""
    return client.post(
        "/",
        data={"usuario": "admin", "senha": "frankfurt2026"},
        follow_redirects=True,
    )


def test_login_com_sucesso(client):
    response = login(client)
    assert response.status_code == 200
    assert b"Login realizado com sucesso" in response.data
    assert b"Dashboard" in response.data


def test_login_invalido(client):
    response = client.post(
        "/",
        data={"usuario": "admin", "senha": "senha_errada"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Usu\xc3\xa1rio ou senha inv\xc3\xa1lidos" in response.data


def test_cadastro_e_listagem_de_coleta(client):
    login(client)

    response = client.post(
        "/registro",
        data={
            "data": "2026-04-10",
            "tipo_material": "papel",
            "peso_kg": "12.5",
            "observacao": "Coleta do bloco A",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Coleta registrada com sucesso" in response.data
    assert b"Coleta do bloco A" in response.data
    assert b"12.50" in response.data


def test_validacao_dados_peso_invalido(client):
    login(client)

    response = client.post(
        "/registro",
        data={
            "data": "2026-04-10",
            "tipo_material": "vidro",
            "peso_kg": "0",
            "observacao": "Entrada inv\xc3\xa1lida",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"O peso deve ser maior que zero" in response.data

    listagem = client.get("/listagem")
    assert b"Entrada inv\xc3\xa1lida" not in listagem.data


def test_rota_listagem_exige_login(client):
    response = client.get("/listagem", follow_redirects=True)
    assert response.status_code == 200
    assert b"Fa\xc3\xa7a login para visualizar as coletas" in response.data
