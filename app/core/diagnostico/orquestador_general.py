
from app.core.lexer.escaner_dml import escanear
from app.core.diagnostico.orquestador_ddl import separar_por_sentencias, parsear_sentencias_ddl
from app.core.diagnostico.orquestador_dml import parsear_sentencias_dml
from app.core.semantico.constructor_esquema_ddl import construir_esquema
from app.core.semantico.semantico_dml import validar_dml


def _tipo_sentencia(tokens_sentencia):
    #Classifica la sentencia como DDL, DML o DESCONOCIDA según el primer token
    if not tokens_sentencia:
        return "DESCONOCIDA"

    primera = str(tokens_sentencia[0].lexema).upper()

    if primera in ("CREATE", "DROP"):
        return "DDL"
    if primera in ("SELECT", "INSERT"):
        return "DML"

    return "DESCONOCIDA"


def ejecutar_sql_completo(texto_sql):
    # Ejecuta el proceso completo de análisis de SQL: léxico, sintáctico y semántico.
    tokens, tabla_ids, tabla_const, errores_lex = escanear(texto_sql)

    resultado = {
        "errores_lexicos": errores_lex,
        "tokens": tokens,
        "identificadores": tabla_ids,
        "constantes": tabla_const,
        "ddl": [],
        "dml": [],
        "esquema": {},
    }

    # Si hay errores léxicos, detenemos el proceso y regresamos el resultado parcial
    if errores_lex:
        return resultado

    # Separar tokens por sentencias
    sentencias = separar_por_sentencias(tokens)

    # Separar sentencias DDL y DML
    tokens_ddl = []
    tokens_dml = []
    sentencias_desconocidas = []

    for s in sentencias:
        tipo = _tipo_sentencia(s)
        if tipo == "DDL":
            tokens_ddl.append(s)
        elif tipo == "DML":
            tokens_dml.append(s)
        else:
            sentencias_desconocidas.append(s)

    for s in tokens_ddl:
        r = parsear_sentencias_ddl(s) 
        # parsear_sentencias_ddl devuelve una lista
        if r:
            resultado["ddl"].append(r[0])

    # Construir esquema a partir de árboles DDL
    arboles_ddl = [r["arbol"] for r in resultado["ddl"] if r.get("arbol")]
    esquema = construir_esquema(arboles_ddl)
    resultado["esquema"] = esquema

    # Parsear DML + Semántico DML
    for s in tokens_dml:
        r = parsear_sentencias_dml(s)
        if not r:
            continue
        r0 = r[0]

        arbol_dml = r0.get("arbol")
        errores_sin = r0.get("errores_sintacticos", [])

        errores_sem = []
        if arbol_dml and not errores_sin:
            errores_sem = validar_dml(arbol_dml, esquema)

        resultado["dml"].append({
            "arbol": arbol_dml,
            "errores_sintacticos": errores_sin,
            "errores_semanticos": errores_sem
        })

    # Reportar sentencias desconocidas
    if sentencias_desconocidas:
        resultado["sentencias_desconocidas"] = [
            [t.lexema for t in s] for s in sentencias_desconocidas
        ]

    return resultado