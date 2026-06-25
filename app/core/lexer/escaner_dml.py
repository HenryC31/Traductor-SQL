from .token import Token
from .tipos_token import (
    PALABRAS_RESERVADAS,
    DELIMITADORES,
    TIPO_RESERVADA,
    TIPO_IDENTIFICADOR,
    TIPO_DELIMITADOR,
    TIPO_CONSTANTE,
    CODIGO_CONSTANTE_NUMERICA,
    CODIGO_CONSTANTE_ALFANUMERICA,
    CODIGO_IDENTIFICADOR,
    OPERADORES_RELACIONALES,
    TIPO_RELACIONAL
)

def escanear(texto_sql):
    tokens = []
    tabla_identificadores = {}
    tabla_constantes = {}
    errores_lexicos = []

    linea_actual = 1
    contador_tokens = 1
    indice = 0
    longitud = len(texto_sql)

    # Bucle principal para recorrer el texto SQL
    while indice < longitud:
        caracter = texto_sql[indice]

        # Salto de línea
        if caracter == "\n":
            linea_actual += 1
            indice += 1
            continue

        # Espacios
        if caracter.isspace():
            indice += 1
            continue

        # Operadores relacionales (<=, >=, <>, =, <, >)
        siguiente = texto_sql[indice + 1] if indice + 1 < longitud else ""
        # Verificamos si es un operador de dos caracteres
        dos = caracter + siguiente
        if dos in OPERADORES_RELACIONALES:
            tokens.append(
                Token(
                    contador_tokens,
                    linea_actual,
                    dos,
                    TIPO_RELACIONAL,
                    OPERADORES_RELACIONALES[dos]
                )
            )
            contador_tokens += 1
            indice += 2
            continue

        # Si no es un operador de dos caracteres, revisamos si es uno de un solo carácter    
        if caracter in OPERADORES_RELACIONALES:
            tokens.append(
                Token(
                    contador_tokens,
                    linea_actual,
                    caracter,
                    TIPO_RELACIONAL,
                    OPERADORES_RELACIONALES[caracter]
                )
            )
            contador_tokens += 1
            indice += 1
            continue


        # Constantes alfanuméricas entre comillas
        if caracter == "'":
            indice += 1
            valor = ""
            linea_inicio = linea_actual

            while indice < longitud and texto_sql[indice] != "'":
                if texto_sql[indice] == "\n":
                    errores_lexicos.append({
                        "linea": linea_inicio,
                        "lexema": valor,
                        "descripcion": "Constante entre comillas contiene salto de linea o comilla sin cerrar."
                    })
                    linea_actual += 1
                valor += texto_sql[indice]
                indice += 1

            # Si llegamos al final sin comilla de cierre
            if indice >= longitud:
                errores_lexicos.append({
                    "linea": linea_inicio,
                    "lexema": "'" + valor,
                    "descripcion": "Comilla simple sin cerrar."
                })
                break

            # Consumimos la comilla de cierre
            indice += 1
            tokens.append(
                Token(
                    contador_tokens,
                    linea_inicio,
                    valor,
                    TIPO_CONSTANTE,
                    CODIGO_CONSTANTE_ALFANUMERICA
                )
            )
            tabla_constantes[valor] = CODIGO_CONSTANTE_ALFANUMERICA
            contador_tokens += 1
            continue

        # Delimitadores
        if caracter in DELIMITADORES:
            tokens.append(
                Token(
                    contador_tokens,
                    linea_actual,
                    caracter,
                    TIPO_DELIMITADOR,
                    DELIMITADORES[caracter]
                )
            )
            contador_tokens += 1
            indice += 1
            continue


        # Constantes numéricas
        if caracter.isdigit():
            numero = ""

            while indice < longitud and texto_sql[indice].isdigit():
                numero += texto_sql[indice]
                indice += 1

            tokens.append(
                Token(
                    contador_tokens,
                    linea_actual,
                    numero,
                    TIPO_CONSTANTE,
                    CODIGO_CONSTANTE_NUMERICA
                )
            )
            tabla_constantes[numero] = CODIGO_CONSTANTE_NUMERICA
            contador_tokens += 1
            continue

        # Palabras reservadas o identificadores
        if caracter.isalpha():
            palabra = ""
            
            while indice < longitud and (texto_sql[indice].isalnum() or texto_sql[indice] in "_#"):
                palabra += texto_sql[indice]
                indice += 1

            palabra_mayuscula = palabra.upper()

            # Reservada
            if palabra_mayuscula in PALABRAS_RESERVADAS:
                tokens.append(
                    Token(
                        contador_tokens,
                        linea_actual,
                        palabra_mayuscula,
                        TIPO_RESERVADA,
                        PALABRAS_RESERVADAS[palabra_mayuscula]
                    )
                )
            # Identificador
            else:
                tokens.append(
                    Token(
                        contador_tokens,
                        linea_actual,
                        palabra,
                        TIPO_IDENTIFICADOR,
                        CODIGO_IDENTIFICADOR
                    )
                )
                tabla_identificadores[palabra] = CODIGO_IDENTIFICADOR

            contador_tokens += 1
            continue

        # Carácter inválido
        errores_lexicos.append({
            "linea": linea_actual,
            "lexema": caracter,
            "descripcion": "Caracter invalido en el analisis lexico."
        })
        indice += 1

    return tokens, tabla_identificadores, tabla_constantes, errores_lexicos
