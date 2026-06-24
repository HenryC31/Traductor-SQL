# orquestador_ddl.py
# Orquestador simple DDL: separa sentencias y ejecuta ParserDDL

from app.core.parser.parser_ddl import ParserDDL


def separar_por_sentencias(tokens):
    """
    Divide tokens en sentencias usando ';' como separador.
    Regresa: lista de listas de tokens.
    """
    sentencias = []
    sentencia_actual = []

    for token in tokens:
        sentencia_actual.append(token)
        if token.lexema == ";":
            sentencias.append(sentencia_actual)
            sentencia_actual = []

    if sentencia_actual:
        sentencias.append(sentencia_actual)

    return sentencias


def parsear_sentencias_ddl(tokens):
    """
    Recibe tokens (salida del lexer) y parsea cada sentencia DDL.
    Regresa:
      [
        {"arbol": ..., "errores_sintacticos": [...]},
        ...
      ]
    """
    resultados = []
    sentencias = separar_por_sentencias(tokens)

    for tokens_sentencia in sentencias:
        parser = ParserDDL(tokens_sentencia)
        arbol, errores = parser.parsear()

        resultados.append({
            "arbol": arbol,
            "errores_sintacticos": errores
        })

    return resultados