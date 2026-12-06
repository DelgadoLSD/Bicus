"""Mantém uma issue aberta no GitHub para cada God Class do código (pipeline da F5).

A cada push na main:
1. as issues citadas no push com "Closes #N" (ou Fixes, Resolves) são fechadas e recebem um
   comentário, mesmo que o GitHub já as tenha fechado;
2. cada God Class sem issue aberta ganha uma issue nova. Por isso, se um commit diz
   "Closes #N" mas a classe continua grande demais, a #N fecha e uma nova issue abre em seguida;
3. as issues de classes que deixaram de ser God Class são fechadas.

A ligação entre a classe e a issue é uma marca escondida no corpo da issue (comentário HTML) com
o arquivo e o nome da classe.

Uso, dentro de codigo/, no GitHub Actions:  python -m qualidade.issues_github bicus
Variáveis de ambiente: GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_SHA e GITHUB_EVENT_PATH.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from qualidade.god_class import (
    LIMITE_ATRIBUTOS,
    LIMITE_LINHAS,
    LIMITE_METODOS,
    MedidasClasse,
    detectar,
)

ROTULO = "god-class"
COR_ROTULO = "d93f0b"
MARCA = re.compile(r"<!-- smell:god-class:(?P<id>\S+) -->")
FECHAMENTO = re.compile(
    r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b:?\s+#(?P<numero>\d+)", re.IGNORECASE
)
HTTP_JA_EXISTE = 422
HTTP_NAO_ENCONTRADO = 404


@dataclass(frozen=True)
class IssueAberta:
    numero: int
    identificador: str | None


@dataclass
class Plano:
    """O que fazer no GitHub: issues a criar e issues a fechar, com o motivo."""

    criar: list[MedidasClasse] = field(default_factory=list)
    fechar_pelo_commit: list[IssueAberta] = field(default_factory=list)
    fechar_resolvidas: list[IssueAberta] = field(default_factory=list)


def issues_fechadas_na_mensagem(mensagem: str) -> set[int]:
    """Números citados com as palavras de fechamento do GitHub: "Closes #3", "fixes #4"..."""
    return {int(achado["numero"]) for achado in FECHAMENTO.finditer(mensagem)}


def identificador_da_issue(corpo: str | None) -> str | None:
    achado = MARCA.search(corpo or "")
    return achado["id"] if achado else None


def planejar(
    ocorrencias: list[MedidasClasse],
    abertas: list[IssueAberta],
    fechadas_no_push: set[int],
) -> Plano:
    """Decide o que fazer, sem tocar no GitHub (é a parte testada)."""
    plano = Plano()
    continuam_abertas = []
    for issue in abertas:
        if issue.numero in fechadas_no_push:
            plano.fechar_pelo_commit.append(issue)
        else:
            continuam_abertas.append(issue)

    com_issue = {issue.identificador for issue in continuam_abertas}
    presentes = {ocorrencia.identificador for ocorrencia in ocorrencias}
    plano.criar = [o for o in ocorrencias if o.identificador not in com_issue]
    plano.fechar_resolvidas = [i for i in continuam_abertas if i.identificador not in presentes]
    return plano


def titulo_da_issue(ocorrencia: MedidasClasse) -> str:
    return f"God Class: {ocorrencia.classe} ({ocorrencia.arquivo})"


def corpo_da_issue(ocorrencia: MedidasClasse, link_commit: str) -> str:
    """Texto da issue. A última linha é um comentário HTML, que não aparece na tela: é a marca que
    liga a issue à classe."""
    medidas = (
        f"{_quantos(ocorrencia.metodos, 'método', 'métodos')}, "
        f"{_quantos(ocorrencia.atributos, 'atributo', 'atributos')} e "
        f"{_quantos(ocorrencia.linhas, 'linha', 'linhas')}"
    )
    return (
        "O detector de code smells do pipeline encontrou uma God Class (Classe Grande) no commit "
        f"{link_commit}: a classe `{ocorrencia.classe}`, em `{ocorrencia.arquivo}`, tem {medidas}. "
        f"Ela passou do limite de {_lista(ocorrencia.limites_excedidos())}; os limites são "
        f"{LIMITE_METODOS} métodos, {LIMITE_ATRIBUTOS} atributos e {LIMITE_LINHAS} linhas.\n\n"
        f"<!-- smell:god-class:{ocorrencia.identificador} -->\n"
    )


def _quantos(numero: int, singular: str, plural: str) -> str:
    return f"{numero} {singular if numero == 1 else plural}"


def _lista(itens: list[str]) -> str:
    """["métodos", "linhas"] -> "métodos e linhas"."""
    return " e ".join([", ".join(itens[:-1]), itens[-1]]) if len(itens) > 1 else itens[0]


class GitHub:
    """O mínimo da API REST do GitHub usado pelo pipeline."""

    def __init__(self, repositorio: str, token: str, api: str = "https://api.github.com"):
        self.base = f"{api}/repos/{repositorio}"
        self.token = token

    def _requisitar(self, metodo: str, caminho: str, dados: dict | None = None):
        requisicao = urllib.request.Request(
            self.base + caminho,
            method=metodo,
            data=json.dumps(dados).encode() if dados is not None else None,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(requisicao) as resposta:
            return json.load(resposta)

    def issues_abertas(self, rotulo: str) -> list[dict]:
        issues, pagina = [], 1
        while True:
            lote = self._requisitar(
                "GET", f"/issues?state=open&labels={rotulo}&per_page=100&page={pagina}"
            )
            issues += [issue for issue in lote if "pull_request" not in issue]
            if len(lote) < 100:  # noqa: PLR2004  (tamanho máximo da página da API)
                return issues
            pagina += 1

    def issue(self, numero: int) -> dict | None:
        """A issue #numero, aberta ou fechada; None se não existir."""
        try:
            return self._requisitar("GET", f"/issues/{numero}")
        except urllib.error.HTTPError as erro:
            if erro.code == HTTP_NAO_ENCONTRADO:
                return None
            raise

    def garantir_rotulo(self, nome: str, cor: str, descricao: str) -> None:
        try:
            self._requisitar(
                "POST", "/labels", {"name": nome, "color": cor, "description": descricao}
            )
        except urllib.error.HTTPError as erro:
            if erro.code != HTTP_JA_EXISTE:
                raise

    def criar_issue(self, titulo: str, corpo: str, rotulos: list[str]) -> int:
        issue = self._requisitar(
            "POST", "/issues", {"title": titulo, "body": corpo, "labels": rotulos}
        )
        return issue["number"]

    def comentar(self, numero: int, texto: str) -> None:
        self._requisitar("POST", f"/issues/{numero}/comments", {"body": texto})

    def fechar(self, numero: int) -> None:
        self._requisitar(
            "PATCH", f"/issues/{numero}", {"state": "closed", "state_reason": "completed"}
        )


def citadas_ja_fechadas(
    github: GitHub, abertas: list[IssueAberta], citadas: set[int]
) -> list[IssueAberta]:
    """Issues de God Class citadas com "Closes #N" que o GitHub fechou antes de o pipeline
    consultar. Entram no plano junto com as abertas para receberem o mesmo comentário de
    fechamento (que cita a issue nova, se a classe continuar grande), não importa quem fechou
    primeiro."""
    ja_vistas = {issue.numero for issue in abertas}
    encontradas = []
    for numero in sorted(citadas - ja_vistas):
        issue = github.issue(numero)
        rotulos = {rotulo["name"] for rotulo in (issue or {}).get("labels", [])}
        if ROTULO in rotulos and "pull_request" not in issue:
            encontradas.append(IssueAberta(numero, identificador_da_issue(issue.get("body"))))
    return encontradas


def mensagens_do_push(caminho_evento: str | None) -> str:
    """Mensagens de todos os commits do push, lidas do evento do GitHub Actions."""
    if not caminho_evento:
        return ""
    evento = json.loads(Path(caminho_evento).read_text(encoding="utf-8"))
    return "\n".join(commit["message"] for commit in evento.get("commits", []))


def executar(github: GitHub, plano: Plano, sha: str, link_commit: str) -> list[str]:
    """Aplica o plano no GitHub e devolve um registro do que foi feito."""
    registro = []
    novas = {}
    for ocorrencia in plano.criar:
        numero = github.criar_issue(
            titulo_da_issue(ocorrencia), corpo_da_issue(ocorrencia, link_commit), [ROTULO]
        )
        novas[ocorrencia.identificador] = numero
        registro.append(f"Aberta a issue #{numero}: {titulo_da_issue(ocorrencia)}")

    for issue in plano.fechar_pelo_commit:
        texto = f"Fechada pelo commit {link_commit}, que cita esta issue."
        if issue.identificador in novas:
            texto += (
                " Mas a classe continua acima dos limites de God Class, então o pipeline abriu "
                f"a issue #{novas[issue.identificador]}."
            )
        github.comentar(issue.numero, texto)
        github.fechar(issue.numero)
        registro.append(f"Fechada a issue #{issue.numero} (citada no commit {sha[:7]})")

    for issue in plano.fechar_resolvidas:
        github.comentar(
            issue.numero,
            f"No commit {link_commit} a classe não é mais God Class. Fechada pelo pipeline.",
        )
        github.fechar(issue.numero)
        registro.append(f"Fechada a issue #{issue.numero} (smell resolvido)")
    return registro


def main(argumentos: list[str]) -> None:
    pasta = Path(argumentos[0] if argumentos else "bicus")
    repositorio = os.environ["GITHUB_REPOSITORY"]
    sha = os.environ["GITHUB_SHA"]
    servidor = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    link_commit = f"[{sha[:7]}]({servidor}/{repositorio}/commit/{sha})"
    github = GitHub(
        repositorio,
        os.environ["GITHUB_TOKEN"],
        os.environ.get("GITHUB_API_URL", "https://api.github.com"),
    )

    github.garantir_rotulo(ROTULO, COR_ROTULO, "Code smell God Class, aberto pelo pipeline")
    abertas = [
        IssueAberta(issue["number"], identificador_da_issue(issue.get("body")))
        for issue in github.issues_abertas(ROTULO)
    ]
    fechadas = issues_fechadas_na_mensagem(mensagens_do_push(os.environ.get("GITHUB_EVENT_PATH")))
    abertas += citadas_ja_fechadas(github, abertas, fechadas)
    plano = planejar(detectar(pasta), abertas, fechadas)

    registro = executar(github, plano, sha, link_commit) or ["Nenhuma issue aberta ou fechada."]
    texto = "## Issues de God Class\n\n" + "\n".join(f"- {linha}" for linha in registro) + "\n"
    print(texto)
    resumo = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumo:
        with open(resumo, "a", encoding="utf-8") as saida:
            saida.write(texto)


if __name__ == "__main__":
    main(sys.argv[1:])
