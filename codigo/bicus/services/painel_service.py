"""Painel de Minhas solicitações: um resumo do que o cliente já pediu.

O painel junta três partes, cada uma com uma responsabilidade:
- ResumoDasSolicitacoes: as contagens e o limite de pendentes (NF11.5);
- AgendaDoCliente: o próximo serviço;
- EstimativaDeGasto: a faixa de gasto das pendentes e aceitas.
Os textos e as cores ficam na tela (views/solicitacoes/_painel.html).
"""

from collections import Counter
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from bicus.domain import EstadoSolicitacao, Turno
from bicus.extensions import db
from bicus.models import Solicitacao, Usuario
from bicus.services.solicitacoes_service import LIMITE_PENDENTES

POUCAS_VAGAS = 2
EM_ABERTO = (EstadoSolicitacao.PENDENTE, EstadoSolicitacao.ACEITA)
ORDEM_DOS_TURNOS = list(Turno)


class ResumoDasSolicitacoes:
    """Quantas solicitações o cliente tem em cada estado e quantas ainda cabem no limite."""

    limite = LIMITE_PENDENTES

    def __init__(self, solicitacoes: list[Solicitacao]):
        self.solicitacoes = solicitacoes

    def total(self) -> int:
        return len(self.solicitacoes)

    def total_por_estado(self, estado: EstadoSolicitacao) -> int:
        return sum(1 for solicitacao in self.solicitacoes if solicitacao.estado == estado)

    def pendentes(self) -> int:
        return self.total_por_estado(EstadoSolicitacao.PENDENTE)

    def aceitas(self) -> int:
        return self.total_por_estado(EstadoSolicitacao.ACEITA)

    def canceladas(self) -> int:
        return self.total_por_estado(EstadoSolicitacao.CANCELADA)

    def vagas_restantes(self) -> int:
        """NF11.5: quantas solicitações ainda cabem até o limite de pendentes."""
        return max(self.limite - self.pendentes(), 0)

    def atingiu_limite(self) -> bool:
        return self.vagas_restantes() == 0

    def perto_do_limite(self) -> bool:
        return self.vagas_restantes() <= POUCAS_VAGAS

    def prestadores_distintos(self) -> int:
        return len({solicitacao.servico.prestador_id for solicitacao in self.solicitacoes})

    def categoria_mais_pedida(self) -> str | None:
        contagem = Counter(solicitacao.servico.categoria.nome for solicitacao in self.solicitacoes)
        return contagem.most_common(1)[0][0] if contagem else None

class AgendaDoCliente:
    """Os próximos serviços do cliente: pendentes e aceitas de hoje em diante."""

    def __init__(self, solicitacoes: list[Solicitacao], hoje: date):
        self.solicitacoes = solicitacoes
        self.hoje = hoje

    def proximas(self) -> list[Solicitacao]:
        """Da mais próxima para a mais distante; no mesmo dia, pela ordem dos turnos."""
        futuras = [
            solicitacao
            for solicitacao in self.solicitacoes
            if solicitacao.estado in EM_ABERTO and solicitacao.data_desejada >= self.hoje
        ]
        return sorted(futuras, key=lambda s: (s.data_desejada, ORDEM_DOS_TURNOS.index(s.turno)))

    def proxima(self) -> Solicitacao | None:
        proximas = self.proximas()
        return proximas[0] if proximas else None

    def dias_ate_proxima(self) -> int | None:
        proxima = self.proxima()
        return (proxima.data_desejada - self.hoje).days if proxima else None


class EstimativaDeGasto:
    """Faixa de gasto das pendentes e aceitas. Só uma estimativa: a plataforma não intermedia o
    pagamento (S6)."""

    def __init__(self, solicitacoes: list[Solicitacao]):
        self.servicos = [s.servico for s in solicitacoes if s.estado in EM_ABERTO]

    def minimo(self) -> Decimal:
        return sum((servico.preco_minimo for servico in self.servicos), Decimal(0))

    def maximo(self) -> Decimal:
        return sum((servico.preco_maximo for servico in self.servicos), Decimal(0))


@dataclass(frozen=True)
class PainelDoCliente:
    resumo: ResumoDasSolicitacoes
    agenda: AgendaDoCliente
    gasto: EstimativaDeGasto


def montar_painel(cliente: Usuario, hoje: date) -> PainelDoCliente:
    """Lê as solicitações do cliente uma vez e monta as três partes do painel."""
    consulta = select(Solicitacao).where(Solicitacao.cliente_id == cliente.id)
    solicitacoes = list(db.session.scalars(consulta))
    return PainelDoCliente(
        resumo=ResumoDasSolicitacoes(solicitacoes),
        agenda=AgendaDoCliente(solicitacoes, hoje),
        gasto=EstimativaDeGasto(solicitacoes),
    )
