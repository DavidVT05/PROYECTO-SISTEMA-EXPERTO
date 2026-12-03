# 1. IMPORTACIÓN DE LA BASE DE CONOCIMIENTO
from Base_Conocimiento import REGLAS_PRODUCCION  # Conjunto de reglas SI (condiciones) -> ENTONCES (conclusiones)
# 2. FUNCIÓN PRINCIPAL DEL MOTOR DE INFERENCIA
def motor_inferencia(hechos_iniciales, reglas=REGLAS_PRODUCCION):
    # INICIALIZACIÓN DE ESTRUCTURAS DE ESTADO

    memoria_trabajo = dict(hechos_iniciales)  # Copia local de los hechos para no mutar el diccionario original
    reglas_disparadas = ()                    # Tupla inmutable para registrar reglas ya ejecutadas (evita bucles)
    conclusiones_acumuladas = ()              # Tupla que almacena todas las conclusiones generadas en el proceso
    hubo_cambios = True                       # Bandera de control para el ciclo de inferencia iterativa
    # CICLO DE ENCADENAMIENTO HACIA ADELANTE (FORWARD CHAINING)
    # Se repite mientras en la iteración anterior se haya disparado al menos una regla nueva,
    # permitiendo que las conclusiones de una regla activen las condiciones de reglas posteriores.
    while hubo_cambios:
        # Guarda el conteo de reglas activadas antes de recorrer toda la base de reglas
        cantidad_previa = len(reglas_disparadas)
        for regla in reglas:
            id_regla = regla["id"]
            # Evaluación de disparo (Pattern Matching):
            # 1. La regla no debe haberse disparado previamente (refracción).
            # 2. Todas las condiciones de la regla deben coincidir exactamente con la memoria de trabajo.
            cumple = (
                id_regla not in reglas_disparadas
                and all(
                    memoria_trabajo.get(hecho) == valor_esperado
                    for hecho, valor_esperado in regla["condiciones"].items()
                )
            )
            # Actualización sin ramificación explícita (branchless) indexando tuplas con el booleano `cumple`:
            # Si cumple == False (índice 0): se seleccionan estructuras vacías ({} o ()), sin alterar el estado.
            # Si cumple == True  (índice 1): se agregan las conclusiones como True, el ID de la regla y sus textos.
            nuevos_hechos = ({}, dict.fromkeys(regla["conclusiones"], True))[cumple]
            memoria_trabajo.update(nuevos_hechos)
            reglas_disparadas = reglas_disparadas + ((), (id_regla,))[cumple]
            conclusiones_acumuladas = conclusiones_acumuladas + ((), tuple(regla["conclusiones"]))[cumple]
        # Verifica si el tamaño de reglas_disparadas creció; si no hubo nuevas activaciones, termina el ciclo
        hubo_cambios = len(reglas_disparadas) > cantidad_previa
    # CONSTRUCCIÓN Y RETORNO DEL RESULTADO
    return {
        "memoria_trabajo": memoria_trabajo,
        "reglas_disparadas": reglas_disparadas,
        # dict.fromkeys elimina conclusiones duplicadas si múltiples reglas infirieron lo mismo,
        # manteniendo el orden cronológico en el que fueron deducidas
        "conclusiones": tuple(dict.fromkeys(conclusiones_acumuladas))
    }