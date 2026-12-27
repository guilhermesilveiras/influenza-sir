# Influenza em um internato inglês em 1978

**Guilherme Salgueiro Silveira**<br>
Universidade Federal Rural de Pernambuco, 2026.2<br>
06280 — Modelagem Matemática e Computacional Aplicada à Epidemiologia, T01

[**Ler o artigo em PDF**](artigo/artigo.pdf) · [Fonte LaTeX](artigo/artigo.tex) · [Prompt e uso de IA](PROMPT.md) · [Dados e fontes](dados/README.md)

**Quantos alunos adoeceram durante o surto?** O internato registrou 298 alunos acamados no dia do pico e 512 que adoeceram ao longo do surto. Somar as contagens diárias dá 1.559 alunos-dia, pois uma mesma pessoa pode ocupar um leito em vários dias. Este projeto testa se um modelo SIR ajustado às contagens diárias consegue recuperar o total de pessoas afetadas.

![Contagens diárias de alunos acamados e duas curvas SIR. O pico observado foi de 298 alunos em 27 de janeiro.](figuras/curva.png)

## O que o modelo mostrou

O ajuste com menor erro diário acertou a data do pico e **estimou 744 casos, cerca de 232 a mais que os 512 registrados**. A comparação expõe o limite de tratar o número de pessoas acamadas como uma medida direta do número de infectados.

| Critério de escolha após o ajuste aos 14 dias | Removidos iniciais | Pico diário | Total estimado | RMSE diário |
|---|---:|---:|---:|---:|
| Menor erro nas contagens diárias | 0 | 289,9 | 744,4 | 16,64 |
| Menor diferença para o total histórico | 250 | 263,0 | 511,0 | 26,97 |

O segundo cenário foi selecionado após comparar os resultados com o total conhecido. Com 250 removidos iniciais, o próprio modelo limita a 513 o número de possíveis casos. A proximidade com 512 não permite concluir que a escola tinha 250 alunos imunes.

No [teste temporal](figuras/teste_temporal.png), as taxas foram estimadas com os nove primeiros dias. O cenário com menor erro nesse período tinha 160 removidos iniciais. Nos cinco dias seguintes, seu erro subiu para 38,0 alunos, contra 21,3 no cenário de referência. O teste cobre somente esse surto e essa janela.

## Como reproduzir

O projeto foi testado com Python 3.12.6. Baixe o [ZIP](https://github.com/guilhermesilveiras/influenza-sir/archive/refs/heads/main.zip) e extraia a pasta ou clone o repositório.

```sh
git clone https://github.com/guilhermesilveiras/influenza-sir.git
cd influenza-sir
```

**Windows, no PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analise.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Linux ou macOS**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analise.py
.venv/bin/python -m unittest discover -s tests -v
```

Após instalar as dependências, a análise lê o [CSV local](dados/influenza.csv) e funciona sem internet. O comando recria os dois CSVs em `resultados/` e as três figuras em PNG e PDF em `figuras/`. Os arquivos já estão disponíveis para consulta.

| Arquivo | O que conferir |
|---|---|
| [sir.py](sir.py) | Equações, integração por Runge–Kutta de quarta ordem, mínimos quadrados e tamanho final |
| [analise.py](analise.py) | Leitura, grade de 61 condições iniciais, corte temporal e comparação com o total |
| [graficos.py](graficos.py) | Construção das figuras do artigo |
| [ajustes.csv](resultados/ajustes.csv) | 122 ajustes, combinando 61 condições iniciais e duas janelas. O erro de teste fica vazio quando os 14 dias entram no ajuste |
| [trajetorias.csv](resultados/trajetorias.csv) | Valores diários de S, I, R, resíduo (modelo menos observado) e acumulado nos quatro cenários destacados |
| [test_sir.py](tests/test_sir.py) | Oito testes, incluindo comparação com DOP853, recuperação de parâmetros sintéticos e separação temporal |

## Como funciona

O modelo considera uma população fechada de 763 alunos. O fluxo é de suscetíveis $S$ para infectados $I$ e depois para removidos $R$. Com tempo em dias e parâmetros constantes, as equações são

$$
\frac{dS}{dt}=-\beta SI/N,\qquad
\frac{dI}{dt}=\beta SI/N-\gamma I,\qquad
\frac{dR}{dt}=\gamma I.
$$

O estado inicial é $(S,I,R)=(760-m,3,m)$. A análise varia $m$ de 0 a 300 em passos de 5 e reestima $\beta$ e $\gamma$ a cada passo. A [figura de sensibilidade](figuras/sensibilidade.png) mostra o efeito no erro e no total. O valor $m$ é uma hipótese, sem atribuição a uma causa específica.

O código usa 20 passos por dia. Em cada data compara $I$ com a coluna `in_bed` da série [outbreaks](https://www.reconverse.org/outbreaks/reference/influenza_england_1978_school.html). O total acumulado até o tempo $t$ é $N-m-S(t)$. O tamanho final é o limite dessa quantidade, calculado pela equação apresentada no artigo. As taxas são ajustadas exclusivamente às contagens diárias. O [relato original de 1978](https://alun.math.ncsu.edu/wp-content/uploads/sites/2/2017/01/influenza_78.pdf) fornece os 512 adoecimentos para comparação.

Para experimentar outra condição inicial sem alterar os arquivos publicados, execute em Python na raiz do projeto, com o ambiente virtual do projeto.

```python
from analise import ler_dados, perfil

datas, acamados = ler_dados()
for ajuste in perfil(datas, acamados, corte=9, grade=[0, 80, 160]):
    print(ajuste.removidos_iniciais, ajuste.rmse_ajuste, ajuste.rmse_teste)
```

## Recompilar o artigo

O [PDF](artigo/artigo.pdf) está pronto para leitura. Para recompilar o texto com as figuras vetoriais, use uma distribuição LaTeX com suporte ao português e execute na raiz do repositório.

```sh
pdflatex -halt-on-error -output-directory=artigo artigo/artigo.tex
pdflatex -halt-on-error -output-directory=artigo artigo/artigo.tex
```

Os valores discutidos no texto e na tabela correspondem à configuração publicada. Ao mudar o experimento, atualize também esses valores no arquivo LaTeX.

O estudo segue a estrutura de um artigo da *Scientific Reports*, em português, para fins acadêmicos. A análise dialoga com a [reavaliação do surto por Avilov e colaboradores](https://doi.org/10.1098/rsif.2024.0394). O [registro do uso de IA](PROMPT.md) descreve a participação da ferramenta em todas as etapas.
