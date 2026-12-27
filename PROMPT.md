# Roteiro retrospectivo de reprodução em oito prompts

1. Escolho a influenza para esta análise. Quero estudar o surto de 1978 em um internato inglês. Localize o relato original e a série diária de alunos acamados.

2. Quero entender o que a escola registrou. Mostre, com um exemplo, a diferença entre alunos acamados por dia, alunos-dia e total de alunos que adoeceram.

3. Vou usar o modelo SIR. Implemente as equações em Python com 760 suscetíveis, três infectados e nenhum removido no início. Calcule a prevalência e o total acumulado.

4. Quero saber se o modelo reproduz o pico do surto. Ajuste as taxas de transmissão e remoção às 14 contagens diárias e reserve o total histórico para comparação.

5. Preciso verificar se o erro vem do método numérico. Reduza o passo do Runge–Kutta à metade, compare a solução com o DOP853 e confira a conservação da população.

6. Quero avaliar o efeito da condição inicial. Varie o número de removidos de 0 a 300 em passos de cinco, reestime as taxas e compare o erro diário e o tamanho final do surto.

7. Vou reservar os cinco últimos dias para teste. Escolha o cenário de menor erro nos nove primeiros dias e compare suas previsões com as do cenário sem removidos iniciais.

8. Quero apresentar os resultados em um artigo científico de duas a seis páginas. Explique por que o modelo acerta a data do pico e superestima o total de casos. Inclua as equações, as figuras, as limitações, as referências e o link do repositório.
