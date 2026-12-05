"""Detector de God Class (Classe Grande), o code smell escolhido para o pipeline da F5.

Uma God Class concentra responsabilidades demais: muitos métodos, muitos atributos, muitas
linhas. O detector lê o código-fonte com o módulo ast (sem executá-lo), mede cada classe e marca
como God Class a que passar de pelo menos um dos limites abaixo.

Uso, dentro de codigo/:  python -m qualidade.god_class bicus
"""

import argparse
import ast
import os
import sys
from dataclasses import dataclass
from pathlib import Path

LIMITE_METODOS = 15
LIMITE_ATRIBUTOS = 15
LIMITE_LINHAS = 200


@dataclass(frozen=True)
class MedidasClasse:
    """Tamanho de uma classe do código, com o arquivo relativo à pasta analisada."""

    arquivo: str
    classe: str
    linha: int
    metodos: int
    atributos: int
    linhas: int

    @property
    def identificador(self) -> str:
        """Chave da ocorrência, usada para ligar a classe à sua issue no GitHub."""
        return f"{self.arquivo}::{self.classe}"

    def limites_excedidos(self) -> list[str]:
        medidas = [
            ("métodos", self.metodos, LIMITE_METODOS),
            ("atributos", self.atributos, LIMITE_ATRIBUTOS),
            ("linhas", self.linhas, LIMITE_LINHAS),
        ]
        return [nome for nome, valor, limite in medidas if valor > limite]

    @property
    def god_class(self) -> bool:
        return bool(self.limites_excedidos())


def medir_codigo(codigo: str, arquivo: str) -> list[MedidasClasse]:
    """Mede todas as classes de um código-fonte, inclusive as aninhadas."""
    arvore = ast.parse(codigo, filename=arquivo)
    return [
        MedidasClasse(
            arquivo=arquivo,
            classe=no.name,
            linha=no.lineno,
            metodos=len(_metodos(no)),
            atributos=len(_atributos(no)),
            linhas=no.end_lineno - no.lineno + 1,
        )
        for no in ast.walk(arvore)
        if isinstance(no, ast.ClassDef)
    ]


def medir_pasta(pasta: Path) -> list[MedidasClasse]:
    """Mede as classes de todos os .py da pasta; o arquivo sai relativo à pasta de cima."""
    medidas = []
    for caminho in sorted(pasta.rglob("*.py")):
        relativo = caminho.relative_to(pasta.parent).as_posix()
        medidas.extend(medir_codigo(caminho.read_text(encoding="utf-8"), relativo))
    return medidas


def detectar(pasta: Path) -> list[MedidasClasse]:
    """As God Classes da pasta."""
    return [medidas for medidas in medir_pasta(pasta) if medidas.god_class]


def _metodos(classe: ast.ClassDef) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    """Funções definidas direto no corpo da classe (inclui propriedades e métodos especiais)."""
    return [no for no in classe.body if isinstance(no, ast.FunctionDef | ast.AsyncFunctionDef)]


def _atributos(classe: ast.ClassDef) -> set[str]:
    """Atributos da classe (declarados no corpo) e das instâncias (self.x = ... nos métodos).
    Nomes especiais, como __tablename__, não contam."""
    nomes = _atributos_da_classe(classe) | _atributos_de_instancia(classe)
    return {nome for nome in nomes if not (nome.startswith("__") and nome.endswith("__"))}


def _atributos_da_classe(classe: ast.ClassDef) -> set[str]:
    alvos = []
    for no in classe.body:
        if isinstance(no, ast.AnnAssign):
            alvos.append(no.target)
        elif isinstance(no, ast.Assign):
            alvos.extend(no.targets)
    return {alvo.id for alvo in alvos if isinstance(alvo, ast.Name)}


def _atributos_de_instancia(classe: ast.ClassDef) -> set[str]:
    return {
        no.attr
        for metodo in _metodos(classe)
        for no in ast.walk(metodo)
        if isinstance(no, ast.Attribute)
        and isinstance(no.ctx, ast.Store)
        and isinstance(no.value, ast.Name)
        and no.value.id == "self"
    }


def relatorio(medidas: list[MedidasClasse]) -> str:
    """Tabela em Markdown com todas as classes, as God Classes primeiro."""
    linhas = [
        f"Limites: mais de {LIMITE_METODOS} métodos, mais de {LIMITE_ATRIBUTOS} atributos "
        f"ou mais de {LIMITE_LINHAS} linhas.",
        "",
        "| Classe | Arquivo | Métodos | Atributos | Linhas | God Class? |",
        "|---|---|---|---|---|---|",
    ]
    for m in sorted(medidas, key=lambda m: (not m.god_class, m.arquivo, m.linha)):
        situacao = "**sim**: " + ", ".join(m.limites_excedidos()) if m.god_class else "não"
        linhas.append(
            f"| `{m.classe}` | `{m.arquivo}:{m.linha}` | {m.metodos} | {m.atributos} "
            f"| {m.linhas} | {situacao} |"
        )
    return "\n".join(linhas)


def main(argumentos: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Detecta God Classes no código Python.")
    parser.add_argument("pasta", type=Path, help="pasta do código, por exemplo: bicus")
    pasta = parser.parse_args(argumentos).pasta

    medidas = medir_pasta(pasta)
    encontradas = [m for m in medidas if m.god_class]
    texto = f"## God Class: {len(encontradas)} encontrada(s)\n\n{relatorio(medidas)}\n"
    print(texto)
    resumo = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumo:
        with open(resumo, "a", encoding="utf-8") as saida:
            saida.write(texto)


if __name__ == "__main__":
    main(sys.argv[1:])
