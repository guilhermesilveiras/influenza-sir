# Registro do uso de inteligência artificial

**Autor do trabalho** — Guilherme Salgueiro Silveira
**Ferramenta** — ChatGPT com Codex, em 27 de dezembro de 2026

## Pedido do estudante

O texto a seguir reproduz a instrução enviada pelo estudante, depois do enunciado da disciplina.

> Faça o projeto. Meu nome é Guilherme Salgueiro Silveira. Crie o repo no GitHub, deixe ele público. Faça o que for necessário. Escolha a doença também.

## Contexto enviado com o pedido

O enunciado de 2026.2 da disciplina 06280, turma T01, incluía as seguintes instruções. Os dados de acesso à planilha da turma, a saudação e os avisos administrativos foram omitidos da versão pública.

> 1. Texto em formato científico (modelo Nature 'Scientific Report' ou Science) explicando por que seu código é relevante e para quê ele serve ( min 2 páginas, max 6 páginas , colocar códigos fonte em seu github e texto prompt IA que usou e colocar link de acesso no texto)
>
> 2. Escolha uma doença ou fenômeno de características epidemiológicas e implemente seu modelo compartimental, como desde sempre no nosso website:
> https://jonesalbuquerque.blogspot.com/2016/03/ComputationalEpidemiology.html

## Como a ferramenta participou

A ferramenta escolheu o surto de influenza, pesquisou as fontes, extraiu a série pública, escreveu o código e os testes, executou os experimentos, produziu as figuras e redigiu e diagramou o artigo. Também organizou o repositório. A condição inicial, a grade de sensibilidade e o corte temporal são escolhas metodológicas realizadas nessa assistência.

O programa calcula os resultados a partir das contagens publicadas. As [instruções de reprodução](README.md#como-reproduzir), os [testes](tests/test_sir.py) e as [fontes dos dados](dados/README.md) permitem verificá-los de forma independente.
