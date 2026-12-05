# Ferramentas do Bicus

Pasta de apoio: scripts usados para desenhar figuras, calcular a contagem de pontos de função e
montar os documentos. **Não fazem parte da entrega.** Os documentos oficiais são os `.docx` nas
pastas ao lado desta, em `docs/` (`F1 - Concepção`, `F2 - Análise de Pontos de Função` e
`F3 - Processo de Desenvolvimento`).
O grupo edita esses documentos à mão.

| Pasta | Conteúdo |
|---|---|
| `F1/` | Dados e gerador antigo da F1 (`conteudo.py`, `gerar.py`) e os diagramas da F1. O gerador é da primeira versão do documento e não é mais usado. |
| `F2/` | Dados da contagem (`conteudo_f2.py`), desenho dos protótipos (`prototipos.py`), cálculo e montagem das tabelas (`gerar.py`) e os scripts que aplicaram cada rodada de alterações (`aplicar_v3.py` a `aplicar_v6.py`). |
| `F2/saida/` | Figuras geradas (protótipos e modelo conceitual revisado). |
| `F3/` | Diagrama do processo (`diagrama.py`) e texto do documento (`gerar.py`). |
| `F3/saida/` | Diagrama do processo e quadro Kanban ilustrativo. |
| `F4/` | Guia da implementação: texto em `guia.html` e `gerar_pdf.py`, que imprime o PDF com o Edge e numera as páginas. Saída: `F4 - Implementação/Guia da F4.pdf`. |

Nunca regenerar um `.docx` que o grupo já editou: as alterações são aplicadas sobre o documento
do grupo, trocando só os trechos necessários.
