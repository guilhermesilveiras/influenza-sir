"""Figuras vetoriais para o artigo e versões PNG para leitura no GitHub."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AZUL = "#12668D"
LARANJA = "#B84A16"
TINTA = "#172B40"
CINZA = "#52667A"


def eixo(ax):
    for lado in ("left", "top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color("#A0B1C0")
    ax.tick_params(length=0, pad=5, colors=CINZA)
    ax.grid(axis="y", color="#DBE4EB", linewidth=0.7)
    ax.set_axisbelow(True)


def salvar(fig, pasta, nome):
    fig.savefig(pasta / (nome + ".pdf"), metadata={"CreationDate": None})
    fig.savefig(pasta / (nome + ".png"), dpi=210)
    plt.close(fig)


def curva(ax, ajuste, y, cor, estilo, legenda):
    t, _, i, _ = ajuste.curva(int(y[0]), len(y)-1).T
    ax.plot(t, i, linestyle=estilo, lw=2.1, color=cor, label=legenda)


def observacoes(ax, datas, y, indices):
    ax.scatter(range(len(y)), y, s=37, facecolor=TINTA, edgecolor="white",
               linewidth=0.9, zorder=5, label="Observado")
    ax.set_xticks(indices, [datas[k].strftime("%d/%m") for k in indices])
    ax.set_ylabel("Alunos acamados", labelpad=9)
    eixo(ax)


def desenhar(datas, y, completo, parcial, casos, total, pasta):
    pasta.mkdir(exist_ok=True)
    mpl.rcParams.update({"font.size": 9, "axes.labelcolor": TINTA, "text.color": TINTA,
                         "legend.frameon": False, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(7.1, 2.63))
    fig.subplots_adjust(left=0.098, right=0.97, top=0.84, bottom=0.135)
    obs = casos["referencia"]
    perto = casos["proximo_ao_total"]
    observacoes(ax, datas, y, [0, 2, 4, 5, 7, 9, 11, 13])
    curva(ax, obs, y, AZUL, "-", "SIR de referência (m = 0)")
    curva(ax, perto, y, LARANJA, "--", f"SIR com m = {perto.removidos_iniciais}")
    ax.set(xlim=(-0.25, 13.25), ylim=(-5, 335), yticks=[0, 75, 150, 225, 300])
    ax.legend(loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.996), handlelength=2.8)
    k = int(np.argmax(y))
    ax.annotate(f"{y[k]} alunos", xy=(k, y[k]), xytext=(k+1.35, 303),
                color=TINTA, weight="bold", va="center",
                arrowprops=dict(arrowstyle="-", color=CINZA, shrinkB=5))
    salvar(fig, pasta, "curva")

    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 2.57))
    fig.subplots_adjust(left=0.065, right=0.972, top=0.84, bottom=0.225, wspace=0.22)
    ms = [r.removidos_iniciais for r in completo]
    for ax, titulo, campo, cor, limites, ticks in [
        (a, "a   Erro diário (RMSE, alunos)", "rmse_ajuste", AZUL, (14, 33), [15, 20, 25, 30]),
        (b, "b   Total estimado de alunos", "total_modelo", LARANJA,
         (425, 782), [450, 550, 650, 750])
    ]:
        eixo(ax)
        ax.set_title(titulo, loc="left", fontweight="bold", fontsize=10, pad=8)
        ax.plot(ms, [getattr(r, campo) for r in completo], color=cor, lw=1.9)
        ax.set(xlim=(-5, 305), xticks=range(0, 301, 50), ylim=limites, yticks=ticks)
        ax.set_xlabel("Removidos iniciais (m)", labelpad=6)
        ax.axvline(perto.removidos_iniciais, ls=":", lw=1, color=CINZA)
        for ajuste in (obs, perto):
            x, v = ajuste.removidos_iniciais, getattr(ajuste, campo)
            ax.scatter([x], [v], color=cor, s=40, edgecolor="white", zorder=4)
            if ax == a:
                desloc = (6, 9) if x == 0 else (-6, 7)
            else:
                desloc = (6, -28) if x == 0 else (0, 22)
            ax.annotate(f"{v:.1f}".replace(".", ","), (x, v), xytext=desloc,
                        textcoords="offset points", color=cor, weight="bold",
                        ha="left" if x == 0 else ("center" if ax == b else "right"))
    b.axhline(total, ls="--", color=TINTA, lw=1.1)
    b.text(12, total-15, f"{total} registrados", va="top", color=TINTA)
    salvar(fig, pasta, "sensibilidade")

    treino = casos["menor_erro_treino"]
    corte = treino.dias_ajuste
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 2.65), width_ratios=[1.2, 1])
    fig.subplots_adjust(left=0.09, right=0.973, top=0.82, bottom=0.18, wspace=0.25)
    observacoes(a, datas, y, [corte-1, *range(corte, len(y))])
    a.set_title("a   Queda após o ajuste", loc="left", fontsize=10, weight="bold")
    a.set(xlim=(corte-1.2, len(y)-0.8), ylim=(-3, 210), yticks=range(0, 201, 50))
    a.axvspan(corte-0.5, len(y), color="#EFF4F8", zorder=-2)
    curva(a, parcial[0], y, AZUL, "-", "m = 0")
    curva(a, treino, y, LARANJA, "--", f"m = {treino.removidos_iniciais}")
    a.legend(loc="upper right", fontsize=8.5, handlelength=2.6)
    eixo(b)
    b.set_title("b   RMSE por período (alunos)", loc="left", fontsize=10, weight="bold")
    for z, (nome, campo) in enumerate([("Ajuste", "rmse_ajuste"), ("Teste", "rmse_teste")]):
        for r, dx, cor in [(parcial[0], -0.17, AZUL), (treino, 0.17, LARANJA)]:
            v = getattr(r, campo)
            b.bar(z+dx, v, width=0.295, color=cor)
            b.text(z+dx, v+1.2, f"{v:.1f}".replace(".", ","), ha="center", weight="bold",
                   fontsize=9, color=cor)
    b.set(xticks=[0, 1], xticklabels=["Ajuste (9 dias)", "Teste (5 dias)"],
          ylim=(0, 46), yticks=range(0, 41, 10), xlim=(-0.55, 1.55))
    salvar(fig, pasta, "teste_temporal")
