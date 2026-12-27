"""Dinâmica SIR e ajuste a uma série de prevalência. Tempo em dias."""

from dataclasses import dataclass
from math import expm1, isfinite

import numpy as np
from scipy.optimize import brentq, least_squares


@dataclass(frozen=True)
class Inicio:
    n: int
    i: int
    removidos: int = 0

    def __post_init__(self):
        if not (0 < self.i <= self.n and 0 <= self.removidos <= self.n - self.i):
            raise ValueError("Verifique a população, os infectados e os removidos iniciais.")

    @property
    def s(self):
        return self.n - self.i - self.removidos


def taxas(s, i, beta, gama, n):
    """Derivadas de S e I. A terceira equação decorre de R = N - S - I."""
    fluxo = beta * s * i / n
    return -fluxo, fluxo - gama * i


def simular(inicio, beta, gama, dias, passos=20):
    """Runge-Kutta de quarta ordem. Colunas: tempo, S, I, R, incluindo t=0."""
    if not all(isfinite(x) and x >= 0 for x in (beta, gama)):
        raise ValueError("As taxas devem ser finitas e não negativas.")
    if dias < 0 or passos < 1:
        raise ValueError("Duração ou número de passos inválido.")
    h = 1.0 / passos
    s, i, n = inicio.s, inicio.i, inicio.n
    serie = np.empty((dias * passos + 1, 4))
    serie[0] = (0, s, i, inicio.removidos)
    for k in range(1, len(serie)):
        a, b = taxas(s, i, beta, gama, n)
        c, d = taxas(s + h*a/2, i + h*b/2, beta, gama, n)
        e, f = taxas(s + h*c/2, i + h*d/2, beta, gama, n)
        g, j = taxas(s + h*e, i + h*f, beta, gama, n)
        s += h * (a + 2*c + 2*e + g) / 6
        i += h * (b + 2*d + 2*f + j) / 6
        serie[k] = (k*h, s, i, n - s - i)
    if not np.isfinite(serie).all() or np.min(serie[:, 1:]) < -1e-7:
        raise ArithmeticError("Integração instável. Aumente o número de passos por dia.")
    return serie


def tamanho_final(inicio, beta, gama):
    """Inclui os casos iniciais e exclui quem já estava em R no tempo zero."""
    if not (isfinite(beta) and isfinite(gama) and beta >= 0 and gama > 0):
        raise ValueError("Use beta finito não negativo e gama finito positivo.")

    def equacao(total):
        # expm1(x) calcula exp(x) - 1 com precisão mesmo para x próximo de zero.
        return total - inicio.i + inicio.s * expm1(-beta * total / (gama * inicio.n))

    return brentq(equacao, inicio.i, inicio.i + inicio.s)


def rmse(erro):
    return float(np.sqrt(np.mean(np.square(erro))))


def ajustar(inicio, observados, passos=20):
    """Estima beta e gama sem acesso ao total histórico nem às datas futuras."""
    y = np.asarray(observados, dtype=float)
    if (y.ndim != 1 or len(y) < 3 or not np.isfinite(y).all()
            or y.min() < 0 or y.max() > inicio.n or y[0] != inicio.i):
        raise ValueError("A série deve começar em I(0) e conter contagens válidas.")

    def residuos(parametros):
        beta, gama = map(float, parametros)
        serie = simular(inicio, beta, gama, len(y) - 1, passos)
        return serie[::passos, 2] - y

    tentativas = [
        least_squares(residuos, chute, bounds=([0.001, 0.001], [6, 3]))
        for chute in ((1.0, 0.5), (2.5, 0.25), (4.0, 1.0))
    ]
    if not all(r.success for r in tentativas):
        raise RuntimeError("O ajuste não convergiu em todas as inicializações.")
    melhor = min(tentativas, key=lambda r: r.cost)
    beta, gama = map(float, melhor.x)
    return beta, gama, rmse(melhor.fun)
