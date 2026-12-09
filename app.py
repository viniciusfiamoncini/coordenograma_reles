import io
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import streamlit as st

st.set_page_config(page_title="Estudo de Seletividade 50/51", layout="wide")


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
  }
  tempos = []
  for i in correntes:
    if i < i_pickup:
      tempos.append(np.nan)
      continue

    if curva == "TEMPO_DEFINIDO":
      t = dial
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


def gerar_figura_coordenograma(
    reles,
    curto_circuito,
    i_nominal=None,
    pontos_ansi=None,
    inrush=None,
    tensao_kv=23.1,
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
    if rele["curva"] == "TEMPO_DEFINIDO":
      label = (
          f"{rele['nome']} (Tempo Definido | I>={rele['pickup']}A @"
          f" {rele['dial']}s"
      )
    else:
      label = (
          f"{rele['nome']} ({rele['curva']} | Ip={rele['pickup']}A |"
          f" TMS={rele['dial']}"
      )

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
  icc_max = st.number_input(
      "Curto-Circuito Máximo (A)", value=4900.0, step=50.0
  )

  st.header("2. Transformador (Opcional)")
  usar_ansi = st.checkbox("Incluir Ponto ANSI", value=True)
  i_ansi = (
      st.number_input("Corrente ANSI (A)", value=187.45) if usar_ansi else 0
  )
  t_ansi = st.number_input("Tempo ANSI (s)", value=2.0) if usar_ansi else 0

  usar_inrush = st.checkbox("Incluir Ponto de Inrush", value=True)
  i_inrush = (
      st.number_input("Corrente Inrush (A)", value=545.0) if usar_inrush else 0
  )
  t_inrush = (
      st.number_input("Tempo Inrush (s)", value=0.1) if usar_inrush else 0
  )

st.subheader("3. Configuração dos Relés")
qtd_reles = st.number_input(
    "Quantidade de relés no estudo", min_value=1, max_value=6, value=2
)

reles_config = []
cores_padrao = ["red", "royalblue", "darkviolet", "teal", "brown", "black"]
curvas_disponiveis = [
    "IEC_NI",
    "IEC_MI",
    "IEC_EI",
    "IEEE_MI",
    "IEEE_VI",
    "IEEE_EI",
    "TEMPO_DEFINIDO",
]

cols = st.columns(int(qtd_reles))
for idx, col in enumerate(cols):
  with col:
    st.markdown(f"**Relé {idx + 1}**")
    nome = st.text_input(
        "Nome", value=f"Relé {idx + 1} - Fase (50/51)", key=f"nome_{idx}"
    )
    curva = st.selectbox("Curva", curvas_disponiveis, index=2, key=f"curva_{idx}")
    pickup = st.number_input(
        "Pickup / Ip (A)", value=650.0 if idx == 0 else 70.0, key=f"ip_{idx}"
    )
    dial = st.number_input(
        "Dial / Tempo (s)",
        value=0.25 if idx == 0 else 0.20,
        step=0.01,
        key=f"dial_{idx}",
    )

    usar_td = st.checkbox("Estágio Tempo Definido", key=f"utd_{idx}")
    i_td = (
        st.number_input("I_td (A)", value=1500.0, key=f"itd_{idx}")
        if usar_td
        else None
    )
    t_td = (
        st.number_input("T_td (s)", value=0.30, key=f"ttd_{idx}")
        if usar_td
        else None
    )

    usar_inst = st.checkbox(
        "Unidade Instantânea (50)", value=True, key=f"uinst_{idx}"
    )
    inst = (
        st.number_input(
            "I_inst (A)", value=3250.0 if idx == 0 else 1400.0, key=f"inst_{idx}"
        )
        if usar_inst
        else None
    )
    t_inst = (
        st.number_input("T_inst (s)", value=0.01, key=f"tinst_{idx}")
        if usar_inst
        else 0.02
    )
    cor = st.selectbox(
        "Cor",
        cores_padrao,
        index=idx % len(cores_padrao),
        key=f"cor_{idx}",
    )

    reles_config.append({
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

# Gerar e exibir o gráfico
fig = gerar_figura_coordenograma(
    reles=reles_config,
    curto_circuito={"icc_min": icc_min, "icc_max": icc_max},
    i_nominal=i_nominal,
    pontos_ansi=[(i_ansi, t_ansi)] if usar_ansi else None,
    inrush={"corrente": i_inrush, "tempo": t_inrush} if usar_inrush else None,
    tensao_kv=tensao_kv,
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
