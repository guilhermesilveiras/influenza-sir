"""Figuras vetoriais do artigo e cópias em PNG para o repositório."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Em instalações sem Times New Roman, usa uma das famílias serifadas disponíveis.
ESTILO = {
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 10.5,
    "axes.labelsize": 11,
    "axes.linewidth": 0.65,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "legend.frameon": False,
    "legend.fontsize": 10,
    "legend.handlelength": 2.5,
    "legend.handletextpad": 0.55,
    "lines.linewidth": 1.4,
    "pdf.fonttype": 42,
}
PRETO = "0.05"
CINZA = "0.35"
TRACEJADO = (0, (5, 2.5))


def salvar(fig, pasta, nome):
    fig.savefig(pasta / (nome + ".pdf"), metadata={"CreationDate": None})
    fig.savefig(pasta / (nome + ".png"), dpi=220)
    plt.close(fig)


def serie_diaria(ax, datas, y, ajustes, indices):
    """Ajustes em tempo contínuo e observações discretas na mesma escala."""
    ax.scatter(range(len(y)), y, s=25, facecolor="black", edgecolor="white",
               linewidth=0.65, zorder=4, label="Observações")
    for ajuste, cor, estilo in zip(ajustes, [PRETO, CINZA], ["-", TRACEJADO]):
        t, _, i, _ = ajuste.curva(int(y[0]), len(y) - 1).T
        ax.plot(t, i, color=cor, linestyle=estilo, label=f"m = {ajuste.removidos_iniciais}")
    ax.set_xticks(indices, [datas[k].strftime("%d/%m") for k in indices])
    ax.set_ylabel("Alunos acamados")
    ax.set_xlim(indices[0] - 0.18, len(y) - 0.82)


def painel(ax, letra):
    ax.text(0, 1.045, f"({letra})", transform=ax.transAxes,
            ha="left", va="bottom", fontsize=11, fontweight="bold")


@mpl.rc_context(ESTILO)
def desenhar(datas, y, completo, parcial, casos, total, pasta):
    pasta.mkdir(exist_ok=True)
    referencia = casos["referencia"]
    proximo = casos["proximo_ao_total"]

    fig, ax = plt.subplots(figsize=(6.45, 2.45))
    fig.subplots_adjust(left=0.108, right=0.97, top=0.95, bottom=0.16)
    serie_diaria(ax, datas, y, [referencia, proximo], [0, 2, 4, 5, 7, 9, 11, 13])
    ax.set(ylim=(0, 325), yticks=range(0, 301, 50))
    ax.legend(loc="upper right", borderaxespad=0.1)
    salvar(fig, pasta, "curva")

    # As duas respostas são medidas na mesma grade de condições iniciais.
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.45, 2.42))
    fig.subplots_adjust(left=0.092, right=0.968, top=0.855, bottom=0.25, wspace=0.36)
    ms = [r.removidos_iniciais for r in completo]
    for ax, letra, campo, rotulo, limites, ticks in [
        (a, "a", "rmse_ajuste", "RMSE (alunos)", (14, 33), [15, 20, 25, 30]),
        (b, "b", "total_modelo", "Tamanho final (alunos)", (425, 782), [450, 550, 650, 750])
    ]:
        painel(ax, letra)
        ax.plot(ms, [getattr(r, campo) for r in completo], color=PRETO)
        ax.set(xlim=(-6, 306), xticks=range(0, 301, 100), ylim=limites,
               yticks=ticks, ylabel=rotulo, xlabel="Removidos iniciais (m)")
        ax.axvline(proximo.removidos_iniciais, color=CINZA, linestyle=":", lw=0.9)
        for ajuste in (referencia, proximo):
            ax.plot(ajuste.removidos_iniciais, getattr(ajuste, campo), "o",
                    color="black", markersize=4.4, zorder=4)
    b.axhline(total, ls=TRACEJADO, color=CINZA, lw=1)
    b.text(15, total - 16, f"{total} casos", va="top", fontsize=10)
    salvar(fig, pasta, "sensibilidade")

    treino = casos["menor_erro_treino"]
    corte = treino.dias_ajuste
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.45, 2.46), width_ratios=[1.22, 1])
    fig.subplots_adjust(left=0.099, right=0.965, top=0.855, bottom=0.24, wspace=0.32)
    painel(a, "a")
    painel(b, "b")
    serie_diaria(a, datas, y, [parcial[0], treino], list(range(corte - 1, len(y))))
    a.set(ylim=(0, 210), yticks=range(0, 201, 50), xlabel="Data em 1978")
    a.axvline(corte - 0.5, color=CINZA, linestyle=":", lw=0.9)
    a.legend(loc="upper right", fontsize=9, borderaxespad=0)
    m_treino = [r.removidos_iniciais for r in parcial]
    for campo, nome, estilo, cor in [("rmse_ajuste", "Ajuste", TRACEJADO, CINZA),
                                     ("rmse_teste", "Teste", "-", PRETO)]:
        b.plot(m_treino, [getattr(r, campo) for r in parcial],
               color=cor, ls=estilo, label=nome)
        b.plot(treino.removidos_iniciais, getattr(treino, campo),
               "o", color=cor, markersize=4)
    b.set(xlim=(0, 300), ylim=(0, 72), xticks=range(0, 301, 100),
          yticks=[0, 20, 40, 60], ylabel="RMSE (alunos)", xlabel="Removidos iniciais (m)")
    b.legend(loc="upper left", fontsize=9, borderaxespad=0)
    salvar(fig, pasta, "teste_temporal")
