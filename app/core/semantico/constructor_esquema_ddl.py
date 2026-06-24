# constructor_esquema_ddl.py
# Construye un esquema simple (tabla -> lista de columnas) a partir de árboles DDL

def construir_esquema(arboles_ddl):
    """
    arboles_ddl: lista de dicts (salida de ParserDDL por sentencia)
                cada dict esperado tipo:
                {
                  "tipo": "CREATE_TABLE",
                  "tabla": "ALUMNOS",
                  "columnas": [
                      {"nombre": "A#", ...},
                      {"nombre": "ANOMBRE", ...},
                  ],
                  ...
                }

    Regresa:
      esquema = {
        "ALUMNOS": ["A#", "ANOMBRE", ...],
        ...
      }
    """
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