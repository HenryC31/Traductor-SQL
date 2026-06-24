# semantico_dml.py
# Validador semántico DML (SELECT / INSERT) contra un esquema simple

def validar_dml(arbol_dml, esquema):
    """
    arbol_dml: dict del ParserDML
    esquema: dict[str, list[str]]
        ejemplo:
        {
          "ALUMNOS": ["A#", "ANOMBRE"],
          "CARRERAS": ["C#", "CNOMBRE"]
        }

    Regresa: lista_errores_semanticos (lista de dicts)
    """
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


def _validar_select(arbol, esquema, errores):
    tabla = arbol.get("from")
    columnas = arbol.get("columnas", [])
    where = arbol.get("where")

    # 1) Tabla existe
    if tabla not in esquema:
        errores.append({
            "tipo": "TABLA_NO_EXISTE",
            "descripcion": f"La tabla '{tabla}' no existe en el esquema."
        })
        return  # sin tabla no podemos validar columnas

    columnas_tabla = set(esquema[tabla])

    # 2) Columnas existen (si no es '*')
    if columnas != ["*"]:
        for col in columnas:
            if col not in columnas_tabla:
                errores.append({
                    "tipo": "COLUMNA_NO_EXISTE",
                    "descripcion": f"La columna '{col}' no existe en la tabla '{tabla}'."
                })

    # 3) WHERE (si existe)
    if where:
        izq = where.get("izquierda")
        der = where.get("derecha")

        if izq and izq not in columnas_tabla:
            errores.append({
                "tipo": "COLUMNA_NO_EXISTE",
                "descripcion": f"La columna '{izq}' no existe en la tabla '{tabla}' (en WHERE)."
            })

        # derecha puede ser constante o identificador
        # si es identificador y no está en la tabla -> error
        if isinstance(der, str) and der in columnas_tabla:
            return  # ok, es columna válida
        # si es constante (ej. 'HENRY' o 10) no hacemos nada
        # pero si parece identificador (letras / # / _) y no está, lo marcamos
        if _parece_identificador(der) and der not in columnas_tabla:
            errores.append({
                "tipo": "IDENTIFICADOR_NO_VALIDO",
                "descripcion": f"'{der}' no es columna válida de '{tabla}' en WHERE."
            })


def _validar_insert(arbol, esquema, errores):
    tabla = arbol.get("into")
    columnas = arbol.get("columnas", [])
    valores = arbol.get("valores", [])

    # 1) Tabla existe
    if tabla not in esquema:
        errores.append({
            "tipo": "TABLA_NO_EXISTE",
            "descripcion": f"La tabla '{tabla}' no existe en el esquema."
        })
        return

    columnas_tabla = set(esquema[tabla])

    # 2) Columnas existen
    for col in columnas:
        if col not in columnas_tabla:
            errores.append({
                "tipo": "COLUMNA_NO_EXISTE",
                "descripcion": f"La columna '{col}' no existe en la tabla '{tabla}'."
            })

    # 3) Columnas repetidas
    if len(columnas) != len(set(columnas)):
        errores.append({
            "tipo": "COLUMNAS_REPETIDAS",
            "descripcion": f"Hay columnas repetidas en INSERT sobre '{tabla}'."
        })

    # 4) Coincidencia columnas/valores (también puede estar en sintáctico, aquí refuerza)
    if len(columnas) != len(valores):
        errores.append({
            "tipo": "CANTIDAD_NO_COINCIDE",
            "descripcion": f"Columnas ({len(columnas)}) y valores ({len(valores)}) no coinciden en INSERT."
        })


def _parece_identificador(texto):
    if not isinstance(texto, str) or texto == "":
        return False
    # Si trae letras o símbolos típicos de id, lo consideramos id
    for c in texto:
        if c.isalpha() or c in "_#":
            return True
    return False