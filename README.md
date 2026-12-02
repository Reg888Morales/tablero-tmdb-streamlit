# Tablero publicado con tu propia API — TMDB (para Regina)

Tablero en Streamlit con la API de **TMDB (The Movie Database)**.
Pregunta: ¿qué hace popular a una película?
Hecho para Regina — trabajo individual, distinto al tablero RAWG de Jeremy.
Se cambió de Ticketmaster a TMDB porque Ticketmaster pedía correo y datos de empresa.

## API usada
- **TMDB**, gratis y al momento. Devuelve JSON.
- Endpoints: `/discover/movie` (ordenado por número de votos, 12 páginas × 20 = 240 películas)
  y `/genre/movie/list` (para traducir los géneros).
- Después de limpiar quedan más de 200 registros, con 3 columnas numéricas
  (calificación 0–10, votos, popularidad) y fecha de estreno + género (categórica).
- No es Banxico ni Open-Meteo, que son las prohibidas en la actividad.

## 1. Conseguir el token (5 minutos, gratis, sin correo de empresa)
1. Crea cuenta en https://www.themoviedb.org/signup y confirma el correo (vale correo personal).
2. Arriba a la derecha, perfil → **Settings → API → Create**.
3. Elige **Developer** (uso personal / educativo), acepta y llena el formulario.
4. Copia la **API Key (v3)** — la cadena corta de letras y números.
   No uses el Read Access Token (v4), que es el largo con puntos.
5. **Nunca pegues el token en el chat, en el código ni en una captura.**

## 2. Probar en tu equipo
```bash
# En la carpeta del proyecto:
# 1) crea .streamlit/secrets.toml con:
#    mi_token = "tu-api-key-v3-de-tmdb"
#    (ese archivo NO se sube, está en .gitignore)
python -m venv venv
venv\Scripts\activate        # en Windows
# source venv/bin/activate   # en Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

## 3. Publicar
1. Crea un repositorio **público** en GitHub en la cuenta **Reg888Morales**,
   por ejemplo `tablero-tmdb-streamlit`, y sube solo:
   `app.py`, `requirements.txt`, `.gitignore`, `.streamlit/secrets.toml.ejemplo`, `README.md`.
   Verifica en la web de GitHub que NO aparece `secrets.toml` ni el token.
2. En https://share.streamlit.io → **Create app** → elige repositorio, rama `main` y archivo `app.py`.
3. Antes de desplegar, en **Advanced settings → Secrets** pega la misma línea:
   `mi_token = "tu-api-key-v3-de-tmdb"`
4. Abre la liga `*.streamlit.app` **desde el celular con datos móviles, no con wifi**.
   Esa es la prueba de que está en internet.

## Qué cumple el tablero
- 4 gráficas, 4 tipos de pregunta: distribución (histograma de calificación),
  comparación (calificación promedio por género), relación (popularidad vs. calificación)
  y evolución (películas por año).
- 3 controles que sí cambian lo que se muestra: año de estreno, género y calificación mínima.
- 4 tarjetas `st.metric`: películas en el filtro, calificación promedio,
  popularidad promedio y % con calificación ≥ 7.
- `@st.cache_data` (1 hora) en la consulta a la API.
- Manejo de errores: si falta el token, si es inválido (401), si la API falla
  o si no hay datos en el filtro, avisa con mensaje claro y se detiene, sin pantalla roja.
- Paleta del curso: gris #B9C3D1, azul #1C4C9A, y #E69F00, #56B4E9, #009E73, #0072B2.
- Títulos con hallazgo, ejes con nombre y unidad.

## Entregables (Classroom)
- Liga de la app `.streamlit.app`
- Liga del repositorio público (sin token)
- `reporte.pdf` (máx. 3 páginas): qué API usaste y para qué sirve, captura del
  tablero completo, por cada gráfica la pregunta que responde y 2–3 renglones
  de lectura, y un párrafo final sobre qué fue lo más difícil.
