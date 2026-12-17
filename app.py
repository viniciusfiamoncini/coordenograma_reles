import io
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import streamlit as st

st.set_page_config(page_title="Estudo de Seletividade 50/51", layout="wide")

# Tabelas de Curvas Tempo-Corrente Cooper Power Systems / Eaton (Form 4C / Form 6 - Manual TC280001EN)
# Múltiplos M = I / Minimum Trip vs Tempo médio de resposta do controle (s) para TM = 1.0
TABELAS_KYLE = {
    "KYLE_101 (Rápida - Antiga A)": (
        [1.1, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [0.45, 0.14, 0.085, 0.052, 0.040, 0.030, 0.024, 0.020, 0.018],
    ),
    "KYLE_102 (Rápida - Antiga 1)": (
        [1.1, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [0.75, 0.24, 0.14, 0.082, 0.060, 0.042, 0.031, 0.025, 0.022],
    ),
    "KYLE_104 (Rápida - Antiga N)": (
        [1.1, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [1.30, 0.42, 0.24, 0.135, 0.095, 0.065, 0.045, 0.032, 0.026],
    ),
    "KYLE_106 (Rápida Moderada - Antiga 4)": (
        [1.1, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [2.20, 0.72, 0.40, 0.22, 0.15, 0.098, 0.065, 0.044, 0.035],
    ),
    "KYLE_113 (Temporizada - Antiga 8)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [12.5, 6.20, 3.80, 2.40, 1.25, 0.62, 0.40, 0.24, 0.14, 0.085, 0.055],
    ),
    "KYLE_114 (Temporizada - Antiga 5)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [14.0, 7.10, 4.40, 2.80, 1.45, 0.72, 0.46, 0.27, 0.155, 0.092, 0.060],
    ),
    "KYLE_115 (Temporizada - Antiga P)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [16.5, 8.30, 5.10, 3.25, 1.68, 0.82, 0.52, 0.30, 0.17, 0.098, 0.062],
    ),
    "KYLE_116 (Temporizada - Antiga D)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [19.0, 9.60, 5.90, 3.75, 1.92, 0.94, 0.59, 0.34, 0.19, 0.105, 0.065],
    ),
    "KYLE_117 (Temporizada - Antiga B)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [22.0, 11.2, 6.90, 4.30, 2.20, 1.05, 0.66, 0.37, 0.20, 0.110, 0.068],
    ),
    "KYLE_118 (Temporizada - Antiga M)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [11.0, 5.80, 3.65, 2.35, 1.25, 0.64, 0.42, 0.26, 0.165, 0.115, 0.095],
    ),
    "KYLE_119 (Temporizada - Antiga 14)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [13.5, 7.40, 4.65, 3.00, 1.52, 0.70, 0.44, 0.255, 0.155, 0.105, 0.088],
    ),
    "KYLE_120 (Temporizada - Antiga Y)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [16.0, 9.00, 5.60, 3.60, 1.75, 0.76, 0.46, 0.25, 0.145, 0.095, 0.082],
    ),
    "KYLE_131 (Temporizada - Antiga 9)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [34.0, 17.0, 10.5, 6.80, 3.40, 1.60, 0.98, 0.53, 0.27, 0.135, 0.080],
    ),
    "KYLE_132 (Temporizada - Antiga E)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [39.0, 19.5, 12.0, 7.70, 3.85, 1.80, 1.10, 0.59, 0.30, 0.148, 0.086],
    ),
    "KYLE_133 (Temporizada - Antiga C)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [44.0, 22.0, 13.5, 8.60, 4.30, 2.00, 1.22, 0.65, 0.33, 0.16, 0.092],
    ),
    "KYLE_134 (Temporizada - Antiga Z)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [36.0, 19.0, 11.5, 7.20, 3.50, 1.65, 1.05, 0.66, 0.48, 0.40, 0.38],
    ),
    "KYLE_135 (Temporizada - Antiga 2)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [50.0, 25.0, 15.2, 9.80, 4.85, 2.25, 1.36, 0.72, 0.36, 0.172, 0.098],
    ),
    "KYLE_136 (Temporizada - Antiga 6)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [56.0, 28.0, 17.0, 11.0, 5.40, 2.50, 1.50, 0.79, 0.39, 0.185, 0.104],
    ),
    "KYLE_137 (Temporizada - Antiga V)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [45.0, 23.5, 14.2, 9.00, 4.40, 2.05, 1.28, 0.78, 0.54, 0.44, 0.41],
    ),
    "KYLE_138 (Temporizada - Antiga W)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [64.0, 32.0, 19.5, 12.5, 6.00, 2.75, 1.65, 0.86, 0.42, 0.195, 0.110],
    ),
    "KYLE_139 (Temporizada - Antiga 16)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [75.0, 37.5, 22.8, 14.8, 7.10, 3.25, 1.92, 0.99, 0.48, 0.215, 0.120],
    ),
    "KYLE_140 (Temporizada - Antiga 3)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [88.0, 44.0, 26.8, 17.5, 8.40, 3.80, 2.25, 1.15, 0.55, 0.24, 0.130],
    ),
    "KYLE_141 (Temporizada - Antiga 11)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [105.0, 52.0, 31.5, 20.5, 9.80, 4.45, 2.60, 1.32, 0.62, 0.27, 0.145],
    ),
    "KYLE_142 (Temporizada - Antiga 13)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [125.0, 62.0, 37.5, 24.5, 11.6, 5.20, 3.05, 1.52, 0.70, 0.30, 0.160],
    ),
    "KYLE_151 (Temporizada - Antiga 18)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [24.0, 11.5, 6.90, 4.30, 2.05, 0.94, 0.57, 0.31, 0.155, 0.080, 0.050],
    ),
    "KYLE_152 (Temporizada - Antiga 7)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [29.0, 14.0, 8.40, 5.20, 2.50, 1.15, 0.70, 0.38, 0.19, 0.095, 0.058],
    ),
    "KYLE_161 (Coordenação Elo T)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [52.0, 24.0, 13.8, 8.20, 3.60, 1.45, 0.78, 0.35, 0.14, 0.052, 0.028],
    ),
    "KYLE_162 (Coordenação Elo K Fase)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [38.0, 17.5, 9.80, 5.80, 2.45, 0.95, 0.50, 0.22, 0.088, 0.035, 0.022],
    ),
    "KYLE_164 (Coordenação Elo J)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [45.0, 20.5, 11.5, 6.80, 2.90, 1.12, 0.58, 0.25, 0.098, 0.038, 0.024],
    ),
    "KYLE_165 (Coordenação Elo K Terra)": (
        [1.05, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0],
        [30.0, 13.8, 7.80, 4.60, 1.95, 0.75, 0.39, 0.17, 0.068, 0.028, 0.019],
    ),
    "KYLE_201 (IEC Muito Inversa)": "FORMULA_IEC_VI",
}


def calcular_curva_rele(
    correntes,
    i_pickup,
    dial=1.0,
    curva="IEC_NI",
    i_td=None,
    t_td=None,
    i_inst=None,
    t_inst=0.02,
):
    constantes = {
        "IEC_NI": (0.14, 0.02, 0.0),
        "IEC_MI": (13.5, 1.0, 0.0),
        "IEC_EI": (80.0, 2.0, 0.0),
        "IEEE_MI": (0.0515, 0.02, 0.114),
        "IEEE_VI": (19.61, 2.0, 0.491),
        "IEEE_EI": (28.2, 2.0, 0.1217),
        "KYLE_201 (IEC Muito Inversa)": (13.5, 1.0, 0.0),
    }

    eh_tabela_kyle = (
        curva in TABELAS_KYLE and TABELAS_KYLE[curva] != "FORMULA_IEC_VI"
    )

    if eh_tabela_kyle:
        m_tab, t_tab = TABELAS_KYLE[curva]
        log_m_tab = np.log10(m_tab)
        log_t_tab = np.log10(t_tab)
        m_min_tab = m_tab[0]
        m_max_tab = m_tab[-1]

    tempos = []
    for i in correntes:
        if i < i_pickup:
            tempos.append(np.nan)
            continue

        if curva == "TEMPO_DEFINIDO":
            t = dial
        elif eh_tabela_kyle:
            if i <= i_pickup * 1.03:
                tempos.append(np.nan)
                continue
            m = i / i_pickup
            m_clamp = np.clip(m, m_min_tab, m_max_tab)
            t_base = 10 ** np.interp(np.log10(m_clamp), log_m_tab, log_t_tab)
            t = dial * t_base
        else:
            if i <= i_pickup * 1.03:
                tempos.append(np.nan)
                continue
            k, alpha, c = constantes[curva]
            m = i / i_pickup
            t = dial * ((k / ((m**alpha) - 1)) + c)

        if i_td is not None and t_td is not None and i >= i_td:
            t = min(t, t_td)

        if i_inst is not None and i >= i_inst:
            t = min(t, t_inst)

        tempos.append(t)
    return np.array(tempos)


def analisar_seletividade(
    rele_retaguarda, rele_principal, icc_max, itc_min_s=0.30, apenas_temporizada=True
):
    correntes = np.logspace(0, 5, 5000)

    limite_corrente = icc_max
    if apenas_temporizada:
        insts = []
        if rele_retaguarda.get("inst"):
            insts.append(rele_retaguarda["inst"])
        if rele_principal.get("inst"):
            insts.append(rele_principal["inst"])
        if insts:
            limite_corrente = min(icc_max, min(insts) * 0.999)

    t_ret = calcular_curva_rele(
        correntes,
        i_pickup=rele_retaguarda["pickup"],
        dial=rele_retaguarda["dial"],
        curva=rele_retaguarda["curva"],
        i_td=rele_retaguarda.get("i_td"),
        t_td=rele_retaguarda.get("t_td"),
        i_inst=rele_retaguarda.get("inst"),
        t_inst=rele_retaguarda.get("t_inst", 0.02),
    )
    t_pri = calcular_curva_rele(
        correntes,
        i_pickup=rele_principal["pickup"],
        dial=rele_principal["dial"],
        curva=rele_principal["curva"],
        i_td=rele_principal.get("i_td"),
        t_td=rele_principal.get("t_td"),
        i_inst=rele_principal.get("inst"),
        t_inst=rele_principal.get("t_inst", 0.02),
    )

    mask_curva_limite = (~np.isnan(t_ret)) & (correntes <= limite_corrente)
    i_limite = correntes[mask_curva_limite]
    t_limite = t_ret[mask_curva_limite] - itc_min_s
    t_limite = np.where(t_limite > 0.001, t_limite, np.nan)
    curva_margem = (i_limite, t_limite)

    mask = (~np.isnan(t_ret)) & (~np.isnan(t_pri)) & (correntes <= limite_corrente)

    if not np.any(mask):
        return {
            "status": "sem_sobreposicao",
            "mensagem": "As duas curvas temporizadas (51) não se sobrepõem antes da atuação instantânea (50).",
            "curva_margem": curva_margem,
            "pontos_violacao": None,
            "limite_corrente": limite_corrente,
        }

    i_val = correntes[mask]
    t_pri_val = t_pri[mask]
    diff_t = t_ret[mask] - t_pri_val

    idx_min = np.argmin(diff_t)
    min_diff = diff_t[idx_min]
    i_pior_caso = i_val[idx_min]

    mask_viol = diff_t < itc_min_s
    violacoes_i = i_val[mask_viol]
    violacoes_t_pri = t_pri_val[mask_viol]

    if len(violacoes_i) == 0:
        return {
            "status": "aprovado",
            "min_diff_ms": min_diff * 1000,
            "i_pior_caso": i_pior_caso,
            "curva_margem": curva_margem,
            "pontos_violacao": None,
            "limite_corrente": limite_corrente,
        }
    else:
        return {
            "status": "reprovado",
            "min_diff_ms": min_diff * 1000,
            "i_pior_caso": i_pior_caso,
            "faixa_violacao": (violacoes_i[0], violacoes_i[-1]),
            "curva_margem": curva_margem,
            "pontos_violacao": (violacoes_i, violacoes_t_pri),
            "limite_corrente": limite_corrente,
        }


def gerar_figura_coordenograma(
    reles,
    curto_circuito,
    i_nominal=None,
    pontos_ansi=None,
    inrush=None,
    tensao_kv=23.1,
    curva_margem=None,
    pontos_violacao=None,
    itc_min_ms=300,
):
    fig, ax = plt.subplots(figsize=(10, 12))
    correntes = np.logspace(0, 5, 3000)

    for rele in reles:
        tempos = calcular_curva_rele(
            correntes,
            i_pickup=rele["pickup"],
            dial=rele["dial"],
            curva=rele["curva"],
            i_td=rele.get("i_td"),
            t_td=rele.get("t_td"),
            i_inst=rele.get("inst"),
            t_inst=rele.get("t_inst", 0.02),
        )
        nome_curva_curto = rele["curva"].split(" ")[0]
        param_dial = "TM" if rele.get("tipo") == "Religador" else "TMS"

        if rele["curva"] == "TEMPO_DEFINIDO":
            label = f"{rele['nome']} (Tempo Definido | I>={rele['pickup']}A @ {rele['dial']}s"
        else:
            label = f"{rele['nome']} ({nome_curva_curto} | Ip={rele['pickup']}A | {param_dial}={rele['dial']}"

        if rele.get("i_td"):
            label += f" | Itd={rele['i_td']}A @ {rele['t_td']}s"
        if rele.get("inst"):
            label += f" | I>={rele['inst']}A)"
        else:
            label += ")"

        ax.loglog(
            correntes,
            tempos,
            label=label,
            color=rele.get("cor", "blue"),
            linewidth=2.2,
        )

    if curva_margem is not None:
        i_m, t_m = curva_margem
        ax.loglog(
            i_m,
            t_m,
            color="crimson",
            linestyle="--",
            linewidth=1.6,
            alpha=0.85,
            label=f"Limite de Coordenação (Retaguarda - {itc_min_ms:.0f} ms)",
        )

    if pontos_violacao is not None:
        i_v, t_v = pontos_violacao
        ax.loglog(
            i_v,
            t_v,
            color="red",
            linewidth=4.5,
            alpha=0.65,
            zorder=4,
            label=f"Trecho Não Seletivo (< {itc_min_ms:.0f} ms)",
        )

    if i_nominal and i_nominal > 0:
        ax.axvline(
            i_nominal,
            color="forestgreen",
            linestyle=":",
            linewidth=2.0,
            label=f"Corrente Nominal - In ({i_nominal} A)",
        )

    if curto_circuito.get("icc_min") and curto_circuito["icc_min"] > 0:
        ax.axvline(
            curto_circuito["icc_min"],
            color="gray",
            linestyle="--",
            linewidth=1.5,
            label=f"Icc Mínimo ({curto_circuito['icc_min']} A)",
        )

    if curto_circuito.get("icc_max") and curto_circuito["icc_max"] > 0:
        ax.axvline(
            curto_circuito["icc_max"],
            color="black",
            linestyle="-.",
            linewidth=1.5,
            label=f"Icc Máximo ({curto_circuito['icc_max']} A)",
        )

    if pontos_ansi:
        i_ansi = [p[0] for p in pontos_ansi]
        t_ansi = [p[1] for p in pontos_ansi]
        ax.scatter(
            i_ansi,
            t_ansi,
            color="red",
            marker="X",
            s=100,
            zorder=5,
            label="Pontos ANSI (Suportabilidade Trafo)",
        )
        for i, t in pontos_ansi:
            ax.annotate(
                f"ANSI\n({i}A, {t}s)",
                (i, t),
                textcoords="offset points",
                xytext=(8, 5),
                fontsize=8,
                color="red",
                fontweight="bold",
            )

    if inrush and inrush["corrente"] > 0:
        ax.scatter(
            [inrush["corrente"]],
            [inrush["tempo"]],
            color="darkorange",
            marker="^",
            s=120,
            zorder=5,
            label=f"Inrush Trafo ({inrush['corrente']} A @ {inrush['tempo']} s)",
        )

    ax.set_xlim(10, 20000)
    ax.set_ylim(0.01, 100)
    ax.grid(True, which="major", color="#666666", linestyle="-", linewidth=0.7)
    ax.grid(True, which="minor", color="#CCCCCC", linestyle=":", linewidth=0.5)

    for axis in [ax.xaxis, ax.yaxis]:
        axis.set_major_formatter(ticker.FuncFormatter(lambda y, _: f"{y:g}"))

    ax.set_title(
        f"Estudo de Coordenação e Seletividade - Tensão Base: {tensao_kv} kV",
        fontsize=13,
        fontweight="bold",
        pad=15,
    )
    ax.set_xlabel("Corrente Primária (A)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Tempo de Atuação (s)", fontsize=11, fontweight="bold")
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(0, -0.1),
        fontsize=9,
        framealpha=0.95,
        shadow=True,
    )
    plt.tight_layout()
    return fig


# --- INTERFACE WEB ---
st.title("⚡ Gerador de Coordenogramas (50/51)")

with st.sidebar:
    st.header("1. Parâmetros do Sistema")
    tensao_kv = st.number_input("Tensão Base (kV)", value=23.1, step=0.1)
    i_nominal = st.number_input("Corrente Nominal - In (A)", value=54.33, step=1.0)
    icc_min = st.number_input("Curto-Circuito Mínimo (A)", value=320.0, step=10.0)
    icc_max = st.number_input("Curto-Circuito Máximo (A)", value=4900.0, step=50.0)

    st.header("2. Transformador (Opcional)")
    usar_ansi = st.checkbox("Incluir Ponto ANSI", value=True)
    i_ansi = st.number_input("Corrente ANSI (A)", value=187.45) if usar_ansi else 0
    t_ansi = st.number_input("Tempo ANSI (s)", value=2.0) if usar_ansi else 0

    usar_inrush = st.checkbox("Incluir Ponto de Inrush", value=True)
    i_inrush = st.number_input("Corrente Inrush (A)", value=545.0) if usar_inrush else 0
    t_inrush = st.number_input("Tempo Inrush (s)", value=0.1) if usar_inrush else 0

st.subheader("3. Configuração dos Equipamentos de Proteção")
qtd_reles = st.number_input(
    "Quantidade de equipamentos no estudo", min_value=1, max_value=6, value=2
)

reles_config = []
cores_padrao = ["red", "royalblue", "darkviolet", "teal", "brown", "black"]

curvas_rele = [
    "IEC_NI",
    "IEC_MI",
    "IEC_EI",
    "IEEE_MI",
    "IEEE_VI",
    "IEEE_EI",
    "TEMPO_DEFINIDO",
]

curvas_religador = list(TABELAS_KYLE.keys()) + ["TEMPO_DEFINIDO"]

cols = st.columns(int(qtd_reles))
for idx, col in enumerate(cols):
    with col:
        st.markdown(f"**Equipamento {idx + 1}**")
        tipo_equip = st.radio(
            "Tipo de Equipamento",
            ["Relé", "Religador"],
            horizontal=True,
            key=f"tipo_{idx}",
        )

        nome_padrao = (
            f"Religador {idx + 1} - Fase"
            if tipo_equip == "Religador"
            else f"Relé {idx + 1} - Fase (50/51)"
        )
        nome = st.text_input("Identificação", value=nome_padrao, key=f"nome_{idx}")

        if tipo_equip == "Relé":
            curva = st.selectbox(
                "Curva do Relé", curvas_rele, index=2, key=f"curva_rele_{idx}"
            )
            label_dial = "Tempo Definido (s)" if curva == "TEMPO_DEFINIDO" else "Dial (TMS)"
            dial_padrao = 0.25 if idx == 0 else 0.20
        else:
            curva = st.selectbox(
                "Curva Kyle (Religador)",
                curvas_religador,
                index=11,  # KYLE_120 por padrão
                key=f"curva_relig_{idx}",
            )
            label_dial = "Tempo Definido (s)" if curva == "TEMPO_DEFINIDO" else "Multiplicador de Tempo (TM)"
            dial_padrao = 1.00

        pickup = st.number_input(
            "Pickup / Minimum Trip (A)",
            value=200.0 if tipo_equip == "Religador" else (650.0 if idx == 0 else 70.0),
            key=f"ip_{idx}",
        )
        dial = st.number_input(
            label_dial,
            value=dial_padrao,
            step=0.05,
            key=f"dial_{idx}",
        )

        usar_td = st.checkbox("Estágio Tempo Definido", key=f"utd_{idx}")
        i_td = st.number_input("I_td (A)", value=1500.0, key=f"itd_{idx}") if usar_td else None
        t_td = st.number_input("T_td (s)", value=0.30, key=f"ttd_{idx}") if usar_td else None

        usar_inst = st.checkbox(
            "Unidade Instantânea / High Current Trip (50)",
            value=True,
            key=f"uinst_{idx}",
        )
        inst = (
            st.number_input("I_inst (A)", value=1850.0 if idx == 0 else 800.0, key=f"inst_{idx}")
            if usar_inst
            else None
        )
        t_inst = st.number_input("T_inst (s)", value=0.01, key=f"tinst_{idx}") if usar_inst else 0.02
        cor = st.selectbox(
            "Cor",
            cores_padrao,
            index=idx % len(cores_padrao),
            key=f"cor_{idx}",
        )

        reles_config.append({
            "tipo": tipo_equip,
            "nome": nome,
            "pickup": pickup,
            "dial": dial,
            "curva": curva,
            "i_td": i_td,
            "t_td": t_td,
            "inst": inst,
            "t_inst": t_inst,
            "cor": cor,
        })

# --- SEÇÃO 4: VALIDAÇÃO DE SELETIVIDADE ---
curva_margem_grafico = None
pontos_violacao_grafico = None
itc_ms = 300

if len(reles_config) >= 2:
    st.divider()
    st.subheader("4. Validação de Seletividade (Margem Mínima de Tempo)")

    c1, c2, c3, c4, c5 = st.columns([1.2, 2, 2, 1.3, 1.5])
    with c1:
        validar = st.checkbox("Ativar validação ITC", value=True)
    with c2:
        nomes_eq = [f"{i+1} - {r['nome']}" for i, r in enumerate(reles_config)]
        idx_ret = st.selectbox(
            "Proteção Retaguarda (Concessionária)",
            range(len(nomes_eq)),
            format_func=lambda x: nomes_eq[x],
            index=0,
        )
    with c3:
        idx_pri = st.selectbox(
            "Proteção Principal (Cliente)",
            range(len(nomes_eq)),
            format_func=lambda x: nomes_eq[x],
            index=1,
        )
    with c4:
        itc_ms = st.number_input(
            "Margem (ms)", min_value=50, max_value=1000, value=300, step=50
        )
    with c5:
        apenas_temporizada = st.checkbox(
            "Apenas curva 51 (Temp.)",
            value=True,
            help="Valida os 300 ms somente enquanto ambos os equipamentos operam na curva temporizada (51), parando antes do primeiro disparo instantâneo (50).",
        )

    if validar:
        if idx_ret == idx_pri:
            st.warning("Selecione dois equipamentos diferentes para comparar a seletividade.")
        else:
            res = analisar_seletividade(
                reles_config[idx_ret],
                reles_config[idx_pri],
                icc_max=icc_max,
                itc_min_s=itc_ms / 1000.0,
                apenas_temporizada=apenas_temporizada,
            )
            curva_margem_grafico = res.get("curva_margem")
            pontos_violacao_grafico = res.get("pontos_violacao")

            if res["status"] == "aprovado":
                st.success(
                    f"✅ **SELETIVIDADE APROVADA (Margem ≥ {itc_ms} ms até {res['limite_corrente']:.0f} A):** Menor intervalo encontrado foi de **{res['min_diff_ms']:.1f} ms** na corrente de **{res['i_pior_caso']:.1f} A**."
                )
            elif res["status"] == "reprovado":
                faixa = res["faixa_violacao"]
                st.error(
                    f"❌ **FALHA DE SELETIVIDADE (Margem < {itc_ms} ms):** A curva principal cruza o limite de {itc_ms} ms entre **{faixa[0]:.1f} A** e **{faixa[1]:.1f} A**. Pior margem: **{res['min_diff_ms']:.1f} ms** em **{res['i_pior_caso']:.1f} A**."
                )
            else:
                st.info(res["mensagem"])

# Gerar e exibir o gráfico
fig = gerar_figura_coordenograma(
    reles=reles_config,
    curto_circuito={"icc_min": icc_min, "icc_max": icc_max},
    i_nominal=i_nominal,
    pontos_ansi=[(i_ansi, t_ansi)] if usar_ansi else None,
    inrush={"corrente": i_inrush, "tempo": t_inrush} if usar_inrush else None,
    tensao_kv=tensao_kv,
    curva_margem=curva_margem_grafico,
    pontos_violacao=pontos_violacao_grafico,
    itc_min_ms=itc_ms,
)

st.pyplot(fig)

# Botão de download em alta resolução
buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=300, bbox_inches="tight")
st.download_button(
    label="📥 Baixar Coordenograma (PNG Alta Resolução)",
    data=buf.getvalue(),
    file_name="coordenograma_seletividade.png",
    mime="image/png",
)

# Detalhe importante sobre a instantânea (50) nessa validação
#Note que, na prática das concessionárias (como a RGE/CPFL), 
#quando o curto-circuito ultrapassa o ajuste instantâneo (50) de ambos os relés, 
#ambos atuam no tempo mínimo (ex: 10 ms a 50 ms) e perdem seletividade apenas 
#no instante do curto franco — o que muitas vezes é tolerado acima de um 
#determinado valor de corrente se a concessionária não exigir seletividade no instantâneo.
#Por isso, deixei o botão **"Ativar validação ITC"** para você ligar ou 
#desligar a faixa vermelha antes de baixar o PNG final para o relatório.
