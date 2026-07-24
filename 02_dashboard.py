"""
02_dashboard.py
----------------
Construye el dashboard interactivo final combinando las 4 visualizaciones
del proyecto de CO2 y Gases de Efecto Invernadero (OWID), con un arco
narrativo (storytelling) que guía al espectador de principio a fin.

Requisitos previos:
    - Haber corrido 01_limpieza.py (genera co2_clean.csv)
    - pip install pandas plotly

Salida:
    - dashboard_co2.html  (archivo único, funciona offline, ábrelo con doble clic)
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# CONFIGURACIÓN GENERAL DE STORYTELLING
# ============================================================
DASHBOARD_TITULO = "¿Quién Contamina el Planeta? Un Viaje Visual por las Emisiones Globales"
AUTOR_NOMBRE = "Lucy Barreno"
AUTOR_CARGO = "Analista de Datos - Especialista en Cambio Climatico y Desorden del Clima"

# Colores fijos para los "personajes principales" de la historia:
# el mismo país usa el mismo color en TODAS las gráficas.
COLOR_PERSONAJES = {
    "China": "#c0392b",
    "United States": "#2980b9",
    "India": "#e67e22",
    "Qatar": "#8e44ad",
    "Saudi Arabia": "#16a085",
}
COLOR_DEFAULT = "#bdc3c7"  # gris para el resto de países (no protagonistas)

# ============================================================
# 0. CARGAR DATOS LIMPIOS
# ============================================================
df = pd.read_csv("co2_clean.csv")
latest = df[df["year"] == df["year"].max()]

# ============================================================
# 1. SERIE TEMPORAL — Top 10 emisores totales vs. Top 10 per cápita
#    Tarea: explorar tendencia | Capítulo 4 de la historia: "¿Cómo llegamos aquí?"
# ============================================================
top_total = latest.nlargest(10, "co2")["country"].tolist()
top_pc = latest.nlargest(10, "co2_per_capita")["country"].tolist()
all_countries = list(dict.fromkeys(top_total + top_pc))

fig_ts = go.Figure()
for c in all_countries:
    d = df[df["country"] == c].sort_values("year")
    color = COLOR_PERSONAJES.get(c, None)  # None = Plotly asigna color automático
    fig_ts.add_trace(go.Scatter(
        x=d["year"], y=d["co2_per_capita"], mode="lines", name=c,
        visible=(c in top_total),
        line=dict(color=color, width=3 if color else 1.5),
    ))

buttons_ts = [
    dict(label="Top 10 emisores totales", method="update",
         args=[{"visible": [c in top_total for c in all_countries]},
               {"title": "Los grandes emisores no siempre son los más contaminantes por persona"}]),
    dict(label="Top 10 per cápita", method="update",
         args=[{"visible": [c in top_pc for c in all_countries]},
               {"title": "Por habitante, el podio cambia por completo"}]),
]
fig_ts.update_layout(
    title="Los grandes emisores no siempre son los más contaminantes por persona",
    updatemenus=[dict(buttons=buttons_ts, direction="down", x=1.0, xanchor="right", y=1.15)],
    xaxis_title="Año", yaxis_title="CO2 per cápita (t)",
    title_x=0.5, margin=dict(l=10, r=10, t=90, b=10),
    legend=dict(font=dict(size=10)),
)

# ============================================================
# 1b. GRÁFICO DE BARRAS HORIZONTAL — Top 10 total vs. per cápita
#     Tarea: comparar y ordenar | Capítulo 2 de la historia: "El Ranking"
# ============================================================
df_top_total = latest.nlargest(10, "co2").sort_values("co2")
df_top_pc = latest.nlargest(10, "co2_per_capita").sort_values("co2_per_capita")
anio_max = int(latest["year"].max())

fig_bar = go.Figure()
fig_bar.add_trace(go.Bar(
    x=df_top_total["co2"], y=df_top_total["country"],
    orientation="h", marker_color="#c0392b",
    name="CO2 total", visible=True
))
fig_bar.add_trace(go.Bar(
    x=df_top_pc["co2_per_capita"], y=df_top_pc["country"],
    orientation="h", marker_color="#8e44ad",
    name="CO2 per cápita", visible=False
))

buttons_bar = [
    dict(label="Top 10 emisores TOTALES", method="update",
         args=[{"visible": [True, False]},
               {"title": f"Los 10 mayores emisores totales de CO2 ({anio_max})",
                "xaxis": {"title": "CO2 total (Mt)"}}]),
    dict(label="Top 10 emisores PER CÁPITA", method="update",
         args=[{"visible": [False, True]},
               {"title": f"Los 10 mayores emisores de CO2 per cápita ({anio_max})",
                "xaxis": {"title": "CO2 per cápita (t)"}}]),
]
fig_bar.update_layout(
    title=f"Los 10 mayores emisores totales de CO2 ({anio_max})",
    xaxis_title="CO2 total (Mt)",
    updatemenus=[dict(buttons=buttons_bar, direction="down", x=1.0, xanchor="right", y=1.15)],
    title_x=0.5, margin=dict(l=10, r=10, t=90, b=10),
)

# ============================================================
# 2. MAPA COROPLÉTICO ANIMADO
#    Tarea: comparar espacialmente | Capítulo 2 de la historia: "El escenario"
# ============================================================
color_max = df["co2_per_capita"].quantile(0.98)
fig_map = px.choropleth(
    df.sort_values("year"),
    locations="iso_code", color="co2_per_capita", hover_name="country",
    animation_frame="year", color_continuous_scale="YlOrRd",
    range_color=[0, color_max],
    labels={"co2_per_capita": "CO2 per cápita (t)"},
    title="El mapa del carbono: unas pocas regiones concentran las emisiones por persona"
)
fig_map.update_layout(title_x=0.5, margin=dict(l=10, r=10, t=60, b=10))

# ============================================================
# 3. SCATTER ANIMADO ESTILO GAPMINDER
#    Tarea: correlacionar | Capítulo 3 de la historia: "La paradoja per cápita"
# ============================================================
df_bubble = df[
    df["gdp_per_capita"].notna() & df["co2_per_capita"].notna() & (df["population"] > 1_000_000)
].copy()
paises_destacados = list(COLOR_PERSONAJES.keys())

fig_bubble = px.scatter(
    df_bubble, x="gdp_per_capita", y="co2_per_capita",
    size="population", color="country",
    color_discrete_map=COLOR_PERSONAJES,  # los 5 protagonistas mantienen su color fijo; el resto recibe color automático distinto por país
    animation_frame="year", hover_name="country",
    text=df_bubble["country"].where(df_bubble["country"].isin(paises_destacados), ""),
    size_max=60, log_x=True,
    range_x=[200, 150000],
    range_y=[0, df_bubble["co2_per_capita"].quantile(0.99)],
    title="A mayor riqueza, mayor huella de carbono — pero no siempre",
    labels={"gdp_per_capita": "PIB per cápita (US$)", "co2_per_capita": "CO2 per cápita (t)"}
)
fig_bubble.update_traces(textposition="top center", textfont=dict(size=10, color="black"))
fig_bubble.update_layout(title_x=0.5, showlegend=False, margin=dict(l=10, r=10, t=60, b=10))

# Anotaciones que señalan el mensaje clave directamente en el gráfico
fig_bubble.add_annotation(
    x=90000, y=35, text="Qatar: PIB alto,<br>emisión per cápita extrema",
    showarrow=True, arrowhead=2, ax=-60, ay=-30,
    font=dict(size=11, color="#8e44ad"), bordercolor="#8e44ad", borderwidth=1, bgcolor="white"
)
fig_bubble.add_annotation(
    x=2200, y=2, text="India: PIB bajo,<br>población enorme, emisión per cápita baja",
    showarrow=True, arrowhead=2, ax=60, ay=40,
    font=dict(size=11, color="#e67e22"), bordercolor="#e67e22", borderwidth=1, bgcolor="white"
)

# ============================================================
# 4. STREAMGRAPH POR FUENTE + ANOMALÍAS
#    Tareas: resumir proporciones y detectar anomalías | Capítulo 4: "¿Cómo llegamos aquí?"
# ============================================================
sources = ["coal_co2", "oil_co2", "gas_co2", "cement_co2"]
colors_fuente = ["#4d4d4d", "#8c2d04", "#fe9929", "#993404"]

world = df.groupby("year")[sources].sum().reset_index()
world["country"] = "World (suma de países)"
world["total"] = world[sources].sum(axis=1)
world["variacion_pct"] = world["total"].pct_change() * 100

caidas = world[world["variacion_pct"] < 0].sort_values("variacion_pct")
anomalias_principales = caidas.nsmallest(2, "variacion_pct")
anomalias_menores = caidas[~caidas["year"].isin(anomalias_principales["year"])]

etiquetas_conocidas = {2009: "Crisis financiera global", 2020: "Pandemia COVID-19"}

country_options = ["World (suma de países)"] + latest.nlargest(15, "co2")["country"].tolist()

fig_stream = go.Figure()
traces_per_country = {}
for opt in country_options:
    d = world if opt == "World (suma de países)" else df[df["country"] == opt].sort_values("year")
    idxs = []
    for src, color in zip(sources, colors_fuente):
        fig_stream.add_trace(go.Scatter(
            x=d["year"], y=d[src], mode="lines", name=src.replace("_co2", "").capitalize(),
            stackgroup="one", visible=(opt == "World (suma de países)"),
            line=dict(width=0.5), fillcolor=color, showlegend=(opt == "World (suma de países)")
        ))
        idxs.append(len(fig_stream.data) - 1)
    traces_per_country[opt] = idxs

total_traces = len(fig_stream.data)
buttons_stream = []
for opt in country_options:
    vis = [False] * total_traces
    for i in traces_per_country[opt]:
        vis[i] = True
    buttons_stream.append(dict(label=opt, method="update",
                                args=[{"visible": vis}, {"title": f"La mezcla energética cambia con el tiempo — {opt}"}]))

fig_stream.update_layout(
    title="La mezcla energética cambia con el tiempo — World (suma de países)",
    updatemenus=[dict(buttons=buttons_stream, direction="down", x=1.0, xanchor="right", y=1.15)],
    xaxis_title="Año", yaxis_title="Emisiones de CO2 (Mt)",
    title_x=0.5, margin=dict(l=10, r=10, t=90, b=10),
)

for _, row in anomalias_principales.iterrows():
    year = int(row["year"])
    label = etiquetas_conocidas.get(year, f"Caída de {row['variacion_pct']:.1f}%")
    fig_stream.add_vline(x=year, line_width=1.5, line_dash="dash", line_color="#c0392b")
    fig_stream.add_annotation(x=year, y=1.02, yref="paper", showarrow=False,
                               text=f"{label} ({row['variacion_pct']:.1f}%)",
                               font=dict(size=11, color="#c0392b"))

for year in anomalias_menores["year"]:
    fig_stream.add_vline(x=int(year), line_width=1, line_dash="dot", line_color="#999999")

# ============================================================
# 5. ENSAMBLAR TODO EN UN SOLO DASHBOARD HTML (con pestañas y arco narrativo)
# ============================================================
import plotly
plotlyjs_path = os.path.join(os.path.dirname(plotly.__file__), "package_data", "plotly.min.js")
with open(plotlyjs_path, encoding="utf-8") as f:
    plotlyjs = f.read()

div_ts = fig_ts.to_html(include_plotlyjs=False, full_html=False, div_id="div_serie")
div_bar = fig_bar.to_html(include_plotlyjs=False, full_html=False, div_id="div_bar")
div_map = fig_map.to_html(include_plotlyjs=False, full_html=False, div_id="div_mapa")
div_scatter = fig_bubble.to_html(include_plotlyjs=False, full_html=False, div_id="div_scatter")
div_stream = fig_stream.to_html(include_plotlyjs=False, full_html=False, div_id="div_stream")

hallazgos = [
    ("Disparidad total vs. per capita",
     "China, Estados Unidos e India lideran en emisiones totales, pero los mayores emisores "
     "per capita son economias petroleras pequenas (Qatar, Bahrein, Kuwait, EAU): evidencia "
     "directa del problema de dominio, la responsabilidad historica/actual no se distribuye "
     "igual que el volumen total."),
    ("Un caso particular: Arabia Saudita",
     "Es de los pocos paises que aparece en ambos rankings, tanto en emision total como per capita."),
    ("Correlacion PIB-emisiones",
     "Existe una relacion positiva clara entre riqueza (PIB per capita) y emisiones per capita, "
     "aunque con variaciones notables entre paises de PIB similar."),
    ("Composicion de fuentes",
     "El carbon sigue siendo la fuente dominante de emisiones a nivel mundial, aunque el gas "
     "natural ha ganado participacion en las ultimas decadas."),
    ("Anomalias detectadas",
     "Las dos caidas mas fuertes en emisiones mundiales coinciden con la crisis financiera de "
     "2009 (-1.6%) y la pandemia de COVID-19 en 2020 (-4.4%), confirmando el vinculo entre "
     "actividad economica y emisiones."),
]
hallazgos_html = "\n".join(
    f'<div class="finding"><h3>{i+1}. {titulo}</h3><p>{texto}</p></div>'
    for i, (titulo, texto) in enumerate(hallazgos)
)

html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{DASHBOARD_TITULO}</title>
<script type="text/javascript">{plotlyjs}</script>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 0; background: #f7f9f8; color: #222; }}
  header {{ background: #1F6F5C; color: white; padding: 22px 30px; }}
  header h1 {{ margin: 0; font-size: 24px; line-height: 1.3; }}
  header p {{ margin: 6px 0 0; font-size: 14px; opacity: 0.9; }}
  .tabs {{ display: flex; background: #16594a; flex-wrap: wrap; }}
  .tab-btn {{
    flex: 1; min-width: 140px; padding: 14px 10px; text-align: center; cursor: pointer;
    color: #eafaf5; font-weight: 600; font-size: 13px; border: none;
    background: transparent; transition: background 0.2s;
  }}
  .tab-btn:hover {{ background: #124a3d; }}
  .tab-btn.active {{ background: #f7f9f8; color: #1F6F5C; }}
  .tab-content {{ display: none; padding: 20px 24px 40px; max-width: 1200px; margin: 0 auto; }}
  .tab-content.active {{ display: block; }}
  .caption {{ background: white; border-left: 4px solid #1F6F5C; padding: 12px 16px; margin-bottom: 14px; font-size: 14px; border-radius: 4px; }}
  .author {{ margin-top: 10px; font-size: 13px; opacity: 0.95; }}
  .author strong {{ font-size: 15px; }}
  .finding {{ background: white; border-left: 4px solid #1F6F5C; padding: 14px 18px; margin-bottom: 14px; border-radius: 4px; }}
  .finding h3 {{ margin: 0 0 6px; font-size: 15px; color: #1F6F5C; }}
  .finding p {{ margin: 0; font-size: 14px; line-height: 1.5; color: #333; }}
  .intro {{ background: white; padding: 24px; border-radius: 6px; line-height: 1.7; font-size: 15px; }}
  .intro h2 {{ color: #1F6F5C; margin-top: 0; }}
  footer {{ text-align: center; padding: 18px; font-size: 12px; color: #888; }}
</style>
</head>
<body>

<header>
  <h1>{DASHBOARD_TITULO}</h1>
  <p>Fuente: Our World in Data (OWID) · Global Carbon Project · Datos 1990–2024</p>
  <p class="author"><strong>{AUTOR_NOMBRE}</strong><br>{AUTOR_CARGO}</p>
</header>

<div class="tabs">
  <button class="tab-btn active" onclick="showTab('problema')">1. El Problema</button>
  <button class="tab-btn" onclick="showTab('bar')">2. El Ranking</button>
  <button class="tab-btn" onclick="showTab('mapa')">3. El Escenario</button>
  <button class="tab-btn" onclick="showTab('scatter')">4. La Paradoja</button>
  <button class="tab-btn" onclick="showTab('serie')">5. La Evolución</button>
  <button class="tab-btn" onclick="showTab('stream')">5b. La Mezcla Energética</button>
  <button class="tab-btn" onclick="showTab('hallazgos')">6. Conclusiones</button>
</div>

<div id="tab-problema" class="tab-content active">
  <div class="intro">
    <h2>¿Quién es responsable del cambio climático?</h2>
    <p>A pesar de los acuerdos climáticos internacionales, sigue siendo difícil para el público y
    los tomadores de decisiones entender <b>quién emite, cuánto, y cómo ha cambiado eso en el tiempo</b>.</p>
    <p>Los reportes existentes suelen mostrar solo el ranking actual de emisores totales, sin
    contexto histórico ni per cápita — lo que genera lecturas engañosas. Por ejemplo:
    <b>China emite más CO2 en total, pero economías petroleras pequeñas como Qatar emiten
    muchísimo más por persona.</b></p>
    <p>Este recorrido visual explora los datos de <b>Our World in Data (1990-2024)</b> para responder
    esa pregunta desde distintos ángulos: el mapa global, la relación con la riqueza, la evolución
    en el tiempo, y la mezcla de fuentes energéticas detrás de las emisiones.</p>
  </div>
</div>

<div id="tab-bar" class="tab-content">
  <div class="caption"><b>El ranking:</b> comparación directa entre quién emite más en total y quién emite más por persona. Usa el menú desplegable para alternar entre ambos rankings.</div>
  {div_bar}
</div>

<div id="tab-mapa" class="tab-content">
  <div class="caption"><b>El escenario:</b> así se distribuyen hoy las emisiones per cápita en el mundo. Presiona play para ver la evolución 1990-2024 con una escala de color fija y comparable entre años.</div>
  {div_map}
</div>

<div id="tab-scatter" class="tab-content">
  <div class="caption"><b>La paradoja:</b> ¿riqueza y emisiones van siempre de la mano? Observa a Qatar (arriba a la derecha) frente a India (abajo a la izquierda) — mismo planeta, historias muy distintas.</div>
  {div_scatter}
</div>

<div id="tab-serie" class="tab-content">
  <div class="caption"><b>La evolución:</b> cómo ha cambiado la emisión per cápita de los protagonistas de esta historia. Usa el menú desplegable para alternar entre el ranking total y el per cápita.</div>
  {div_ts}
</div>

<div id="tab-stream" class="tab-content">
  <div class="caption"><b>La mezcla energética:</b> de dónde viene el CO2 mundial, y cómo esa mezcla se sacude ante crisis económicas (2009) y la pandemia (2020).</div>
  {div_stream}
</div>

<div id="tab-hallazgos" class="tab-content">
  <div class="caption"><b>Conclusiones:</b> lo que este recorrido visual revela sobre la responsabilidad climática global.</div>
  {hallazgos_html}
</div>

<footer>Proyecto de Visualización de Datos · Dataset: owid-co2-data.csv (OWID) · Python + Plotly</footer>

<script>
function showTab(name) {{
  document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  event.target.classList.add('active');
  window.dispatchEvent(new Event('resize'));
}}
</script>

</body>
</html>
"""

with open("dashboard_co2.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"Listo -> dashboard_co2.html ({os.path.getsize('dashboard_co2.html')/1024/1024:.1f} MB)")
