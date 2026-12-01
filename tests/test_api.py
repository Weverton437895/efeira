"""Testes das rotas HTTP (Flask test client, sem subir servidor)."""


def test_health(client):
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.get_json() == {"status": "ok"}


def test_pagina_inicial(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "é Feira!".encode() in resposta.data


def test_arquivos_estaticos(client):
    assert client.get("/css/style.css").status_code == 200
    assert client.get("/js/app.js").status_code == 200
    assert client.get("/questionarios.html").status_code == 200


def test_dados_js_gerado_do_json(client):
    resposta = client.get("/js/dados.js")
    assert resposta.status_code == 200
    assert resposta.mimetype == "application/javascript"
    texto = resposta.get_data(as_text=True)
    for nome in ("DIAS", "CATEGORIAS", "BARRACAS", "FEIRAS"):
        assert f"const {nome} = " in texto


def test_api_dias(client):
    dias = client.get("/api/dias").get_json()
    assert len(dias) == 7
    assert dias[1] == {"id": "seg", "nome": "Segunda", "curto": "Seg", "qtd": 0}


def test_api_feiras_todas(client, dados):
    assert len(client.get("/api/feiras").get_json()) == len(dados["FEIRAS"])


def test_api_feiras_por_dia(client):
    feiras = client.get("/api/feiras?dia=sab").get_json()
    assert {f["bairro"] for f in feiras} == {"Canto do Forte", "Solemar"}


def test_api_feiras_dia_invalido(client):
    resposta = client.get("/api/feiras?dia=feriado")
    assert resposta.status_code == 400
    assert "Dia inválido" in resposta.get_json()["erro"]


def test_api_feira(client):
    assert client.get("/api/feiras/f3").get_json()["bairro"] == "Guilhermina"


def test_api_feira_inexistente(client):
    resposta = client.get("/api/feiras/f99")
    assert resposta.status_code == 404
    assert resposta.get_json() == {"erro": "Feira não encontrada"}


def test_api_barracas_com_busca(client):
    barracas = client.get("/api/feiras/f1/barracas?busca=maca").get_json()
    assert [b["id"] for b in barracas if b["destaque"]] == ["b2"]


def test_api_barracas_com_categoria(client):
    barracas = client.get("/api/feiras/f8/barracas?categoria=peixes").get_json()
    assert [b["id"] for b in barracas if b["destaque"]] == ["b3"]


def test_api_barracas_feira_inexistente(client):
    assert client.get("/api/feiras/f99/barracas").status_code == 404


def test_api_barraca(client):
    barraca = client.get("/api/barracas/b4").get_json()
    assert barraca["nome"] == "Pastel do Japa"
    assert all(barraca["pagamentos"].values())


def test_api_barraca_inexistente(client):
    assert client.get("/api/barracas/zzz").status_code == 404
