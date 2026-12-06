"""Painel de Minhas solicitações: um resumo do que o cliente já pediu."""

from collections import Counter
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from bicus.domain import EstadoSolicitacao, Turno
from bicus.extensions import db
from bicus.formatos import dinheiro
from bicus.models import Solicitacao, Usuario
from bicus.services.solicitacoes_service import LIMITE_PENDENTES

POUCAS_VAGAS = 2
EM_ABERTO = (EstadoSolicitacao.PENDENTE, EstadoSolicitacao.ACEITA)
ORDEM_DOS_TURNOS = list(Turno)

class AgendaDoCliente:
    """Os próximos serviços do cliente: pendentes e aceitas de hoje em diante."""

    def __init__(self, solicitacoes: list[Solicitacao], hoje: date):
        self.solicitacoes = solicitacoes
        self.hoje = hoje

    def proximas(self) -> list[Solicitacao]:
        """Pendentes e aceitas de hoje em diante, da mais próxima para a mais distante."""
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

    def texto_proxima(self) -> str:
        proxima = self.proxima()
        if proxima is None:
            return "Nenhum serviço agendado."
        dias = self.dias_ate_proxima()
        quando = {0: "hoje", 1: "amanhã"}.get(dias, f"em {dias} dias")
        return (
            f"{proxima.data_desejada:%d/%m/%Y}, {proxima.turno.value}: "
            f"{proxima.servico.titulo} ({quando})"
        )


class PainelDoCliente:
    """Resumo das solicitações do cliente, mostrado no topo de Minhas solicitações."""

    # Consulta ao banco

    def __init__(self, cliente: Usuario, hoje: date):
        self.cliente = cliente
        self.hoje = hoje
        self.solicitacoes = self._carregar()
        self.agenda = AgendaDoCliente(self.solicitacoes, hoje)

    def _carregar(self) -> list[Solicitacao]:
        consulta = select(Solicitacao).where(Solicitacao.cliente_id == self.cliente.id)
        return list(db.session.scalars(consulta))

    # Contagens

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

    def prestadores_distintos(self) -> int:
        return len({solicitacao.servico.prestador_id for solicitacao in self.solicitacoes})

    def categoria_mais_pedida(self) -> str | None:
        contagem = Counter(solicitacao.servico.categoria.nome for solicitacao in self.solicitacoes)
        return contagem.most_common(1)[0][0] if contagem else None

    # Regra do limite de pendentes

    def vagas_restantes(self) -> int:
        """NF11.5: quantas solicitações ainda cabem até o limite de pendentes."""
        return max(LIMITE_PENDENTES - self.pendentes(), 0)

    def atingiu_limite(self) -> bool:
        return self.vagas_restantes() == 0

    # Gasto estimado

    def gasto_minimo_estimado(self) -> Decimal:
        """Soma dos preços mínimos das pendentes e aceitas (só estimativa: S6, sem pagamento)."""
        return sum(
            (s.servico.preco_minimo for s in self.solicitacoes if s.estado in EM_ABERTO),
            Decimal(0),
        )

    def gasto_maximo_estimado(self) -> Decimal:
        return sum(
            (s.servico.preco_maximo for s in self.solicitacoes if s.estado in EM_ABERTO),
            Decimal(0),
        )

    # Textos e cores da tela

    def texto_vagas(self) -> str:
        if self.atingiu_limite():
            return f"Você atingiu o limite de {LIMITE_PENDENTES} solicitações pendentes."
        vagas = self.vagas_restantes()
        palavra = "solicitação" if vagas == 1 else "solicitações"
        return f"Você ainda pode enviar {vagas} {palavra} (limite de {LIMITE_PENDENTES} pendentes)."

    def texto_gasto(self) -> str:
        minimo, maximo = self.gasto_minimo_estimado(), self.gasto_maximo_estimado()
        if not maximo:
            return "Nenhum gasto previsto."
        return f"{dinheiro(minimo)} a {dinheiro(maximo)}"

    def cor_do_limite(self) -> str:
        """Cor do Bootstrap para o aviso do limite: vermelho no limite, amarelo perto dele."""
        if self.atingiu_limite():
            return "danger"
        return "warning" if self.vagas_restantes() <= POUCAS_VAGAS else "success"
