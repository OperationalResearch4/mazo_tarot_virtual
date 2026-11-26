import os
import random
from PIL import Image
import streamlit as st

CARPETA_CARTAS = "cartas"
PROBABILIDAD_INVERSA = 0.35  # 35% de probabilidad de salir al revés

st.set_page_config(page_title="Mazo de Tarot", page_icon="🔮", layout="wide")
st.title("🔮 Mazo de Tarot Virtual")

# Verifica la carpeta de cartas
if not os.path.exists(CARPETA_CARTAS):
  st.error(f"No se encontró la carpeta '{CARPETA_CARTAS}'.")
  st.stop()

archivos_cartas = [
    f
    for f in os.listdir(CARPETA_CARTAS)
    if f.lower().endswith((".png", ".jpg", ".jpeg"))
]

if not archivos_cartas:
  st.warning(f"La carpeta '{CARPETA_CARTAS}' está vacía.")
  st.stop()

# --- MEMORIA DEL MAZO (evita repeticiones entre tiradas) ---
if "mazo_restante" not in st.session_state:
  st.session_state.mazo_restante = archivos_cartas.copy()
  random.shuffle(st.session_state.mazo_restante)

if "mesa" not in st.session_state:
  st.session_state.mesa = []

# Barra de estado del mazo
st.caption(
    f"🃏 Cartas disponibles en el mazo: **{len(st.session_state.mazo_restante)}**"
    f" de {len(archivos_cartas)} | Cartas en la mesa:"
    f" **{len(st.session_state.mesa)}**"
)

# Controles principales del mazo
col_input, col_sacar, col_barajar = st.columns(3)
disponibles = len(st.session_state.mazo_restante)

with col_input:
  cantidad = st.number_input(
      "¿Cuántas cartas sacar?",
      min_value=1,
      max_value=max(1, disponibles),
      value=min(3, max(1, disponibles)),
      step=1,
      disabled=(disponibles == 0),
  )

with col_sacar:
  st.write("")
  st.write("")
  sacar = st.button(
      "✨ Sacar del Mazo",
      type="primary",
      use_container_width=True,
      disabled=(disponibles == 0),
  )

with col_barajar:
  st.write("")
  st.write("")
  barajar = st.button("🔄 Barajar Mazo", use_container_width=True)

# Acción: Barajar todo de nuevo
if barajar:
  st.session_state.mazo_restante = archivos_cartas.copy()
  random.shuffle(st.session_state.mazo_restante)
  st.session_state.mesa = []
  st.rerun()

# Acción: Sacar cartas sin devolverlas al mazo
if sacar and disponibles > 0:
  for _ in range(cantidad):
    carta = st.session_state.mazo_restante.pop(0)
    es_inversa = random.random() < PROBABILIDAD_INVERSA
    st.session_state.mesa.append((carta, es_inversa))
  st.rerun()

# Mostrar todas las cartas acumuladas en la mesa
if st.session_state.mesa:
  st.divider()
  columnas_por_fila = 5
  total_mesa = len(st.session_state.mesa)

  for i in range(0, total_mesa, columnas_por_fila):
    cols = st.columns(columnas_por_fila)
    bloque = st.session_state.mesa[i : i + columnas_por_fila]

    for idx, (archivo, es_inversa) in enumerate(bloque):
      ruta = os.path.join(CARPETA_CARTAS, archivo)
      img = Image.open(ruta)

      if es_inversa:
        img = img.rotate(180)
        estado = "🔄 Inversa"
      else:
        estado = "⬆️ Derecha"

      # Corregido con [0] para extraer solo el nombre sin la extensión
      nombre = os.path.splitext(archivo)[0].replace("_", " ").title()
      numero_carta = i + idx + 1

      with cols[idx]:
        st.image(img, use_container_width=True)
        st.markdown(f"**{numero_carta}. {nombre}**")
        st.caption(estado)
elif disponibles == 0:
  st.info("Ya sacaste todas las cartas. Presiona **Barajar Mazo** para reiniciar.")
