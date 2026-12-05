"""F5: detector de God Class usado pelo pipeline."""

from pathlib import Path

from qualidade.god_class import (
    LIMITE_ATRIBUTOS,
    LIMITE_LINHAS,
    LIMITE_METODOS,
    detectar,
    medir_codigo,
    relatorio,
)


def classe_com(metodos: int = 0, atributos_de_classe: int = 0, atributos_no_init: int = 0) -> str:
    """Monta o código de uma classe com o número pedido de métodos e atributos."""
    linhas = ["class Grande:"]
    linhas += [f"    campo_{i}: int = 0" for i in range(atributos_de_classe)]
    if atributos_no_init:
        linhas.append("    def __init__(self):")
        linhas += [f"        self.atributo_{i} = {i}" for i in range(atributos_no_init)]
    linhas += [f"    def metodo_{i}(self):\n        return {i}" for i in range(metodos)]
    if len(linhas) == 1:
        linhas.append("    pass")
    return "\n".join(linhas) + "\n"


def medir_unica(codigo: str):
    [medidas] = medir_codigo(codigo, "bicus/exemplo.py")
    return medidas


def test_conta_metodos_atributos_e_linhas():
    codigo = """
class Pedido:
    __tablename__ = "pedido"
    id: int
    LIMITE = 3

    def __init__(self, total):
        self.total = total
        self.itens = []

    @property
    def vazio(self):
        return not self.itens

    def adicionar(self, item):
        self.itens.append(item)
        self.total += item.preco
"""
    medidas = medir_unica(codigo)

    assert medidas.classe == "Pedido"
    assert medidas.linha == 2
    assert medidas.metodos == 3  # __init__, vazio e adicionar
    assert medidas.atributos == 4  # id, LIMITE, total e itens; __tablename__ não conta
    assert medidas.linhas == 16


def test_atributo_atribuido_em_varios_metodos_conta_uma_vez():
    codigo = """
class Contador:
    def __init__(self):
        self.valor = 0

    def somar(self):
        self.valor += 1
"""
    assert medir_unica(codigo).atributos == 1


def test_atributo_de_outro_objeto_nao_conta():
    codigo = """
class Copiador:
    def copiar(self, outro):
        outro.valor = 1
"""
    assert medir_unica(codigo).atributos == 0


def test_no_limite_de_metodos_nao_e_god_class():
    medidas = medir_unica(classe_com(metodos=LIMITE_METODOS))
    assert not medidas.god_class


def test_acima_do_limite_de_metodos_e_god_class():
    medidas = medir_unica(classe_com(metodos=LIMITE_METODOS + 1))
    assert medidas.god_class
    assert medidas.limites_excedidos() == ["métodos"]


def test_acima_do_limite_de_atributos_e_god_class():
    metade = LIMITE_ATRIBUTOS // 2 + 1
    medidas = medir_unica(classe_com(atributos_de_classe=metade, atributos_no_init=metade))
    assert medidas.atributos > LIMITE_ATRIBUTOS
    assert medidas.limites_excedidos() == ["atributos"]


def test_acima_do_limite_de_linhas_e_god_class():
    corpo = "\n".join(f"    # linha {i}" for i in range(LIMITE_LINHAS))
    medidas = medir_unica(f"class Comprida:\n{corpo}\n    pass\n")
    assert medidas.limites_excedidos() == ["linhas"]


def test_mede_classes_aninhadas():
    codigo = """
class Externa:
    class Interna:
        pass
"""
    nomes = [m.classe for m in medir_codigo(codigo, "bicus/exemplo.py")]
    assert nomes == ["Externa", "Interna"]


def test_identificador_junta_arquivo_e_classe():
    assert medir_unica(classe_com()).identificador == "bicus/exemplo.py::Grande"


def test_detectar_percorre_a_pasta_e_devolve_so_as_god_classes(tmp_path: Path):
    pasta = tmp_path / "bicus"
    (pasta / "services").mkdir(parents=True)
    (pasta / "pequena.py").write_text(classe_com(metodos=2), encoding="utf-8")
    (pasta / "services" / "grande.py").write_text(
        classe_com(metodos=LIMITE_METODOS + 1), encoding="utf-8"
    )

    [encontrada] = detectar(pasta)

    assert encontrada.arquivo == "bicus/services/grande.py"


def test_relatorio_lista_as_god_classes_primeiro():
    pequena = medir_unica(classe_com(metodos=1))
    grande = medir_unica(classe_com(metodos=LIMITE_METODOS + 1))

    texto = relatorio([pequena, grande])

    assert texto.index("**sim**: métodos") < texto.index("| não |")
