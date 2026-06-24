# tipos_token.py
# Definición de tipos y códigos de tokens
# Proyecto: Traductor SQL
# Análisis Léxico

# =========================
# TIPOS GENERALES DE TOKEN
# =========================

TIPO_RESERVADA = 1
TIPO_IDENTIFICADOR = 4
TIPO_DELIMITADOR = 5
TIPO_CONSTANTE = 6
TIPO_RELACIONAL = 8


# =========================
# PALABRAS RESERVADAS (DML / DDL)
# lexema : código
# =========================

PALABRAS_RESERVADAS = {
    "SELECT": 10,
    "FROM": 11,
    "WHERE": 12,
    "AND": 14,

    "CREATE": 16,
    "TABLE": 17,
    "CHAR": 18,
    "NUMERIC": 19,
    "NOT": 20,
    "NULL": 21,
    "CONSTRAINT": 22,
    "KEY": 23,
    "PRIMARY": 24,
    "FOREIGN": 25,
    "REFERENCES": 26,

    "INSERT": 27,
    "INTO": 28,
    "VALUES": 29,

    "UPDATE": 30,
    "SET": 31,
    "DELETE": 32
}


# =========================
# DELIMITADORES
# =========================


DELIMITADORES = {
    ",": 50,
    ".": 51,
    "(": 52,
    ")": 53,
    "'": 54,
    ";": 55,
    "*": 56  
}

# =========================
# OPERADORES RELACIONALES
# =========================

OPERADORES_RELACIONALES = {
    "=": 83,
    "<": 84,
    ">": 85,
    "<=": 86,
    ">=": 87,
    "<>": 88
}


# =========================
# CONSTANTES
# =========================
# 61 → numérica
# 62 → alfanumérica (texto)
CODIGO_CONSTANTE_NUMERICA = 61
CODIGO_CONSTANTE_ALFANUMERICA = 62


# =========================
# IDENTIFICADORES
# =========================
CODIGO_IDENTIFICADOR = 401
