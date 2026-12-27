"""Reproduz as tabelas e figuras do artigo a partir das contagens públicas."""

import csv
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from sir import Inicio, ajustar, rmse, simular, tamanho_final

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ / "resultados"
N = 763
TOTAL_REGISTRADO = 512
CORTE = 9
GRADE = range(0, 301, 5)
PASSOS = 20


def ler_dados(arquivo=RAIZ / "dados" / "influenza.csv"):
    with arquivo.open(encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f))
    datas = [date.fromisoformat(l["date"]) for l in linhas]
    if datas != [date(1978, 1, 22) + timedelta(days=i) for i in range(14)]:
        raise ValueError("Confira a sequência de 22/01 a 04/02/1978.")
    y = np.array([int(l["in_bed"]) for l in linhas])
    return datas, y


@dataclass(frozen=True)
class Ajuste:
    dias_ajuste: int
    removidos_iniciais: int
    beta: float
    gama: float
    rmse_ajuste: float
    total_modelo: float
    pico_diario: float
    data_pico: date
    rmse_teste: float | None

    def curva(self, i0, dias, passos=PASSOS):
        inicio = Inicio(N, i0, self.removidos_iniciais)
        return simular(inicio, self.beta, self.gama, dias, passos)


def perfil(datas, y, corte, grade=GRADE):
    """Ajusta apenas o prefixo. Calcula o erro futuro com os parâmetros já fixados."""
    if not 3 <= corte <= len(y):
        raise ValueError("Corte temporal inválido.")
    resultados = []
    for m in grade:
        inicio = Inicio(N, int(y[0]), m)
        beta, gama, erro = ajustar(inicio, y[:corte], PASSOS)
        curva = simular(inicio, beta, gama, len(y) - 1, PASSOS)
        diarios = curva[::PASSOS, 2]
        teste = rmse(diarios[corte:] - y[corte:]) if corte < len(y) else None
        resultados.append(Ajuste(
            corte, m, beta, gama, erro, tamanho_final(inicio, beta, gama),
            float(max(diarios)), datas[np.argmax(diarios)], teste
        ))
    return resultados


def gravar(nome, linhas):
    with (SAIDA / nome).open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=linhas[0].keys(), lineterminator="\n")
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({k: round(v, 8) if isinstance(v, float) else v
                               for k, v in linha.items()})


def executar():
    from graficos import desenhar

    datas, y = ler_dados()
    completo = perfil(datas, y, len(y))
    parcial = perfil(datas, y, CORTE)
    # O total registrado entra somente nesta comparação posterior aos ajustes.
    proximo = min(completo, key=lambda a: abs(a.total_modelo - TOTAL_REGISTRADO))
    melhor_treino = min(parcial, key=lambda a: a.rmse_ajuste)
    casos = {"referencia": completo[0], "proximo_ao_total": proximo,
             "treino_referencia": parcial[0], "menor_erro_treino": melhor_treino}
    SAIDA.mkdir(exist_ok=True)
    gravar("ajustes.csv", [asdict(a) for a in completo + parcial])
    registros = []
    for nome, ajuste in casos.items():
        print(nome, ajuste)
        serie = ajuste.curva(int(y[0]), len(y) - 1)
        for k, (_, s, i, r) in enumerate(serie[::PASSOS]):
            registros.append(dict(
                cenario=nome, data=datas[k], etapa="ajuste" if k < ajuste.dias_ajuste else "teste",
                acamados=int(y[k]), S=s, I=i, R=r, residuo=i-y[k],
                acumulado=N-ajuste.removidos_iniciais-s
            ))
    gravar("trajetorias.csv", registros)
    desenhar(datas, y, completo, parcial, casos, TOTAL_REGISTRADO, RAIZ / "figuras")


if __name__ == "__main__":
    executar()
