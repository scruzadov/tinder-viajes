from pathlib import Path
import yaml
import streamlit as st

st.set_page_config(page_title="Escapada 2-5 Enero", page_icon="🏔️", layout="centered")

# Estilos CSS para darle aspecto de tarjeta tipo Tinder
st.markdown("""
<style>
    .block-container { max-width: 520px; padding-top: 1.5rem; }
    .tag { display: inline-block; background: #f0f2f6; color: #1f2937; padding: 4px 10px;
           border-radius: 15px; font-size: 0.85rem; margin: 3px 4px 3px 0; font-weight: 500; }
    .match-card { background: #e8f8f5; color: #0e6251; border-left: 5px solid #1abc9c;
                  padding: 12px 16px; border-radius: 8px; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

# 1. Cargar destinos desde las carpetas
def cargar_destinos(ruta_base="destinos"):
    base = Path(ruta_base)
    destinos = []
    if not base.exists():
        return destinos
    extensiones = {".jpg", ".jpeg", ".png", ".webp"}
    for carpeta in sorted([d for d in base.iterdir() if d.is_dir()]):
        info_path = carpeta / "info.yaml"
        if info_path.exists():
            with open(info_path, "r", encoding="utf-8") as f:
                info = yaml.safe_load(f) or {}
        else:
            info = {"nombre": carpeta.name}
        fotos = sorted([p for p in carpeta.iterdir() if p.suffix.lower() in extensiones])
        info["fotos"] = fotos
        info["id"] = carpeta.name
        destinos.append(info)
    return destinos

destinos = cargar_destinos()

if not destinos:
    st.warning("No se encontraron carpetas dentro de `destinos/`. Añade al menos un destino con fotos e `info.yaml`.")
    st.stop()

# 2. Estado de la sesión
if "jugador" not in st.session_state:
    st.session_state.jugador = 1  # 1 = Jugador 1, 2 = Jugador 2
    st.session_state.idx = 0
    st.session_state.foto_idx = 0
    st.session_state.likes_j1 = set()
    st.session_state.likes_j2 = set()

def votar(me_gusta: bool):
    destino_id = destinos[st.session_state.idx]["id"]
    if me_gusta:
        if st.session_state.jugador == 1:
            st.session_state.likes_j1.add(destino_id)
        else:
            st.session_state.likes_j2.add(destino_id)
    st.session_state.foto_idx = 0
    st.session_state.idx += 1

# 3. Pantalla de transición entre Jugador 1 y Jugador 2
if st.session_state.idx >= len(destinos) and st.session_state.jugador == 1:
    st.title("🙌 ¡Turno completado!")
    st.write("Ahora pásale el móvil o el ratón a tu pareja para que vote sin ver tus respuestas.")
    if st.button("Empezar turno de Jugador 2 ➡️", width="stretch", type="primary"):
        st.session_state.jugador = 2
        st.session_state.idx = 0
        st.rerun()
    st.stop()

# 4. Pantalla final de ¡MATCHES!
if st.session_state.idx >= len(destinos) and st.session_state.jugador == 2:
    st.balloons()
    st.title("💘 Resultados: 2 al 5 de Enero")
    matches = st.session_state.likes_j1.intersection(st.session_state.likes_j2)
    nombres_por_id = {d["id"]: d.get("nombre", d["id"]) for d in destinos}

    if matches:
        st.subheader(f"¡Habéis hecho Match en {len(matches)} destino(s)!")
        for d in destinos:
            if d["id"] in matches:
                st.markdown(
                    f"<div class='match-card'><b>🏔️ {d.get('nombre', d['id'])}</b><br>"
                    f"🚗 {d.get('tiempo_coche', 'N/A')} | ❄️ {d.get('nieve', 'N/A')}</div>",
                    unsafe_allow_html=True,
                )
    else:
        st.warning("¡Cero coincidencias directas! Tocará negociar entre vuestros favoritos:")
        favs_j1 = [nombres_por_id[i] for i in st.session_state.likes_j1 if i in nombres_por_id]
        favs_j2 = [nombres_por_id[i] for i in st.session_state.likes_j2 if i in nombres_por_id]
        st.write("**Jugador 1 eligió:**", ", ".join(favs_j1) or "Ninguno")
        st.write("**Jugador 2 eligió:**", ", ".join(favs_j2) or "Ninguno")

    if st.button("🔄 Volver a empezar", width="stretch"):
        st.session_state.clear()
        st.rerun()
    st.stop()

# 5. Tarjeta principal del destino actual
actual = destinos[st.session_state.idx]
st.caption(f"👤 Turno del Jugador {st.session_state.jugador}  •  Destino {st.session_state.idx + 1} de {len(destinos)}")

with st.container(border=True):
    fotos = actual["fotos"]
    if fotos:
        foto_actual = fotos[st.session_state.foto_idx % len(fotos)]
        st.image(str(foto_actual), width="stretch")
        if len(fotos) > 1:
            c1, c2, c3 = st.columns([1, 2, 1])
            if c1.button("◀️", key="prev", width="stretch"):
                st.session_state.foto_idx = (st.session_state.foto_idx - 1) % len(fotos)
                st.rerun()
            c2.markdown(
                f"<p style='text-align:center; color:gray; margin-top:6px;'>📷 Foto {(st.session_state.foto_idx % len(fotos)) + 1}/{len(fotos)}</p>",
                unsafe_allow_html=True,
            )
            if c3.button("▶️", key="next", width="stretch"):
                st.session_state.foto_idx = (st.session_state.foto_idx + 1) % len(fotos)
                st.rerun()

    st.subheader(actual.get("nombre", actual["id"]))
    st.markdown(
        f"<span class='tag'>🚗 {actual.get('tiempo_coche', 'Sin dato')}</span>"
        f"<span class='tag'>💰 {actual.get('presupuesto', 'Sin dato')}</span>",
        unsafe_allow_html=True,
    )
    st.write(actual.get("descripcion", ""))
    st.markdown(f"**❄️ Nieve:** {actual.get('nieve', 'No especificado')}")
    st.markdown(f"**🥾 Rutas cerca:** {actual.get('rutas', 'No especificado')}")

# Botones estilo Tinder
col_no, col_si = st.columns(2)
if col_no.button("❌ Pasar", width="stretch"):
    votar(False)
    st.rerun()
if col_si.button("💚 ¡Me encanta!", width="stretch", type="primary"):
    votar(True)
    st.rerun()