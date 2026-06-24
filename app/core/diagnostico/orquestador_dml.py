# orquestador_dml.py
# Orquestador simple DML: separa sentencias por ';' y ejecuta ParserDML

from app.core.parser.parser_dml import ParserDML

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


def parsear_sentencias_dml(tokens):
    """
    Recibe tokens (salida del lexer) y parsea cada sentencia DML.
    Regresa una lista de resultados:
      [
        {"arbol": ..., "errores_sintacticos": [...]},
        ...
      ]
    """
    resultados = []
    sentencias = separar_por_sentencias(tokens)

    for tokens_sentencia in sentencias:
        parser = ParserDML(tokens_sentencia)
        arbol, errores = parser.parsear()
        resultados.append({
            "arbol": arbol,
            "errores_sintacticos": errores
        })

    return resultados
