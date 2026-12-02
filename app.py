"""
Tablero publicado con tu propia API — Herramientas de Visualización, Unidad III
API: TMDB (The Movie Database) — https://api.themoviedb.org/3
Endpoint: /discover/movie (las películas más votadas) + /genre/movie/list
Token: API Key (v3) de TMDB, en st.secrets["mi_token"].
        NUNCA va en el código ni en el repositorio.
"""
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# Paleta del curso
GRIS = "#B9C3D1"
AZUL = "#1C4C9A"
PALETA = ["#1C4C9A", "#E69F00", "#56B4E9", "#009E73", "#0072B2"]

st.set_page_config(
    page_title="¿Qué hace popular a una película? | TMDB",
    page_icon="🎬",
    layout="wide",
)

st.title("🎬 ¿Qué hace popular a una película?")
st.markdown(
    "Tablero con las películas más votadas de **TMDB (The Movie Database)**. "
    "Cada película trae calificación, popularidad, votos y fecha de estreno. "
    "Usa los filtros de la izquierda: todo lo que ves cambia con ellos."
)

# ---------- Token: del Secrets, nunca del código ----------
try:
    TOKEN = st.secrets["mi_token"]
except Exception:
    st.error("Falta el token de TMDB.")
    st.info(
        "En tu equipo crea `.streamlit/secrets.toml` con:\n\n"
        '`mi_token = "tu-api-key-v3-de-tmdb"`\n\n'
        "Y en Streamlit Cloud pega esa misma línea en Settings → Secrets. "
        "Ese archivo nunca se sube al repositorio."
    )
    st.stop()

if not TOKEN or TOKEN.strip() in ("", "AQUI_VA_TU_TOKEN"):
    st.error("El token está vacío o sigue siendo el de ejemplo.")
    st.info("Pega tu API Key (v3) de TMDB en los Secrets, no el texto de ejemplo.")
    st.stop()

BASE = "https://api.themoviedb.org/3"


@st.cache_data(ttl=3600, show_spinner=False)
def cargar_peliculas(token):
    """Consulta la API de TMDB. Va con caché: sin esto cada movimiento
    de un control dispararía una petición nueva y se agotaría el límite."""
    # 1) Catálogo de géneros (id -> nombre)
    r = requests.get(
        f"{BASE}/genre/movie/list",
        params={"api_key": token, "language": "es-MX"},
        timeout=15,
    )
    if r.status_code == 401:
        raise ValueError("Token inválido (401). Revisa que sea la API Key (v3) de TMDB.")
    if r.status_code != 200:
        raise ValueError(f"TMDB respondió con error {r.status_code}. Intenta de nuevo más tarde.")
    generos = {g["id"]: g["name"] for g in r.json().get("genres", [])}

    # 2) 12 páginas x 20 = 240 películas, ordenadas por número de votos.
    #    Así el rango de años es amplio (hay clásicos y estrenos) y,
    #    después de limpiar, quedan más de 200 registros.
    filas = []
    for pagina in range(1, 13):
        r = requests.get(
            f"{BASE}/discover/movie",
            params={
                "api_key": token,
                "language": "es-MX",
                "sort_by": "vote_count.desc",
                "vote_count.gte": 1000,
                "include_adult": "false",
                "page": pagina,
            },
            timeout=15,
        )
        if r.status_code == 401:
            raise ValueError("Token inválido (401). Revisa que sea la API Key (v3) de TMDB.")
        if r.status_code != 200:
            raise ValueError(f"TMDB respondió con error {r.status_code} en la página {pagina}.")
        for p in r.json().get("results", []):
            ids = p.get("genre_ids") or []
            filas.append(
                {
                    "titulo": p.get("title", "Sin título"),
                    "fecha_estreno": p.get("release_date"),
                    "calificacion": p.get("vote_average"),
                    "votos": p.get("vote_count"),
                    "popularidad": p.get("popularity"),
                    "genero": generos.get(ids[0], "Sin género") if ids else "Sin género",
                    "generos": [generos.get(i, "Sin género") for i in ids] or ["Sin género"],
                }
            )

    df = pd.DataFrame(filas)
    # Limpieza
    df["fecha_estreno"] = pd.to_datetime(df["fecha_estreno"], errors="coerce")
    df = df.dropna(subset=["fecha_estreno", "calificacion", "popularidad", "votos"])
    df["anio"] = df["fecha_estreno"].dt.year.astype(int)
    df = df.drop_duplicates(subset=["titulo", "anio"]).reset_index(drop=True)
    return df


# ---------- Carga con manejo de errores (nunca pantalla roja) ----------
try:
    with st.spinner("Consultando TMDB…"):
        df = cargar_peliculas(TOKEN)
except ValueError as e:
    st.error(f"No se pudo cargar la API: {e}")
    st.stop()
except Exception:
    st.error("No se pudo conectar con TMDB. Revisa tu conexión e inténtalo de nuevo.")
    st.stop()

if df.empty or len(df) < 200:
    st.error(f"TMDB devolvió solo {len(df)} películas limpias. Se necesitan al menos 200.")
    st.stop()

# ---------- Controles en la barra lateral (todos cambian lo que se muestra) ----------
st.sidebar.header("Filtros")
anio_min, anio_max = int(df["anio"].min()), int(df["anio"].max())
rango_anios = st.sidebar.slider(
    "Año de estreno", anio_min, anio_max, (anio_min, anio_max)
)
generos_disponibles = sorted(df["genero"].unique().tolist())
generos_elegidos = st.sidebar.multiselect(
    "Género (principal)", generos_disponibles, default=generos_disponibles
)
calif_min = st.sidebar.slider("Calificación mínima (0–10)", 0.0, 10.0, 0.0, 0.5)

df_f = df[
    (df["anio"] >= rango_anios[0])
    & (df["anio"] <= rango_anios[1])
    & (df["genero"].isin(generos_elegidos))
    & (df["calificacion"] >= calif_min)
].copy()

if df_f.empty:
    st.warning(
        "No hay películas en ese rango. Baja la calificación mínima, "
        "amplía los años o elige más géneros."
    )
    st.stop()

st.caption(
    f"Mostrando **{len(df_f)} de {len(df)}** películas limpias de TMDB · "
    f"años {rango_anios[0]}–{rango_anios[1]}"
)

# ---------- Indicadores ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Películas en el filtro", f"{len(df_f)}")
c2.metric("Calificación promedio", f"{df_f['calificacion'].mean():.2f} / 10")
c3.metric("Popularidad promedio", f"{df_f['popularidad'].mean():.1f}")
c4.metric(
    "Con calificación ≥ 7",
    f"{(df_f['calificacion'] >= 7).mean() * 100:.0f} %",
)

# ---------- Gráfica 1 · Distribución ----------
st.subheader("Distribución: ¿cómo se reparten las calificaciones?")
fig1 = px.histogram(
    df_f, x="calificacion", nbins=20, color_discrete_sequence=[AZUL],
)
fig1.update_layout(
    xaxis_title="Calificación (0–10)",
    yaxis_title="Número de películas",
    bargap=0.05,
)
mediana = df_f["calificacion"].median()
st.plotly_chart(fig1, use_container_width=True)
st.markdown(
    f"**Lectura:** la calificación mediana es **{mediana:.1f} / 10**. "
    "La mayoría se acumula entre 6.5 y 8.5: entre las más votadas casi no hay "
    "películas muy mal calificadas, y las de 9 o más son casos extremos, pocas."
)

# ---------- Gráfica 2 · Comparación ----------
st.subheader("Comparación: ¿qué género tiene mejor calificación promedio?")
por_genero = (
    df_f.groupby("genero")
    .agg(calificacion_promedio=("calificacion", "mean"), n=("titulo", "count"))
    .reset_index()
    .query("n >= 3")
    .sort_values("calificacion_promedio", ascending=True)
)
mejor_genero = por_genero.iloc[-1]["genero"]
mejor_valor = por_genero.iloc[-1]["calificacion_promedio"]
fig2 = px.bar(
    por_genero, x="calificacion_promedio", y="genero", orientation="h",
    color="genero", color_discrete_sequence=PALETA,
)
fig2.update_layout(
    xaxis_title="Calificación promedio (0–10)",
    yaxis_title="Género",
    showlegend=False,
)
st.plotly_chart(fig2, use_container_width=True)
st.markdown(
    f"**Lectura:** **{mejor_genero}** lidera con **{mejor_valor:.2f} / 10** en promedio. "
    "La diferencia entre géneros es de poco más de un punto: el género pesa, "
    "pero no decide solo si una película gusta o no."
)

# ---------- Gráfica 3 · Relación ----------
st.subheader("Relación: ¿más popular significa mejor calificada?")
corr = df_f["popularidad"].corr(df_f["calificacion"])
fig3 = px.scatter(
    df_f, x="popularidad", y="calificacion",
    hover_name="titulo", hover_data=["anio", "votos"],
    color_discrete_sequence=[AZUL], opacity=0.7,
)
fig3.update_layout(
    xaxis_title="Popularidad (índice TMDB)",
    yaxis_title="Calificación (0–10)",
)
st.plotly_chart(fig3, use_container_width=True)
st.markdown(
    f"**Lectura:** la correlación es **r = {corr:.2f}**, prácticamente nula. "
    "Hay películas muy populares con calificación media y películas poco populares "
    "muy bien calificadas. Popularidad y calidad, en TMDB, no se mueven juntas."
)

# ---------- Gráfica 4 · Evolución ----------
st.subheader("Evolución: ¿cómo cambió la presencia de películas muy votadas con el tiempo?")
por_anio = df_f.groupby("anio").size().reset_index(name="peliculas")
anio_pico = por_anio.loc[por_anio["peliculas"].idxmax(), "anio"]
fig4 = px.line(
    por_anio, x="anio", y="peliculas", markers=True,
    color_discrete_sequence=[AZUL],
)
fig4.update_layout(
    xaxis_title="Año de estreno",
    yaxis_title="Número de películas",
)
st.plotly_chart(fig4, use_container_width=True)
st.markdown(
    f"**Lectura:** el año con más películas en este grupo es **{int(anio_pico)}**. "
    "La curva sube en las últimas décadas: no es que antes no hubiera buenas "
    "películas, es que el público de TMDB vota sobre todo cine reciente."
)

# ---------- Tabla ----------
st.subheader("Las 10 mejor calificadas en tu filtro")
top10 = df_f.sort_values("calificacion", ascending=False).head(10)[
    ["titulo", "anio", "genero", "calificacion", "votos", "popularidad"]
]
top10.columns = ["Título", "Año", "Género", "Calificación (0–10)", "Votos", "Popularidad"]
st.dataframe(top10, use_container_width=True, hide_index=True)

st.divider()
st.caption(
    "Fuente: TMDB (The Movie Database), API /discover/movie y /genre/movie/list. "
    "Este producto usa la API de TMDB pero no está avalado ni certificado por TMDB. "
    "Datos en caché por 1 hora con @st.cache_data."
)
