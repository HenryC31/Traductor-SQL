# Valida un árbol DML (SELECT / INSERT) contra un esquema dado.
def validar_dml(arbol_dml, esquema):
    lista_errores_semanticos = []

    if arbol_dml is None:
        lista_errores_semanticos.append({
            "tipo": "SEMANTICO",
            "descripcion": "No hay árbol DML para validar (arbol_dml es None)."
        })
        return lista_errores_semanticos

    tipo = arbol_dml.get("tipo")

    if tipo == "SELECT":
        _validar_select(arbol_dml, esquema, lista_errores_semanticos)
    elif tipo == "INSERT":
        _validar_insert(arbol_dml, esquema, lista_errores_semanticos)
    else:
        lista_errores_semanticos.append({
            "tipo": "SEMANTICO",
            "descripcion": f"Tipo DML no soportado en semántico: {tipo}"
        })

    return lista_errores_semanticos

#Valida un árbol SELECT contra un esquema dado.
def _validar_select(arbol, esquema, errores):
    tabla = arbol.get("from")
    columnas = arbol.get("columnas", [])
    where = arbol.get("where")

    # Verificamos que la tabla exista en el esquema
    if tabla not in esquema:
        errores.append({
            "tipo": "TABLA_NO_EXISTE",
            "descripcion": f"La tabla '{tabla}' no existe en el esquema."
        })
        return

    columnas_tabla = set(esquema[tabla])

    # Validamos las columnas solicitadas en SELECT
    if columnas != ["*"]:
        for col in columnas:
            if col not in columnas_tabla:
                errores.append({
                    "tipo": "COLUMNA_NO_EXISTE",
                    "descripcion": f"La columna '{col}' no existe en la tabla '{tabla}'."
                })

    # Validamos la cláusula WHERE si existe
    if where:
        izq = where.get("izquierda")
        der = where.get("derecha")

        if izq and izq not in columnas_tabla:
            errores.append({
                "tipo": "COLUMNA_NO_EXISTE",
                "descripcion": f"La columna '{izq}' no existe en la tabla '{tabla}' (en WHERE)."
            })
        if isinstance(der, str) and der in columnas_tabla:
            return  
        if _parece_identificador(der) and der not in columnas_tabla:
            errores.append({
                "tipo": "IDENTIFICADOR_NO_VALIDO",
                "descripcion": f"'{der}' no es columna válida de '{tabla}' en WHERE."
            })

# Valida un árbol INSERT contra un esquema dado.
def _validar_insert(arbol, esquema, errores):
    tabla = arbol.get("into")
    columnas = arbol.get("columnas", [])
    valores = arbol.get("valores", [])

    # Verificamos que la tabla exista en el esquema
    if tabla not in esquema:
        errores.append({
            "tipo": "TABLA_NO_EXISTE",
            "descripcion": f"La tabla '{tabla}' no existe en el esquema."
        })
        return

    columnas_tabla = set(esquema[tabla])

    # Validamos las columnas especificadas en el INSERT
    for col in columnas:
        if col not in columnas_tabla:
            errores.append({
                "tipo": "COLUMNA_NO_EXISTE",
                "descripcion": f"La columna '{col}' no existe en la tabla '{tabla}'."
            })

    # Validamos que no haya columnas repetidas en el INSERT
    if len(columnas) != len(set(columnas)):
        errores.append({
            "tipo": "COLUMNAS_REPETIDAS",
            "descripcion": f"Hay columnas repetidas en INSERT sobre '{tabla}'."
        })

    # Validamos la coincidencia entre columnas y valores
    if len(columnas) != len(valores):
        errores.append({
            "tipo": "CANTIDAD_NO_COINCIDE",
            "descripcion": f"Columnas ({len(columnas)}) y valores ({len(valores)}) no coinciden en INSERT."
        })

# Verifica si un texto parece un identificador válido
def _parece_identificador(texto):
    if not isinstance(texto, str) or texto == "":
        return False
    for c in texto:
        if c.isalpha() or c in "_#":
            return True
    return False