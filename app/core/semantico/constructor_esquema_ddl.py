def construir_esquema(arboles_ddl):
    # Construye un esquema a partir de los árboles DDL generados por el analizador sintáctico.
    esquema = {}

    if not arboles_ddl:
        return esquema

    for arbol in arboles_ddl:
        if not arbol or arbol.get("tipo") != "CREATE_TABLE":
            continue

        nombre_tabla = arbol.get("tabla")
        lista_columnas = arbol.get("columnas", [])

        if not nombre_tabla:
            continue

        columnas = []
        for col in lista_columnas:
            if isinstance(col, dict) and col.get("nombre"):
                columnas.append(col["nombre"])

        esquema[nombre_tabla] = columnas

    return esquema