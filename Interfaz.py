# Instrucciones de ejecución en terminal:
#   1. Instalar dependencia: python -m pip install streamlit
#   2. Ejecutar aplicación: python -m streamlit run Interfaz.py
# 1. IMPORTACIÓN DE LIBRERÍAS Y MÓDULOS PROPIOS
import streamlit as st
from Base_Conocimiento import HECHOS, PREGUNTAS_POR_LESION
from Motor_inferencia import motor_inferencia
# 2. CONFIGURACIÓN GLOBAL DE LA PÁGINA
# Define los metadatos de la pestaña del navegador y centra el diseño en pantalla
st.set_page_config(
    page_title="Simulador de Primeros Auxilios",
    layout="centered"
)
# 3. FUNCIONES AUXILIARES Y GESTIÓN DE ESTADO DE SESIÓN
def reiniciar_simulacion():
    """
    Restablece las variables almacenadas en la memoria de sesión (st.session_state)
    a sus valores iniciales para comenzar una nueva evaluación desde el Paso 1.
    """
    st.session_state.paso = 1                      # Controla la etapa actual del flujo (Pasos 1 al 4)
    st.session_state.hechos = {}                   # Diccionario booleano con las evidencias recolectadas
    st.session_state.lesion_seleccionada = None    # Almacena la categoría de lesión elegida en el Paso 2
# Inicialización en la primera carga de la aplicación:
# Streamlit re-ejecuta el script completo tras cada interacción; session_state conserva los datos
if "paso" not in st.session_state:
    reiniciar_simulacion()
# 4. ENCABEZADO Y AVISO LEGAL / EDUCATIVO
st.title("Simulador de Primeros Auxilios")
st.caption("Sistema Experto de Entrenamiento Preventivo – Equipo #9 (ITE)")
# Cuadro informativo destacado para delimitar el alcance académico del sistema
st.info(
    "**Aviso educativo:** Esta herramienta es únicamente para capacitación y simulación. "
    "No sustituye la atención médica profesional ni debe usarse durante una emergencia real."
)
st.divider()  # Línea horizontal separadora
# 5. FLUJO PRINCIPAL DE LA SIMULACIÓN (MÁQUINA DE ESTADOS POR PASOS)
# PASO 1: EVALUACIÓN DE ESCENA Y SIGNOS VITALES (TRIAGE INICIAL)
if st.session_state.paso == 1:
    st.subheader("Paso 1: Evaluación de Escena y Signos Vitales")
    # Pregunta filtro inicial mediante botones de opción única (Radio buttons)
    existen_heridos = st.radio(
        "¿Existen personas heridas o lesionadas en el lugar?",
        options=[True, False],
        format_func=lambda x: "Sí" if x else "No",  # Muestra texto legible, pero almacena booleano
        horizontal=True
    )
    # Valores por defecto asumidos cuando no existen personas heridas
    respirando = True
    perdida_conciencia = False
    # Si existen heridos, se despliegan las preguntas críticas de soporte vital básico
    if existen_heridos:
        respirando = st.radio(
            "¿La persona accidentada está respirando normalmente?",
            options=[True, False],
            format_func=lambda x: "Sí" if x else "No",
            horizontal=True
        )
        perdida_conciencia = st.radio(
            "¿La persona perdió el conocimiento o está desorientada?",
            options=[False, True],
            format_func=lambda x: "Sí" if x else "No",
            horizontal=True
        )
    # Botón de avance hacia la siguiente etapa
    if st.button("Continuar ➔", type="primary", use_container_width=True):
        # Registra los hechos iniciales usando exactamente las claves de Base_Conocimiento.py
        st.session_state.hechos = {
            "Existen_Heridos": existen_heridos,
            "Persona_Respirando": respirando,
            "Perdida_Conciencia": perdida_conciencia,
        }
        # Poda de árbol de decisión: si la escena no tiene heridos o existe riesgo vital inmediato
        # (paro respiratorio o inconsciencia), omite los pasos 2 y 3 y salta directo al Paso 4
        if not existen_heridos or not respirando or perdida_conciencia:
            st.session_state.paso = 4
        else:
            st.session_state.paso = 2
        st.rerun()  # Recarga inmediata de la interfaz para renderizar el nuevo paso
# PASO 2: SELECCIÓN DE LA CATEGORÍA DE LESIÓN
elif st.session_state.paso == 2:
    st.subheader("Paso 2: Selecciona el tipo de lesión observada")
    st.write("Elige la categoría que mejor describa el escenario simulado:")
    # Divide la vista en 3 columnas iguales para presentar las categorías de lesión
    col1, col2, col3 = st.columns(3)
    # Opción 1: Quemadura
    with col1:
        st.markdown("**🔥 Quemadura**")
        st.caption("Por calor, fuego, agua caliente o vapor.")
        if st.button("Seleccionar Quemadura", use_container_width=True):
            st.session_state.lesion_seleccionada = "Quemadura"
            # Garantiza exclusión mutua entre tipos de lesión en la base de hechos
            st.session_state.hechos.update({"Quemadura": True, "Corte": False, "Traumatismo": False})
            st.session_state.paso = 3
            st.rerun()
    # Opción 2: Corte / Herida
    with col2:
        st.markdown("**🩹 Corte / Herida**")
        st.caption("Herida abierta con sangrado activo.")
        if st.button("Seleccionar Corte", use_container_width=True):
            st.session_state.lesion_seleccionada = "Corte"
            st.session_state.hechos.update({"Quemadura": False, "Corte": True, "Traumatismo": False})
            st.session_state.paso = 3
            st.rerun()
    # Opción 3: Traumatismo
    with col3:
        st.markdown("**🦴 Traumatismo**")
        st.caption("Caída, golpe fuerte o torcedura.")
        if st.button("Seleccionar Traumatismo", use_container_width=True):
            st.session_state.lesion_seleccionada = "Traumatismo"
            st.session_state.hechos.update({"Quemadura": False, "Corte": False, "Traumatismo": True})
            st.session_state.paso = 3
            st.rerun()
    st.divider()
    # Botón de retroceso para modificar respuestas del Paso 1
    if st.button("⬅ Volver al Paso 1"):
        st.session_state.paso = 1
        st.rerun()
# PASO 3: ADQUISICIÓN DE SIGNOS Y SÍNTOMAS ESPECÍFICOS (PREGUNTAS SÍ / NO)
elif st.session_state.paso == 3:
    lesion = st.session_state.lesion_seleccionada
    st.subheader(f"Paso 3: Signos y síntomas ({lesion})")
    st.write("Responde Sí o No a cada observación clínica sobre la lesión:")
    # Genera dinámicamente una pregunta binaria (Sí/No) por cada hecho asociado a la lesión
    # Mantiene la lógica proposicional booleana (True/False) sin condicionales por lesión
    sintomas_seleccionados = {}
    for clave in PREGUNTAS_POR_LESION[lesion]:
        sintomas_seleccionados[clave] = st.radio(
            f"¿{HECHOS[clave]}?",
            options=[False, True],
            format_func=lambda x: "Sí" if x else "No",
            horizontal=True,
            key=f"radio_{clave}"
        )
    st.divider()
    # Barra inferior de navegación (regresar al Paso 2 o ejecutar inferencia)
    col_izq, col_der = st.columns(2)
    with col_izq:
        if st.button("⬅ Cambiar tipo de lesión", use_container_width=True):
            st.session_state.paso = 2
            st.rerun()
    with col_der:
        if st.button("Evaluar caso 🩺", type="primary", use_container_width=True):
            # Incorpora los hechos afirmados/negados a la memoria de trabajo y avanza a resultados
            st.session_state.hechos.update(sintomas_seleccionados)
            st.session_state.paso = 4
            st.rerun()
# PASO 4: EJECUCIÓN DEL MOTOR DE INFERENCIA Y PRESENTACIÓN DE RESULTADOS
elif st.session_state.paso == 4:
    st.subheader("Resultado de la Evaluación")
    # Invoca al motor de inferencia enviando el diccionario completo de hechos recolectados
    resultado = motor_inferencia(st.session_state.hechos)
    # Extrae la lista/tupla de conclusiones soportando salida tipo diccionario, tupla o lista
    if isinstance(resultado, dict):
        conclusiones = resultado.get("conclusiones", ())
    elif isinstance(resultado, tuple) and len(resultado) == 2:
        conclusiones, _ = resultado
    else:
        conclusiones = resultado
    # Caso borde: ninguna regla de producción cumplió el 100% de sus condiciones
    if not conclusiones:
        st.warning("No se activó ninguna regla específica con los síntomas seleccionados. Revisa los datos ingresados.")
    else:
        # Recorre cada conclusión inferida y la renderiza con código de colores semántico
        for clave in conclusiones:
            # Obtiene la descripción clínica desde el diccionario maestro HECHOS
            texto = HECHOS.get(clave, clave)
            titulo_limpio = clave.replace('_', ' ')

            if "Urgencia" in clave or "Prohibir" in clave:
                # Rojo: Alerta de emergencia vital o contraindicación crítica (Regla de Oro)
                st.error(f"🚨 **{titulo_limpio}:** {texto}")
            elif "Pasos" in clave:
                # Verde: Protocolo secuencial de primeros auxilios recomendado
                st.success(f"✅ **{titulo_limpio}:** {texto}")
            else:
                # Azul: Clasificación diagnóstica o estado general de la escena
                st.info(f"📋 **{titulo_limpio}:** {texto}")
    st.divider()
    # Botón para limpiar la memoria de sesión y reiniciar una nueva simulación
    if st.button("🔄 Probar otro escenario", type="primary", use_container_width=True):
        reiniciar_simulacion()
        st.rerun()