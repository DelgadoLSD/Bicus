# F5 – Pipeline de CI/CD e refatoração

Prazo: 11/12/2026, no mesmo repositório da F4. Resumo do enunciado passado pelo professor (não é
o texto original).

## O que o pipeline deve fazer

A cada commit, o pipeline do GitHub Actions deve:

1. rodar a suíte de testes unitários do módulo implementado na F4;
2. detectar automaticamente as ocorrências de um code smell estudado em sala (sugestão do
   professor: God Class);
3. criar uma issue no GitHub para cada ocorrência encontrada;
4. colocar o sistema em produção se todos os testes passarem (Heroku, Render, Railway, AWS,
   Docker ou outro).

## Refatoração

Depois, refatorar à mão pelo menos um smell detectado, num commit que feche a issue (mensagem
com `Closes #N`). Se o smell continuar no código, o pipeline abre outra issue.

## Entrega

Um PDF explicando como o pipeline foi criado e qual smell ele detecta, com evidências:

- link do repositório;
- issues criadas automaticamente;
- commits que removem smells;
- link do sistema em produção.

## Estado em 05/12/2026

- O `.github/workflows/ci.yml` tem os jobs `lint` (ruff) e `testes` (Postgres 17, migrações,
  `flask db check`, pytest). Os jobs `smells` e `deploy` estão reservados, comentados, para
  rodar só na `main` e depois de `testes`.
- O `codigo/pyproject.toml` diz que o smell escolhido sai da barreira do ruff e passa a ser só
  reportado pelo pipeline.
- Já existem `/saude` (health check), configuração por variáveis de ambiente e `wsgi.py` pronto
  para o gunicorn.
- Falta decidir o smell e a ferramenta de detecção, escrever o job de issues, escolher a
  hospedagem e o job de deploy, e ter no código ao menos uma ocorrência do smell para refatorar.
- A demonstração ao vivo do pipeline é no seminário de 07/12 (ver
  [../Seminário/ORIENTACOES.md](../Seminário/ORIENTACOES.md)).
