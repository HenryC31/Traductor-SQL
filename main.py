from app.core.diagnostico.orquestador_general import ejecutar_sql_completo
from app.core.lexer.escaner_dml import escanear
from app.core.parser.parser_ddl import ParserDDL

def imprimir_reporte(reporte):
    print("\n================= REPORTE =================")

    # 1) Léxico
    print("\n--- ERRORES LEXICOS ---")
    if reporte["errores_lexicos"]:
        for e in reporte["errores_lexicos"]:
            print(e)
    else:
        print("[]")

    # Si hubo errores léxicos, no seguimos (así lo definimos en el orquestador)
    if reporte["errores_lexicos"]:
        return

    # 2) DDL
    print("\n--- DDL ---")
    if not reporte["ddl"]:
        print("No se detectaron sentencias DDL.")
    else:
        for i, r in enumerate(reporte["ddl"], start=1):
            print(f"\nDDL Sentencia {i}")
            print("Arbol:", r.get("arbol"))
            print("Errores sintacticos:", r.get("errores_sintacticos", []))

    # 3) Esquema
    print("\n--- ESQUEMA CONSTRUIDO ---")
    print(reporte.get("esquema", {}))

    # 4) DML
    print("\n--- DML ---")
    if not reporte["dml"]:
        print("No se detectaron sentencias DML.")
    else:
        for i, r in enumerate(reporte["dml"], start=1):
            print(f"\nDML Sentencia {i}")
            print("Arbol:", r.get("arbol"))
            print("Errores sintacticos:", r.get("errores_sintacticos", []))
            print("Errores semanticos:", r.get("errores_semanticos", []))

    # 5) Desconocidas
    if "sentencias_desconocidas" in reporte:
        print("\n--- SENTENCIAS DESCONOCIDAS ---")
        for s in reporte["sentencias_desconocidas"]:
            print(s)

    print("\n==========================================\n")


if __name__ == "__main__":
    # Nuestro SQL de prueba con la coma faltante a propósito
    sql_prueba = """
    CREATE TABLE DEPARTAMENTOS(
    D# CHAR(2) NOT NULL,
    DNOMBRE CHAR(6) NOT NULL.
    CONSTRAINT PK_DEPARTAMENTOS PRIMARY KEY (D#));
    """
    
    # 1. Capa Léxica
    tokens, identificadores, constantes, errores_lexicos = escanear(sql_prueba)
    
    if errores_lexicos:
        print("=== ERRORES LÉXICOS ===")
        for e in errores_lexicos:
            print(e)
    else:
        print("Léxico OK. Pasando al Parser...\n")
        
        # 2. Capa Sintáctica (Parser)
        # Le entregamos al parser la lista limpia de tokens
        parser = ParserDDL(tokens)
        arbol, errores_sintacticos = parser.parsear()
        
        if errores_sintacticos:
            print("=== ERRORES SINTÁCTICOS ENCONTRADOS ===")
            for e in errores_sintacticos:
                print(f"Línea {e['linea']}: {e['descripcion']} (Encontrado: '{e['encontrado']}')")
        else:
            print("¡Sintaxis perfecta!")
            print("Árbol generado:", arbol)