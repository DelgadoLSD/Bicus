"""F5: decisão de abrir e fechar issues de God Class (os cenários da demonstração do pipeline)."""

import json

from qualidade.god_class import MedidasClasse
from qualidade.issues_github import (
    IssueAberta,
    Plano,
    citadas_ja_fechadas,
    corpo_da_issue,
    executar,
    identificador_da_issue,
    issues_fechadas_na_mensagem,
    mensagens_do_push,
    planejar,
)

GRANDE = MedidasClasse("bicus/services/central.py", "Central", 10, 20, 5, 150)
OUTRA = MedidasClasse("bicus/models/outra.py", "Outra", 1, 3, 30, 80)


def issue_de(ocorrencia: MedidasClasse, numero: int) -> IssueAberta:
    return IssueAberta(numero, ocorrencia.identificador)


def test_sem_smell_e_sem_issue_nada_acontece():
    assert planejar([], [], set()) == Plano()


def test_smell_novo_abre_issue():
    plano = planejar([GRANDE], [], set())
    assert plano.criar == [GRANDE]
    assert plano.fechar_resolvidas == []


def test_smell_que_ja_tem_issue_aberta_nao_abre_outra():
    plano = planejar([GRANDE], [issue_de(GRANDE, 7)], set())
    assert plano == Plano()


def test_refatoracao_com_closes_fecha_a_issue_e_nao_abre_outra():
    plano = planejar([], [issue_de(GRANDE, 7)], {7})
    assert plano.fechar_pelo_commit == [issue_de(GRANDE, 7)]
    assert plano.criar == []


def test_refatoracao_sem_sucesso_fecha_a_issue_e_abre_outra():
    plano = planejar([GRANDE], [issue_de(GRANDE, 7)], {7})
    assert plano.fechar_pelo_commit == [issue_de(GRANDE, 7)]
    assert plano.criar == [GRANDE]


def test_smell_que_sumiu_sem_closes_tem_a_issue_fechada():
    plano = planejar([], [issue_de(GRANDE, 7)], set())
    assert plano.fechar_resolvidas == [issue_de(GRANDE, 7)]


def test_cada_classe_tem_a_sua_issue():
    plano = planejar([GRANDE, OUTRA], [issue_de(GRANDE, 7)], set())
    assert plano.criar == [OUTRA]


def test_closes_de_issue_que_nao_e_de_smell_e_ignorado():
    plano = planejar([GRANDE], [issue_de(GRANDE, 7)], {99})
    assert plano == Plano()


def test_palavras_de_fechamento_do_github():
    mensagem = "Refatora Central\n\nCloses #3, fixes #4 e Resolves: #5. Ver #6."
    assert issues_fechadas_na_mensagem(mensagem) == {3, 4, 5}


def test_marca_no_corpo_liga_a_issue_a_classe():
    corpo = corpo_da_issue(GRANDE, "abc1234")
    assert identificador_da_issue(corpo) == GRANDE.identificador
    assert identificador_da_issue("issue escrita à mão") is None
    assert identificador_da_issue(None) is None


def test_corpo_da_issue_e_um_paragrafo_com_as_medidas_e_o_limite_excedido():
    corpo = corpo_da_issue(GRANDE, "abc1234")
    texto = corpo.split("<!--")[0]  # o que aparece na tela

    assert texto == (
        "O detector de code smells do pipeline encontrou uma God Class (Classe Grande) no commit "
        "abc1234: a classe `Central`, em `bicus/services/central.py`, tem 20 métodos, "
        "5 atributos e 150 linhas. Ela passou do limite de métodos; os limites são 15 métodos, "
        "15 atributos e 200 linhas.\n\n"
    )


def test_corpo_da_issue_junta_os_limites_excedidos_e_usa_o_singular():
    enorme = MedidasClasse("bicus/x.py", "Enorme", 1, 30, 1, 400)

    corpo = corpo_da_issue(enorme, "abc1234")

    assert "tem 30 métodos, 1 atributo e 400 linhas" in corpo
    assert "passou do limite de métodos e linhas;" in corpo


def test_mensagens_do_push_vem_de_todos_os_commits(tmp_path):
    evento = tmp_path / "evento.json"
    evento.write_text(
        json.dumps({"commits": [{"message": "primeiro"}, {"message": "Closes #2"}]}),
        encoding="utf-8",
    )
    assert mensagens_do_push(str(evento)) == "primeiro\nCloses #2"
    assert mensagens_do_push(None) == ""


class GitHubFalso:
    """Registra as chamadas em vez de falar com o GitHub."""

    def __init__(self):
        self.chamadas = []
        self.proximo_numero = 8

    def criar_issue(self, titulo, corpo, rotulos):
        self.chamadas.append(("criar", titulo))
        self.proximo_numero += 1
        return self.proximo_numero

    def comentar(self, numero, texto):
        self.chamadas.append(("comentar", numero, texto))

    def fechar(self, numero):
        self.chamadas.append(("fechar", numero))


def test_executar_abre_a_nova_antes_de_fechar_e_cita_a_nova_no_comentario():
    github = GitHubFalso()
    plano = Plano(criar=[GRANDE], fechar_pelo_commit=[issue_de(GRANDE, 7)])

    registro = executar(github, plano, "abc1234def", "abc1234")

    assert github.chamadas[0] == ("criar", "God Class: Central (bicus/services/central.py)")
    _, numero, comentario = github.chamadas[1]
    assert numero == 7
    assert "abriu a issue #9" in comentario
    assert github.chamadas[2] == ("fechar", 7)
    assert registro == [
        "Aberta a issue #9: God Class: Central (bicus/services/central.py)",
        "Fechada a issue #7 (citada no commit abc1234)",
    ]


def test_executar_fecha_a_issue_do_smell_resolvido():
    github = GitHubFalso()

    executar(github, Plano(fechar_resolvidas=[issue_de(GRANDE, 7)]), "abc1234def", "abc1234")

    assert [chamada[0] for chamada in github.chamadas] == ["comentar", "fechar"]


class GitHubComIssues:
    """Responde à consulta de uma issue pelo número, como a API do GitHub."""

    def __init__(self, issues: dict[int, dict]):
        self.issues = issues
        self.consultadas = []

    def issue(self, numero):
        self.consultadas.append(numero)
        return self.issues.get(numero)


def issue_da_api(ocorrencia: MedidasClasse | None, rotulo: str = "god-class") -> dict:
    corpo = corpo_da_issue(ocorrencia, "abc1234") if ocorrencia else "escrita à mão"
    return {"state": "closed", "labels": [{"name": rotulo}], "body": corpo}


def test_issue_citada_que_o_github_ja_fechou_entra_no_plano():
    github = GitHubComIssues({7: issue_da_api(GRANDE)})

    citadas = citadas_ja_fechadas(github, [], {7})

    assert citadas == [issue_de(GRANDE, 7)]
    plano = planejar([GRANDE], citadas, {7})
    assert plano.fechar_pelo_commit == [issue_de(GRANDE, 7)]
    assert plano.criar == [GRANDE]


def test_issue_citada_ainda_aberta_nao_e_consultada_de_novo():
    github = GitHubComIssues({})

    assert citadas_ja_fechadas(github, [issue_de(GRANDE, 7)], {7}) == []
    assert github.consultadas == []


def test_issue_citada_sem_o_rotulo_ou_inexistente_e_ignorada():
    github = GitHubComIssues({3: issue_da_api(None, rotulo="bug")})

    assert citadas_ja_fechadas(github, [], {3, 99}) == []
