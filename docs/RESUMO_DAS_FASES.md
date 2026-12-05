# Bicus – o que fizemos em cada fase

Resumo escrito em 05/12/2026 para relembrar o trabalho antes do seminário. Os documentos
completos de cada fase estão nas pastas ao lado.

## Visão geral

O Bicus é um marketplace de bicos e pequenos serviços locais: jardinagem, aulas particulares,
pequenos reparos, faxina. O cliente escolhe uma categoria e um raio de busca, e o sistema mostra os
prestadores próximos, ordenados por uma combinação de distância e nota média. Depois do serviço, o
cliente avalia o prestador, e essa nota passa a pesar nas próximas buscas. A plataforma só aproxima
as partes: não processa pagamento (requisito S6).

O problema que motivou o tema: hoje esses serviços circulam por indicação boca a boca e grupos de
WhatsApp e Facebook. O cliente não consegue comparar prestadores, e o prestador novo, sem rede de
indicações, não consegue os primeiros trabalhos.

Disciplina INF323 – Engenharia de Software II (UFV), com o professor Lucas Vegi. Grupo: Hugo Costa
Araújo (112684), Lucas Silva Delgado (112685) e Luis Felipe Martins Pereira (112710). No
planejamento da F1, Hugo ficou como analista-projetista e Lucas e Luis como
programadores-testadores.

| Fase | O que é | Situação | Onde está |
|---|---|---|---|
| F1 | Concepção: requisitos, casos de uso, modelo conceitual, ciclos | entregue | `docs/F1 - Concepção` |
| F2 | Análise de pontos de função: tamanho, esforço, prazo e custo | entregue (no mesmo documento da F1) | `docs/F2 - Análise de Pontos de Função` |
| F3 | Processo de desenvolvimento customizado + MPS.BR | entregue | `docs/F3 - Processo de Desenvolvimento` |
| F4 | Implementação de um módulo, com testes e prevenção de code smells | entregue em 22/11 | `codigo/` e `docs/F4 - Implementação` |
| F5 | Pipeline de CI/CD e refatoração | prazo 11/12, ainda não feita | `docs/F5 - Pipeline CI-CD` |
| Seminário | Apresentação final, 15 min + 5 de perguntas | segunda, 07/12 | Canva, `Trabalho_Final_Eng_Soft_2`; `docs/Seminário` |

## F1 – Concepção

Na F1 levantamos o que o sistema inteiro deve fazer: 20 requisitos funcionais, 84 não funcionais e
8 suplementares, organizados em 6 casos de uso e planejados em 4 ciclos de 400 h (1.600 h no
total). O modelo seguido foi o exemplo de Concepção do professor.

**Requisitos funcionais (F1 a F20), por área:**

- Conta: F1 Cadastrar usuário, F2 Login, F3 Editar dados da conta.
- Prestador: F4 Cadastrar perfil de prestador, F5 Gerenciar serviços oferecidos, F6 Definir
  disponibilidade.
- Busca: F7 Obter localização geográfica, F8 Buscar prestadores por categoria, F9 Calcular
  pontuação de recomendação, F10 Visualizar perfil do prestador.
- Solicitação: F11 Solicitar serviço, F12 Responder solicitação, F13 Concluir serviço, F17
  Consultar histórico.
- Reputação: F14 Avaliar prestador, F15 Atualizar reputação, F16 Responder avaliação.
- Administração: F18 Denunciar conteúdo, F19 Moderar denúncias, F20 Gerenciar categorias.

Cada RF tem seus NFs embaixo (NF8.3, NF11.2 etc.), com categoria e as marcas Desejável e
Permanente. Os suplementares cobrem: web responsiva (S1), app mobile desejável (S2), maiores de 18
anos (S3), LGPD (S4), senha com hash (S5), a plataforma não intermedia pagamento (S6), português e
formatos brasileiros (S7) e hospedagem em nuvem (S8).

**Casos de uso:**

| Caso de uso | Ator | RFs |
|---|---|---|
| Contratar serviço | Cliente | F7, F8, F9, F10, F11 |
| Responder solicitação | Prestador | F12, F17 |
| Concluir serviço | Prestador | F13, F17 |
| Avaliar prestador | Cliente | F13, F14, F15 |
| Tornar-se prestador | Cliente | F4, F5, F6, F7 |
| Moderar denúncia | Administrador | F18, F19, F15 |

**Modelo conceitual preliminar:** 8 conceitos (Usuário, Prestador, Serviço, Categoria,
Solicitação, Avaliação, Denúncia, Administrador), cada um com as operações CRUD que o sistema faz
sobre ele. Também listamos 6 consultas, como "prestadores mais bem avaliados por categoria e
cidade" e "taxa de aceitação e cancelamento por prestador".

**Ciclos, priorizados por risco:**

| Ciclo | Casos de uso | Manutenção (CRUD) | Horas |
|---|---|---|---|
| 1 | Contratar serviço | Categoria + persistência geoespacial e API de geocodificação | 400 |
| 2 | Tornar-se prestador, Responder solicitação | Usuário | 400 |
| 3 | Concluir serviço, Avaliar prestador | Serviço, Prestador | 400 |
| 4 | Moderar denúncia | Solicitação, Avaliação, Denúncia, Administrador + as 6 consultas | 400 |

Contratar serviço ficou no ciclo 1 por ser o núcleo do Bicus e o ponto de maior incerteza técnica
(geolocalização, busca por raio e ranking). Como o cadastro só entra no ciclo 2, o ciclo 1 usa
dados de teste inseridos por stubs. Essa mesma escolha guiou a F4.

O cronograma tem 100 dias úteis, com os ciclos sobrepostos: enquanto Lucas e Luis implementam e
testam um ciclo, Hugo já analisa e projeta o seguinte. Cada ciclo é Análise (80 h) + Projeto
(80 h) + Implementação (160 h) + Testes (80 h), com 5 dias de folga fora da conta.

Um ponto ficou em aberto: o NF9.1 diz que a fórmula da pontuação está "a definir", só com a regra
de que a nota pesa mais que a distância. A fórmula foi decidida na F4.

## F2 – Análise de Pontos de Função

Na F2 medimos o tamanho do sistema inteiro: 376 pontos de função ajustados, o que dá 1.880 h,
4,8 meses com 3 pessoas e um preço de R$ 105.895,20. O enunciado pedia a F2 no mesmo documento da
F1, então ela é uma continuação dele.

**O que entrou no documento além da F1:**

- Protótipos das telas: 9 protótipos com 26 telas (T01 a T26), da tela de login até a
  administração de categorias. Foram a base da contagem.
- Modelo conceitual revisado (só na parte da F2; a F1 manteve o preliminar). Prestador virou
  subclasse de Usuário, entraram atributos que faltavam (senha, aceite dos termos, situação da
  conta, quem cancelou a solicitação) e as multiplicidades.
- A contagem, os cálculos e os cenários de esforço.

**Contagem:**

| Tipo | Funções | PF |
|---|---|---|
| ALI (arquivos internos: as 8 classes do modelo) | 8, todos simples | 56 |
| AIE (arquivo externo: a API de geocodificação) | 1 | 5 |
| EE (entradas: formulários, botões, navegação) | 43 | 158 |
| CE (consultas: listas e combos) | 15 | 56 |
| SE (saídas com cálculo: a busca e o perfil do prestador) | 2, ambas complexas | 14 |
| **Pontos de função brutos** | | **289** |

Sobre os 289 aplicamos uma margem de 30% (289 × 1,30 = 376). O fator de ajuste deu 1,00, porque a
soma das 14 características gerais foi 35 (0,65 + 0,01 × 35). Resultado: 376 PF ajustados.

**Esforço, prazo e custo (cenário adotado):**

- Produtividade: 5 h/PF. A tabela da aula vai de 6,5 a 12 h/PF para linguagens orientadas a
  objeto; o grupo baixou a faixa considerando desenvolvimento assistido por IA e usou o meio da
  faixa favorável (4 a 6 h/PF).
- Esforço: 376 × 5 = 1.880 h, ou 14,46 homens-mês a 130 h/mês.
- Prazo: 14,46 ÷ 3 pessoas = 4,82 meses.
- Custo: equipe a R$ 45/h (R$ 84.591,00) + gastos extras com domínio, hospedagem, internet e
  energia (R$ 3.655,00), com 20% de lucro = R$ 105.895,20.

| Cenário | h/PF | Esforço | Prazo | Preço |
|---|---|---|---|---|
| Favorável (adotado) | 5 | 1.880 h | 4,82 meses | R$ 105.895,20 |
| Intermediário | 9 | 3.384 h | 8,68 meses | R$ 190.660,80 |
| Desfavorável | 16 | 6.016 h | 15,43 meses | R$ 338.890,80 |

Comparado ao planejamento da F1 (1.600 h), a APF deu 1.880 h, cerca de 1,2 vez o planejado.

## F3 – Processo customizado

Na F3 definimos nosso próprio processo: RUP nas fases iniciais, Kanban de fluxo contínuo na
construção (sem sprints), práticas do XP e três resultados do MPS.BR nível G (GRE3, GRE4 e GPR16).
Foi um documento separado, só texto, mais um diagrama de atividades UML entregue como imagem à
parte ([Diagrama do processo.png](F3%20-%20Processo%20de%20Desenvolvimento/Diagrama%20do%20processo.png)).

| Método | O que pegamos dele |
|---|---|
| RUP | Só Concepção e Elaboração, que são a F1 e a F2 |
| Kanban | Quadro Backlog → Fazendo → Testes → Pronto, fluxo contínuo sem sprints, no máximo 1 tarefa em andamento por pessoa |
| XP | Programação em par nas histórias complexas, testes automatizados, integração contínua a cada push |
| Scrum (inspiração) | Histórias de usuário e um check-in diário por mensagem |

Como não há cliente externo, nós três somos o Product Owner e os desenvolvedores, sem outros papéis
formais.

**Como o trabalho anda:**

1. No fim da Elaboração, cada requisito funcional vira história de usuário, com critérios de
   aceitação e o RF de origem, e vai para o Backlog.
2. Quem fica livre puxa a próxima história. As complexas são feitas em par, com a revisão
   acontecendo durante a implementação; as simples são individuais e revisadas por outro
   integrante.
3. Os testes são escritos junto com o código e rodam a cada push.
4. Na coluna Testes, a história é conferida pelos testes e pelos critérios. Se algo falha, volta
   para Fazendo.
5. Só vai para Pronto com critérios conferidos, testes passando e código integrado à versão
   principal.
6. Se alguém trava, abre um cartão de impedimento no quadro e anota nele a análise e a resolução.
7. No fim, testes do sistema completo e uma entrega única.

**MPS.BR nível G.** O enunciado pedia três resultados diferentes dos usados em sala (GPR1, GPR13,
GRE1 e GRE5):

- GRE3, rastreabilidade bidirecional: a história cita o RF, e os commits e testes citam a
  história. Dá para ir do requisito ao código e voltar.
- GRE4, revisões de consistência com os requisitos: todo código é revisado (em par ou por outro
  integrante) e conferido contra os critérios na coluna Testes.
- GPR16, registro e tratamento de problemas: o cartão de impedimento, acompanhado por todos no
  check-in diário.

## F4 – Implementação

Na F4 implementamos o módulo Contratação de serviço, o caso de uso do ciclo 1 da F1, em 5
histórias (H01 a H05). O módulo tem 98 testes passando e o ruff sem nenhum aviso (conferido em
05/12). A entrega foi o link do repositório público, em 22/11. Detalhes em
[codigo/README.md](../codigo/README.md), [codigo/ESTRUTURA.md](../codigo/ESTRUTURA.md) e no
[plano da F4](F4%20-%20Implementação/Plano%20da%20F4.txt).

**O que o professor pediu:** implementar um módulo relevante numa linguagem para web, usando o
processo da F3, tomando medidas para não inserir os code smells vistos em sala, com o código num
repositório público e uma suíte de testes unitários.

**O módulo.** O fluxo é: Entrar como → Buscar prestadores → Solicitar → Minhas solicitações →
Cancelar. O que pertence a outros módulos foi simulado:

- o login virou a tela "Entrar como", que lista usuários de exemplo, sem senha;
- prestadores, serviços, notas médias e coordenadas vêm de dados de exemplo em bairros de Viçosa;
- as 7 categorias do NF20.4 são criadas pela migração do banco.

O que é do módulo foi implementado de verdade e testado: busca, filtros, distância, pontuação,
solicitação e cancelamento.

| História | O que faz | Requisitos |
|---|---|---|
| H01 Solicitar serviço | Formulário com descrição, data e turno. Recusa campo vazio, data passada, pedido ao próprio serviço e mais de 10 pendentes | F11: NF11.1, NF11.2, NF11.3, NF11.5, NF13.1 |
| H02 Minhas solicitações | Lista as do cliente, a mais recente primeiro; cancela só as pendentes, sem justificativa | F17 simplificado, NF11.6 |
| H03 Buscar por categoria e raio | Distância em linha reta (Haversine). Esconde o próprio usuário, perfil desativado, serviço inativo, prestador indisponível hoje e quem não se desloca até o cliente | F8, F7: NF8.1 a NF8.5, NF4.3, NF6.2 |
| H04 Mais recomendados primeiro | Ordena pela pontuação; empate: mais avaliações, depois o mais perto | F9: NF9.1, NF9.2 |
| H05 Escolher a ordem | Clicar em Preço, Avaliação ou Distância reordena a lista; empate decidido pela recomendação | NF8.8, requisito novo criado na F4 |

O plano dividia o módulo em Parte A (H01 e H02, solicitação, feita por uma pessoa) e Parte B (H03
a H05, busca, feita em par), seguindo a regra da F3 de par só nas histórias complexas.

**A fórmula da recomendação**, que a F1 tinha deixado "a definir", foi decidida pelo grupo em
19/11:

```
pontuação = 0,6 × (nota média / 5) + 0,4 × (1 − distância / raio da busca)
```

A nota vale até 0,6 e a proximidade até 0,4, então a nota pesa mais, como pede o NF9.1. Prestador
sem avaliação conta como nota 3, para não ficar sempre em último: é o problema do prestador novo,
citado no tema. O desempate usa o número de avaliações no lugar de "serviços concluídos", que o
módulo não registra.

**Tecnologias:** Python 3.14, Flask, SQLAlchemy, Flask-Migrate, templates Jinja com Bootstrap,
pytest e ruff. O banco é SQLite na máquina e PostgreSQL 17 no CI.

**Organização do código, em camadas:** controllers (rotas) → services (regras, em Python puro) →
models (banco), com domain (enums e Coordenada) usado por todas. Cada camada só conhece as de
baixo. Por isso as regras são testadas direto, sem subir o servidor.

**Testes:** 98 testes, entre unitários (as regras) e de integração (as páginas). Cada teste cria o
próprio banco em memória e só os dados de que precisa. Regras que dependem do dia de hoje recebem a
data como parâmetro. Para conferir que os testes pegam erros, quebramos de propósito cada regra
numa cópia do código e vimos algum teste falhar.

**Prevenção de code smells** (lista do capítulo de refatoração do livro do Marco Tulio Valente):

| Smell | Medida no código |
|---|---|
| Método longo, complexidade alta | ruff barra função com complexidade acima de 8, mais de 30 comandos, mais de 8 desvios ou mais de 4 returns |
| Muitos parâmetros | ruff barra mais de 5; dados do formulário agrupados em DadosSolicitacao |
| Obsessão por primitivos | Enums para turno, estado e unidade de cobrança; Coordenada no lugar de dois números soltos |
| Objeto mutável | Coordenada imutável |
| Números mágicos | ruff barra; pesos e limites em constantes com nome (PESO_NOTA, LIMITE_PENDENTES) |
| Classe grande | rotas, regras e banco em camadas separadas |
| Feature envy | a regra fica com o dado: pode_cancelar() na Solicitacao, indisponivel_em() e alcanca() no Prestador |
| Variável global | nenhum estado global; configuração pela app factory do Flask |
| Código duplicado | cada regra num lugar só, usada pela rota e pelos testes |

**Integração contínua hoje:** a cada push, o GitHub Actions roda dois jobs. O lint roda o ruff. O
de testes sobe um PostgreSQL, aplica as migrações do zero, confere se os modelos batem com as
migrações e roda o pytest. Os jobs smells e deploy já estão reservados no ci.yml, comentados, para
a F5.

**Quem fez o quê, pelo histórico do git:** o Luis Felipe fez a base comum entre 16 e 18/11
(estrutura, modelos, dados simulados, Entrar como, CI) e as primeiras versões da busca e de Minhas
solicitações. O Lucas fez em 19/11 as validações e a suíte de testes, os filtros que faltavam na
busca, a H04 e a H05, e em 22/11 o README final. Os commits citam a história ("H03: ..."), direto
na main, sem branches.

**Bons exemplos para a demonstração**, entrando como Ana (Centro):

- Faxina com 5 km mostra quatro prestadoras e todas as ordenações.
- Montagem de móveis e Pequenos reparos não mostram ninguém: um prestador está indisponível e o
  outro não se desloca até a Ana.
- No formulário, o calendário não deixa escolher dia antes de hoje, e o servidor confere de novo
  (NF11.2). Uma solicitação cancelada continua na lista, como histórico.

## F5 – Pipeline de CI/CD

A F5 ainda não foi feita: o prazo é 11/12, mas a demonstração ao vivo do pipeline é no seminário
de 07/12. Hoje o ci.yml só tem os jobs de lint e de testes. O enunciado e o que já está preparado
estão em [F5 - Pipeline CI-CD/ENUNCIADO.md](F5%20-%20Pipeline%20CI-CD/ENUNCIADO.md).

O pipeline planejado (o que os slides 15, 17, 18 e 19 descrevem):

```
push ──> testes (pytest) ──> testes passam? ──sim──> deploy no Render (sistema em produção)
   │                              │           └─sim──> detector de smell (abre uma issue por
   │                              │                    ocorrência, fecha as que sumiram)
   │                              └──não──> nada é publicado
   └──> lint (ruff)
```

O lint e os testes já rodam hoje. O deploy e o detector de smell, que no plano só rodam na main e
depois dos testes, são o que a F5 precisa criar. Se a F5 sair diferente (outro smell, outra
hospedagem), esses slides mudam junto.

## Seminário de segunda (07/12)

O seminário tem no máximo 15 minutos, mais 5 de perguntas. O professor pede que a maior parte do
tempo vá para a F4 e a F5, incluindo uma demonstração ao vivo do pipeline. Orientações completas em
[Seminário/ORIENTACOES.md](Seminário/ORIENTACOES.md).

| Tópico pedido pelo professor | De onde sai | Slides no Canva |
|---|---|---|
| Regra de negócio do tema | Tema e F1 | 3 |
| Motivação para o tema | Tema | 4 |
| Ferramentas semelhantes | Pesquisa feita para os slides | 5 |
| Concepção, com as partes principais | F1 | 6, 7 e 8 |
| Tamanho funcional e custo | F2 | 9 |
| Processo customizado | F3 | 10 |
| Demonstração do sistema | F4 | 11, 12 e 13 |
| Medidas contra code smells | F4 | 14, 15 e 16 |
| Pipeline de CI/CD e tecnologias | F5 | 17 e 18 |
| Demonstração ao vivo do pipeline | F5 | 19 |

**Ferramentas semelhantes (slide 5):**

- [GetNinjas](https://tecnoblog.net/responde/como-funciona-o-getninjas/): o profissional compra
  moedas para liberar o contato de um cliente, mesmo sem fechar o serviço.
- [Triider](https://www.mobiletime.com.br/noticias/06/02/2020/triider-app-que-conecta-clientes-a-profissionais-de-servicos-domesticos-chega-a-sao-paulo/):
  serviços domésticos, com uma taxa sobre cada serviço fechado pelo app.
- [TaskRabbit](https://www.taskrabbit.com/blog/how-pricing-works-on-taskrabbit-and-what-it-means-for-your-earnings/):
  cobra do cliente uma taxa por cima do valor por hora do prestador. Foi
  [comprado pela IKEA em 2017](https://www.wbur.org/news/2017/09/29/taskrabbit-sold-to-ikea).
- [Thumbtack](https://www.thumbtack.com/pro): cobra do profissional por contato, e vários disputam
  o mesmo pedido.

O Bicus é voltado para bicos de bairro: a lista é montada pelo raio de distância, ordenada pela
nota e pela proximidade, e o contato acontece pela solicitação.

**Os 5 commits da demonstração do pipeline:**

| Commit | O que o pipeline tem de fazer |
|---|---|
| 1. Passa em todos os testes | Coloca o sistema em produção |
| 2. Faz um teste falhar | Não publica nada |
| 3. Insere um smell | Abre uma issue no GitHub |
| 4. Refatora o smell | Fecha a issue |
| 5. Tenta refatorar, mas o smell continua | Fecha a issue e abre outra em seguida |

Nenhum desses 5 funciona hoje, porque depende da F5.

**Divisão sugerida:** Parte 1 com o Hugo (slides 1 a 10: tema, F1, F2 e F3), Parte 2 com o Lucas
(11 a 16: sistema e code smells), Parte 3 com o Luis (17 a 22: pipeline e encerramento). Cada
parte tem cerca de 5 minutos, e as notas de cada slide no Canva trazem o texto de apoio.
