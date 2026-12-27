# Origem da série

O arquivo [influenza.csv](influenza.csv) contém duas colunas do conjunto [influenza_england_1978_school](https://www.reconverse.org/outbreaks/reference/influenza_england_1978_school.html), mantido no pacote R *outbreaks*. São 14 observações diárias, de 22 de janeiro a 4 de fevereiro de 1978, no norte da Inglaterra.

| Campo | Significado |
|---|---|
| `date` | Data da observação no formato AAAA-MM-DD |
| `in_bed` | Número de alunos acamados naquele dia. Um aluno pode contribuir em vários dias. |

O [relato publicado no British Medical Journal, p. 587 (1978)](https://alun.math.ncsu.edu/wp-content/uploads/sites/2/2017/01/influenza_78.pdf) informa a população de 763 alunos e o total de 512 alunos que adoeceram e faltaram às aulas. A fonte apresenta as contagens diárias em um gráfico. A transcrição distribuída por Simon Frost em *outbreaks* usa os dados de De Vries e colaboradores (2006). Outras digitalizações podem diferir.

## Extração e conferência

- [Arquivo RData na revisão utilizada](https://github.com/reconverse/outbreaks/blob/3e0ad8fd1317a44760dfdc2d7370e178f3438f36/data/influenza_england_1978_school.RData).
- SHA-256 do RData original `395f577bb82f1d93e3a43cfbf6a23330316e80b26bba4b61e7f15fd1cca1f7b2`.
- As datas foram convertidas de dias desde 1970-01-01 para ISO 8601. A coluna de convalescentes foi descartada. Não houve imputação, suavização ou arredondamento dos registros.

Para conferir o CSV diretamente em R, execute a partir da raiz do projeto. A análise em Python usa a cópia local e dispensa R e acesso à rede.

```r
origem <- paste0(
  "https://raw.githubusercontent.com/reconverse/outbreaks/",
  "3e0ad8fd1317a44760dfdc2d7370e178f3438f36/",
  "data/influenza_england_1978_school.RData"
)
arquivo <- tempfile()
download.file(origem, arquivo, mode = "wb")
load(arquivo)
local <- read.csv("dados/influenza.csv")
stopifnot(
  identical(as.character(influenza_england_1978_school$date), local$date),
  all(influenza_england_1978_school$in_bed == local$in_bed)
)
```

O pacote *outbreaks* distribui os dados sob a [licença MIT](LICENSE-outbreaks.txt). O aviso de licença se refere ao material de origem.
