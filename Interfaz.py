#Instrucciones de ejecución en terminal:
#   1. Instalar dependencia: python -m pip install streamlit
#   2. Ejecutar aplicación: python -m streamlit run Interfaz.py
# 1. IMPORTACIÓN DE LIBRERÍAS Y MÓDULOS PROPIOS
import os                                          
import streamlit as st                             
from Base_Conocimiento import HECHOS               
from Motor_inferencia import motor_inferencia      
# Define los metadatos de la pestaña del navegador y centra el contenido en pantalla
st.set_page_config(
    page_title="Simulador de Primeros Auxilios",
    page_icon="🩺",
    layout="centered"
)
# 3. FUNCIONES AUXILIARES Y GESTIÓN DE ESTADO
def mostrar_imagen_segura(ruta, ancho=None):
    """
    Carga y renderiza una imagen en la interfaz solo si el archivo existe en el disco.
    Evita que la aplicación arroje un FileNotFoundError si aún no se agregan los recursos visuales.
    Parámetros:
        ruta (str): Ruta relativa o absoluta del archivo de imagen.
        ancho (int, opcional): Ancho fijo en píxeles. Si es None, se ajusta al ancho del contenedor.
    """
    if os.path.exists(ruta):
        if ancho:
            st.image(ruta, width=ancho)
        else:
            st.image(ruta, use_container_width=True)
def reiniciar_simulacion():
    """
    Restablece las variables de sesión (st.session_state) a sus valores iniciales
    para comenzar una nueva simulación desde el Paso 1.
    """
    st.session_state.paso = 1                      # Controla la pantalla/etapa actual del flujo (Pasos 1 al 4)
    st.session_state.hechos = {}                   # Diccionario booleano que almacena las respuestas del usuario
    st.session_state.lesion_seleccionada = None    # Almacena la categoría elegida en el Paso 2


# Inicialización del estado de sesión en la primera carga de la página
# Streamlit re-ejecuta todo el script tras cada clic; session_state conserva los datos entre recargas
if "paso" not in st.session_state:
    reiniciar_simulacion()
# 4. ENCABEZADO Y AVISO LEGAL/EDUCATIVO
# Divide el encabezado en dos columnas proporcionales (1 parte para logo, 4 para título)
col_logo, col_titulo = st.columns([1, 4])
with col_logo:
    mostrar_imagen_segura("imagenes/logo.png", ancho=90)
with col_titulo:
    st.title("Simulador de Primeros Auxilios")
    st.caption("Sistema Experto de Entrenamiento Preventivo — Equipo #9 (ITE)")
# Cuadro informativo destacado para delimitar el alcance académico del software
st.info(
    "**Aviso educativo:** Esta herramienta es únicamente para capacitación y simulación. "
    "No sustituye la atención médica profesional ni debe usarse durante una emergencia real."
)
st.divider()  # Línea horizontal separadora
# 5. FLUJO PRINCIPAL DE LA SIMULACIÓN (MÁQUINA DE ESTADOS POR PASOS)
# PASO 1: FILTRO DE SEGURIDAD Y SIGNOS VITALES (TRIAGE INICIAL)
if st.session_state.paso == 1:
    st.subheader("Paso 1: Evaluación de Escena y Signos Vitales")
    # Pregunta filtro inicial mediante botones de opción única (Radio buttons)
    existen_heridos = st.radio(
        "¿Existen personas heridas o lesionadas en el lugar?",
        options=[True, False],
        format_func=lambda x: "Sí" if x else "No",  # Muestra "Sí"/"No" en UI, pero guarda True/False
        horizontal=True
    )
    # Valores por defecto en caso de que no existan heridos
    respirando = True
    perdida_consciencia = False
    # Si hay heridos, se despliegan las preguntas críticas de soporte vital básico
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
    # Botón de avance hacia el siguiente estado
    if st.button("Continuar ➔", type="primary", use_container_width=True):
        # Guarda los primeros hechos en la memoria de sesión
        st.session_state.hechos = {
            "Existen_Heridos": existen_heridos,
            "Persona_Respirando": respirando,
            "Perdida_Consciencia": perdida_consciencia,
        }
        # Poda de árbol de decisión: si no hay heridos o hay riesgo vital inmediato (paro/inconsciencia),
        # omite los pasos 2 y 3 y salta directamente al diagnóstico de urgencia (Paso 4)
        if not existen_heridos or not respirando or perdida_consciencia:
            st.session_state.paso = 4
        else:
            st.session_state.paso = 2
            
        st.rerun()  # Fuerza la recarga inmediata de la interfaz para mostrar el nuevo paso
# PASO 2: SELECCIÓN DEL TIPO DE LESIÓN
elif st.session_state.paso == 2:
    st.subheader("Paso 2: Selecciona el tipo de lesión observada")
    st.write("Elige la categoría que mejor describa el escenario simulado:")
    # Crea 3 tarjetas verticales (columnas iguales) para cada categoría de lesión
    col1, col2, col3 = st.columns(3)
    # Tarjeta 1: Quemadura
    with col1:
        mostrar_imagen_segura("imagenes/quemadura.png")
        st.markdown("**🔥 Quemadura**")
        st.caption("Por calor, fuego, agua caliente o vapor.")
        if st.button("Seleccionar Quemadura", use_container_width=True):
            st.session_state.lesion_seleccionada = "Quemadura"
            # Actualiza los hechos asegurando exclusión mutua entre tipos de lesión
            st.session_state.hechos.update({"Quemadura": True, "Corte": False, "Traumatismo": False})
            st.session_state.paso = 3
            st.rerun()
    # Tarjeta 2: Corte / Herida
    with col2:
        mostrar_imagen_segura("imagenes/corte.png")
        st.markdown("**🩹 Corte / Herida**")
        st.caption("Herida abierta con sangrado activo.")
        if st.button("Seleccionar Corte", use_container_width=True):
            st.session_state.lesion_seleccionada = "Corte"
            st.session_state.hechos.update({"Quemadura": False, "Corte": True, "Traumatismo": False})
            st.session_state.paso = 3
            st.rerun()
    # Tarjeta 3: Traumatismo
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
    # Botón de retroceso para corregir respuestas del Paso 1
    if st.button("⬅ Volver al Paso 1"):
        st.session_state.paso = 1
        st.rerun()
# PASO 3: CHECKLIST DE SÍNTOMAS ESPECÍFICOS (ADQUISICIÓN DE HECHOS DETALLADOS)
elif st.session_state.paso == 3:
    lesion = st.session_state.lesion_seleccionada
    st.subheader(f"Paso 3: Signos y síntomas ({lesion})")
    st.write("Marca todas las características que observe el simulador en la lesión:")
    # Diccionario temporal para recolectar los valores booleanos de las casillas de verificación
    sintomas_seleccionados = {}
    # Renderizado condicional de síntomas según la lesión elegida en el Paso 2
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
    # Botones de navegación inferior (regresar o procesar inferencia)
    col_izq, col_der = st.columns(2)
    with col_izq:
        if st.button("⬅ Cambiar tipo de lesión", use_container_width=True):
            st.session_state.paso = 2
            st.rerun()     
    with col_der:
        if st.button("Evaluar caso 🩺", type="primary", use_container_width=True):
            # Fusiona los síntomas específicos con los hechos previos y avanza a resultados
            st.session_state.hechos.update(sintomas_seleccionados)
            st.session_state.paso = 4
            st.rerun()
# PASO 4: INFERENCIA, RESULTADOS Y RETROALIMENTACIÓN
elif st.session_state.paso == 4:
    st.subheader("Resultado de la Evaluación")
    # Invoca al motor de inferencia enviando la base de hechos acumulada en la sesión
    resultado = motor_inferencia(st.session_state.hechos)
    # Normaliza la estructura de salida del motor (soporta dict, tupla de 2 elementos o iterable)
    if isinstance(resultado, dict):
        conclusiones = resultado.get("conclusiones", ())
    elif isinstance(resultado, tuple) and len(resultado) == 2:
        conclusiones, _ = resultado
    else:
        conclusiones = resultado
    # Manejo de caso borde: ninguna regla de la base de conocimiento se disparó
    if not conclusiones:
        st.warning("No se activó ninguna regla específica con los síntomas seleccionados. Revisa los datos ingresados.")
    else:
        # Itera sobre cada conclusión inferida y la muestra con jerarquía visual semántica
        for clave in conclusiones:
            # Traduce la clave interna usando el diccionario HECHOS (si no existe, usa la clave misma)
            texto = HECHOS.get(clave, clave)
            titulo_limpio = clave.replace('_', ' ')
            # Clasificación por código de colores según la gravedad o naturaleza de la conclusión:
            if "Urgencia" in clave or "Prohibir" in clave:
                # Rojo (Alerta crítica o contraindicación peligrosa)
                st.error(f"🚨 **{titulo_limpio}:** {texto}")
            elif "Pasos" in clave:
                # Verde (Protocolo de actuación recomendado)
                st.success(f"✅ **{titulo_limpio}:** {texto}")
            else:
                # Azul (Diagnóstico informativo o clasificación de la lesión)
                st.info(f"📋 **{titulo_limpio}:** {texto}")
    st.divider()
    # Botón para limpiar la sesión y reiniciar el ciclo completo
    if st.button("🔄 Probar otro escenario", type="primary", use_container_width=True):
        reiniciar_simulacion()
        st.rerun()