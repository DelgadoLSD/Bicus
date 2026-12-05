# Seminário final – orientações do professor

Apresentação na segunda, 07/12/2026. Grupo 7: Hugo Costa Araújo, Lucas Silva Delgado e Luís
Felipe Martins Pereira. Slides no Canva, no design `Trabalho_Final_Eng_Soft_2`.

Texto das orientações, como o professor passou:

> **UFV – Departamento de Informática · INF323 – Engenharia de Software II**
> **Seminários sobre o projeto** · Prof. Lucas Francisco da Matta Vegi
>
> Cada grupo deverá fazer uma apresentação de no máximo 15 minutos (+ 5 min de perguntas) a
> respeito do projeto desenvolvido durante a disciplina. Nessa apresentação deverão ser
> abordados tópicos como:
>
> - Explicação da regra de negócio relativa ao tema escolhido
> - Motivação para a escolha do tema
> - Apresentação breve de ferramentas semelhantes à analisada no projeto
> - Apresentação da fase de Concepção (destacando partes principais da fase)
> - Discussão breve sobre o tamanho funcional do sistema e seu custo
> - Apresentação breve do processo customizado usado no desenvolvimento
> - Foco nas fases F4 e F5 (aproveitar maior parte da apresentação aqui):
>   - Demonstração do sistema em funcionamento
>   - Discussão de medidas preventivas usadas para evitar inserção de code smells
>   - Apresentar brevemente o pipeline de CI/CD criado e tecnologias usadas no mesmo
>   - Demonstrar o funcionamento do pipeline de CI/CD ao vivo:
>     - Fazer um commit que passe em todos os testes e, portanto, coloque o sistema em produção
>     - Fazer um commit onde um teste falhe e, portanto, o código não entre em produção
>     - Fazer um commit que tenha um smell e, portanto, uma issue é criada no GitHub
>     - Fazer um commit que refatore o smell, fechando, portanto, a issue
>     - Fazer um commit que tente refatorar o smell, mas não tenha sucesso nesse objetivo,
>       portanto a issue será fechada, porém uma nova issue será aberta pelo pipeline
>       imediatamente

## Como os slides estão divididos

| Parte | Slides | Conteúdo | Sugestão |
|---|---|---|---|
| 1 (~5 min) | 1–10 | tema, motivação, concorrentes, F1, F2, F3 | Hugo |
| 2 (~5 min) | 11–16 | módulo, histórias H01–H05, demonstração do site, camadas, code smells | Lucas |
| 3 (~5 min) | 17–22 | pipeline, tecnologias, demonstração dos 5 commits, conclusão | Luis |

As notas de cada slide no Canva trazem o texto de apoio. Os slides 15, 17, 18 e 19 descrevem o
pipeline planejado (detector de smell que abre e fecha issues, deploy no Render); se a F5 sair
diferente, eles precisam mudar junto.
