# Do pico da influenza ao total de alunos que adoeceram

**Guilherme Salgueiro Silveira**<br>
UFRPE, disciplina 06280, turma T01, 2026.2

Em 27 de janeiro de 1978, um internato inglês tinha **298 alunos acamados**. Para aquele dia, o modelo SIR estimou 290. A diferença parecia pequena. Mas, ao acompanhar quantos alunos já tinham passado pelo compartimento de infectados, apareceu um problema. **No dia do pico, o modelo já acumulava cerca de 513 casos.** A escola registrou 512 ao longo de todo o surto.

Como o modelo conseguiu acertar a data do pico e, ao mesmo tempo, contar tantos casos a mais?

## Registro do uso de IA

Em 27 de dezembro de 2026, o pedido inicial ao ChatGPT com Codex incluiu o enunciado da [disciplina](https://jonesalbuquerque.blogspot.com/2016/03/ComputationalEpidemiology.html) e a instrução abaixo.

> Faça o projeto. Meu nome é Guilherme Salgueiro Silveira. Crie o repo no GitHub, deixe ele público. Faça o que for necessário. Escolha a doença também.

A ferramenta selecionou o surto de influenza de 1978, reuniu os dados e definiu os experimentos. Também implementou e testou o código, executou a análise, produziu as figuras e redigiu o artigo em LaTeX.

## Oito prompts para reproduzir a investigação

Os prompts abaixo foram elaborados depois da análise. Cada um permite reproduzir uma etapa e conferir o resultado que motivou a pergunta seguinte.

### 1. Por que estudar esse surto?

> Use o surto de influenza de 1978 em um internato inglês. Verifique se há registros diários e uma contagem de pessoas que adoeceram.

O [relato da escola](dados/README.md) informa que 512 dos 763 alunos adoeceram. A série do pacote *outbreaks* acompanha os acamados por 14 dias. Com essas duas medidas, é possível ajustar o modelo a uma e usar a outra para conferir o resultado.

### 2. O que cada linha da série conta?

> Some a coluna `in_bed` e explique a unidade do resultado com um exemplo.

A soma das [14 observações](dados/influenza.csv) dá 1.559 alunos-dia. Um aluno que passou três dias de cama aparece em três linhas e conta uma única vez no total de pessoas. O modelo precisa distinguir quem está doente hoje de quem já adoeceu em algum momento.

### 3. Como representar essas duas contagens?

> Implemente o SIR em Python com 760 suscetíveis, três infectados e zero removidos. Calcule os infectados atuais e os casos acumulados.

Em [sir.py](sir.py), o número de infectados no instante *t* é *I(t)*. Nesse cenário, o acumulado é *763 − S(t)*. Usar os acamados como aproximação de *I(t)* pressupõe que o período de repouso acompanhe o período de transmissão. Essa é uma das hipóteses mais importantes do trabalho.

### 4. O modelo recupera o pico?

> Ajuste as taxas de transmissão e remoção às contagens diárias. Reserve o total histórico para a comparação final.

O [ajuste de referência](figuras/curva.png) reproduziu o pico em 27 de janeiro. Na mesma data, o [acumulado simulado](resultados/trajetorias.csv) chegou a 512,6. Ao fim do surto, a estimativa alcançou 744,4 casos, cerca de 232 acima do registro.

### 5. O erro pode vir da integração numérica?

> Reduza o passo de integração à metade. Compare o resultado com outro integrador e verifique se a população permanece constante.

Nos dois cenários principais, a mudança de passo alterou a curva de infectados em menos de 0,0001 aluno nos instantes comparáveis. Os [testes](tests/test_sir.py) também confrontam o método de Runge–Kutta de quarta ordem com o DOP853. Essa diferença numérica é pequena demais para explicar o excesso de casos.

### 6. E se parte da escola já estivesse fora do grupo suscetível?

> Varie o número inicial de removidos de 0 a 300, de cinco em cinco. Reajuste as taxas e compare o erro diário com o total estimado.

Entre os [61 cenários](figuras/sensibilidade.png), o mais próximo do total histórico começou com 250 removidos e estimou 511 casos. Nesse cenário, só 513 alunos poderiam adoecer. O erro diário subiu de 16,6 para 27,0 alunos. A proximidade com 512, por si só, não demonstra que 250 alunos tinham imunidade.

### 7. O melhor ajuste também prevê a queda?

> Use só os nove primeiros dias para escolher o cenário de menor erro. Mantenha as taxas fixas e avalie os cinco dias seguintes.

O [teste temporal](figuras/teste_temporal.png) mudou a classificação. O cenário com 160 removidos teve o menor erro nos primeiros nove dias. Nos cinco dias seguintes, seu erro foi de 38,0 alunos, contra 21,3 na referência. Em 4 de fevereiro, a escola registrou quatro acamados. Os dois cenários ainda estimavam cerca de 43 e 27, respectivamente.

### 8. Qual conclusão os resultados sustentam?

> Escreva um artigo de duas a seis páginas. Mostre por que o pico, o total de casos e a previsão da queda exigem avaliações separadas.

O [artigo](artigo/artigo.pdf) retoma a diferença observada no dia do pico. Se o modelo supõe que cada aluno passa menos tempo doente, mais alunos precisam passar por esse estado para sustentar a mesma curva. Registros de novas entradas na enfermaria e da duração do repouso ajudariam a verificar essa hipótese.

As [instruções de execução](README.md#como-reproduzir) permitem refazer os [122 ajustes](resultados/ajustes.csv) e conferir os oito testes do projeto.
