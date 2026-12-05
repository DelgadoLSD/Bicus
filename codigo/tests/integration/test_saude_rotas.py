"""F5: health check usado pelo Render e pelo job de deploy do pipeline."""


def test_saude_responde_sem_login_e_informa_a_versao(client, app):
    app.config["VERSAO"] = "abc1234"

    resposta = client.get("/saude")

    assert resposta.status_code == 200
    assert resposta.get_json() == {"status": "ok", "versao": "abc1234"}
