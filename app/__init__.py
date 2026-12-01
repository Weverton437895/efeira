"""Servidor web do é Feira! (Flask).

- Serve o front-end (HTML/CSS/JS) que já existia.
- Gera o js/dados.js a partir de data/dados.json (fonte única dos dados).
- Expõe uma API JSON usada nos testes e disponível para o app.
"""

import json

from flask import Flask, Response, abort, jsonify, request

from . import dominio


def create_app(dados=None):
    app = Flask(__name__, static_folder="static", static_url_path="")
    app.config["DADOS"] = dados if dados is not None else dominio.carregar_dados()
    app.json.ensure_ascii = False

    def dados_atuais():
        return app.config["DADOS"]

    @app.get("/")
    def inicio():
        return app.send_static_file("index.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/js/dados.js")
    def dados_js():
        d = dados_atuais()
        linhas = [
            f"const {nome} = {json.dumps(d[nome], ensure_ascii=False)};"
            for nome in ("DIAS", "CATEGORIAS", "BARRACAS", "FEIRAS")
        ]
        return Response("\n".join(linhas) + "\n", mimetype="application/javascript")

    @app.get("/api/dias")
    def api_dias():
        return jsonify(dominio.dias_com_quantidade(dados_atuais()))

    @app.get("/api/feiras")
    def api_feiras():
        d = dados_atuais()
        dia = request.args.get("dia")
        if dia is None:
            return jsonify(d["FEIRAS"])
        if not dominio.dia_existe(d, dia):
            abort(400, description=f"Dia inválido: {dia}")
        return jsonify(dominio.feiras_do_dia(d, dia))

    @app.get("/api/feiras/<feira_id>")
    def api_feira(feira_id):
        feira = dominio.buscar_feira(dados_atuais(), feira_id)
        if feira is None:
            abort(404, description="Feira não encontrada")
        return jsonify(feira)

    @app.get("/api/feiras/<feira_id>/barracas")
    def api_barracas(feira_id):
        d = dados_atuais()
        feira = dominio.buscar_feira(d, feira_id)
        if feira is None:
            abort(404, description="Feira não encontrada")
        busca = request.args.get("busca", "").strip()
        categoria = request.args.get("categoria", "todas")
        return jsonify(dominio.barracas_da_feira(d, feira, busca, categoria))

    @app.get("/api/barracas/<barraca_id>")
    def api_barraca(barraca_id):
        detalhe = dominio.detalhe_barraca(dados_atuais(), barraca_id)
        if detalhe is None:
            abort(404, description="Barraca não encontrada")
        return jsonify(detalhe)

    @app.errorhandler(400)
    @app.errorhandler(404)
    def erro(e):
        return jsonify(erro=e.description), e.code

    return app
