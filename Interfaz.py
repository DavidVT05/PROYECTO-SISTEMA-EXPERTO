import os
import streamlit as st
from Base_Conocimiento import HECHOS
from Motor_inferencia import motor_inferencia
#  Ingresar a la terminal e instalar: python -m pip install streamlit
# Para iniciar el progrma utiulizar el siguiente comando en la terminal: python -m streamlit run Interfaz.py
# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Simulador de Primeros Auxilios",
    page_icon="🩺",
    layout="centered"
)

# --- FUNCIONES AUXILIARES ---
def mostrar_imagen_segura(ruta, ancho=None):
    """Muestra una imagen si existe en la carpeta; evita errores si aún no se agrega."""
    if os.path.exists(ruta):
        if ancho:
            st.image(ruta, width=ancho)
        else:
            st.image(ruta, use_container_width=True)

def reiniciar_simulacion():
    st.session_state.paso = 1
    st.session_state.hechos = {}
    st.session_state.lesion_seleccionada = None

# Inicializar estado de la sesión
if "paso" not in st.session_state:
    reiniciar_simulacion()

# --- ENCABEZADO ---
col_logo, col_titulo = st.columns([1, 4])
with col_logo:
    mostrar_imagen_segura("imagenes/logo.png", ancho=90)
with col_titulo:
    st.title("Simulador de Primeros Auxilios")
    st.caption("Sistema Experto de Entrenamiento Preventivo — Equipo #9 (ITE)")

st.info(
    "**Aviso educativo:** Esta herramienta es únicamente para capacitación y simulación. "
    "No sustituye la atención médica profesional ni debe usarse durante una emergencia real."
)
st.divider()

# ==========================================
# PASO 1: FILTRO DE SEGURIDAD Y SIGNOS VITALES
# ==========================================
if st.session_state.paso == 1:
    st.subheader("Paso 1: Evaluación de Escena y Signos Vitales")

    existen_heridos = st.radio(
        "¿Existen personas heridas o lesionadas en el lugar?",
        options=[True, False],
        format_func=lambda x: "Sí" if x else "No",
        horizontal=True
    )

    respirando = True
    perdida_consciencia = False

    if existen_heridos:
        respirando = st.radio(
            "¿La persona accidentada está respirando normalmente?",
            options=[True, False],
            format_func=lambda x: "Sí" if x else "No",
            horizontal=True
        )
        perdida_consciencia = st.radio(
            "¿La persona perdió el conocimiento o está desorientada?",
            options=[False, True],
            format_func=lambda x: "Sí" if x else "No",
            horizontal=True
        )

    if st.button("Continuar ➔", type="primary", use_container_width=True):
        st.session_state.hechos = {
            "Existen_Heridos": existen_heridos,
            "Persona_Respirando": respirando,
            "Perdida_Consciencia": perdida_consciencia,
        }
        # Si no hay heridos o hay riesgo vital, saltar directo al resultado (Paso 4)
        if not existen_heridos or not respirando or perdida_consciencia:
            st.session_state.paso = 4
        else:
            st.session_state.paso = 2
        st.rerun()

# ==========================================
# PASO 2: SELECCIÓN DEL TIPO DE LESIÓN
# ==========================================
elif st.session_state.paso == 2:
    st.subheader("Paso 2: Selecciona el tipo de lesión observada")
    st.write("Elige la categoría que mejor describa el escenario simulado:")

    col1, col2, col3 = st.columns(3)

    with col1:
        mostrar_imagen_segura("imagenes/quemadura.png")
        st.markdown("**🔥 Quemadura**")
        st.caption("Por calor, fuego, agua caliente o vapor.")
        if st.button("Seleccionar Quemadura", use_container_width=True):
            st.session_state.lesion_seleccionada = "Quemadura"
            st.session_state.hechos.update({"Quemadura": True, "Corte": False, "Traumatismo": False})
            st.session_state.paso = 3
            st.rerun()

    with col2:
        mostrar_imagen_segura("imagenes/corte.png")
        st.markdown("**🩹 Corte / Herida**")
        st.caption("Herida abierta con sangrado activo.")
        if st.button("Seleccionar Corte", use_container_width=True):
            st.session_state.lesion_seleccionada = "Corte"
            st.session_state.hechos.update({"Quemadura": False, "Corte": True, "Traumatismo": False})
            st.session_state.paso = 3
            st.rerun()

    with col3:
        mostrar_imagen_segura("imagenes/traumatismo.png")
        st.markdown("**🦴 Traumatismo**")
        st.caption("Caída, golpe fuerte o torcedura.")
        if st.button("Seleccionar Traumatismo", use_container_width=True):
            st.session_state.lesion_seleccionada = "Traumatismo"
            st.session_state.hechos.update({"Quemadura": False, "Corte": False, "Traumatismo": True})
            st.session_state.paso = 3
            st.rerun()

    st.divider()
    if st.button("⬅ Volver al Paso 1"):
        st.session_state.paso = 1
        st.rerun()

# ==========================================
# PASO 3: CHECKLIST DE SÍNTOMAS ESPECÍFICOS
# ==========================================
elif st.session_state.paso == 3:
    lesion = st.session_state.lesion_seleccionada
    st.subheader(f"Paso 3: Signos y síntomas ({lesion})")
    st.write("Marca todas las características que observe el simulador en la lesión:")

    sintomas_seleccionados = {}

    if lesion == "Quemadura":
        sintomas_seleccionados["Enrojecimiento"] = st.checkbox("La piel está roja, seca y presenta dolor localizado")
        sintomas_seleccionados["Ampollas"] = st.checkbox("Hay presencia de ampollas en la piel")
        sintomas_seleccionados["Zona_Critica"] = st.checkbox("Afecta cara, manos, pies, genitales o articulaciones")
        sintomas_seleccionados["Gran_Extension"] = st.checkbox("Ocupa más de la palma de la mano de la víctima")

    elif lesion == "Corte":
        sintomas_seleccionados["Sangrado_Persistente"] = st.checkbox("El sangrado no para tras 10 min de presión continua")
        sintomas_seleccionados["Separacion_Bordes"] = st.checkbox("Los bordes de la herida están separados más de 5 mm")

    elif lesion == "Traumatismo":
        sintomas_seleccionados["Dolor_Oseo_Agudo"] = st.checkbox("Dolor intenso en el hueso al tocar o intentar mover")
        sintomas_seleccionados["Incapacidad_Funcional"] = st.checkbox("No puede mover, apoyar ni flexionar la extremidad")
        sintomas_seleccionados["Compromiso_Neurovascular"] = st.checkbox("Piel fría, azulada/pálida o pérdida de sensibilidad")

    st.divider()
    col_izq, col_der = st.columns(2)
    with col_izq:
        if st.button("⬅ Cambiar tipo de lesión", use_container_width=True):
            st.session_state.paso = 2
            st.rerun()
    with col_der:
        if st.button("Evaluar caso 🩺", type="primary", use_container_width=True):
            st.session_state.hechos.update(sintomas_seleccionados)
            st.session_state.paso = 4
            st.rerun()

# ==========================================
# PASO 4: RESULTADOS Y RETROALIMENTACIÓN
# ==========================================
elif st.session_state.paso == 4:
    st.subheader("Resultado de la Evaluación")

    # Ejecutar tu motor de inferencia
    resultado = motor_inferencia(st.session_state.hechos)

    # Extraer las conclusiones desde el diccionario que devuelve tu motor
    if isinstance(resultado, dict):
        conclusiones = resultado.get("conclusiones", ())
    elif isinstance(resultado, tuple) and len(resultado) == 2:
        conclusiones, _ = resultado
    else:
        conclusiones = resultado

    if not conclusiones:
        st.warning("No se activó ninguna regla específica con los síntomas seleccionados. Revisa los datos ingresados.")
    else:
        for clave in conclusiones:
            texto = HECHOS.get(clave, clave)

            # Código de colores según el tipo de conclusión
            if "Urgencia" in clave or "Prohibir" in clave:
                st.error(f"🚨 **{clave.replace('_', ' ')}:** {texto}")
            elif "Pasos" in clave:
                st.success(f"✅ **{clave.replace('_', ' ')}:** {texto}")
            else:
                st.info(f"📋 **{clave.replace('_', ' ')}:** {texto}")

    st.divider()
    if st.button("🔄 Probar otro escenario", type="primary", use_container_width=True):
        reiniciar_simulacion()
        st.rerun()