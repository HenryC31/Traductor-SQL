from app.core.lexer.escaner_dml import escanear
from app.core.lexer.tipos_token import (
    TIPO_IDENTIFICADOR,
    TIPO_CONSTANTE,
    CODIGO_CONSTANTE_NUMERICA
)

class ParserDDL:
    def __init__(self, tokens):
        self.tokens = tokens
        self.indice = 0
        self.errores_sintacticos = []


    def _fin(self):
        return self.indice >= len(self.tokens)

    def _actual(self):
        if self._fin():
            return None
        return self.tokens[self.indice]

    def _avanzar(self):
        if not self._fin():
            self.indice += 1

    def _lexema_actual(self):
        t = self._actual()
        return None if t is None else t.lexema

    def _lexema_actual_mayus(self):
        lex = self._lexema_actual()
        return None if lex is None else str(lex).upper()

    def _registrar_error(self, descripcion, esperado=None):
        t = self._actual()
        if t is None:
            self.errores_sintacticos.append({
                "linea": -1,
                "esperado": esperado,
                "encontrado": "EOF",
                "descripcion": descripcion
            })
        else:
            self.errores_sintacticos.append({
                "linea": t.linea,
                "esperado": esperado,
                "encontrado": t.lexema,
                "descripcion": descripcion
            })

    def _esperar_lexema(self, lexema_esperado):
        if self._lexema_actual_mayus() == lexema_esperado:
            self._avanzar()
            return True

        self._registrar_error(
            f"Se esperaba '{lexema_esperado}'.",
            esperado=lexema_esperado
        )
        return False

    def _aceptar_lexema(self, lexema):
        if self._lexema_actual_mayus() == lexema:
            self._avanzar()
            return True
        return False

    def _consumir_identificador(self, descripcion="identificador"):
        t = self._actual()
        if t is not None and t.tipo == TIPO_IDENTIFICADOR:
            self._avanzar()
            return t.lexema

        self._registrar_error(f"Se esperaba {descripcion} (IDENTIFICADOR).", esperado="IDENTIFICADOR")
        return None

    def _consumir_numero(self):
        t = self._actual()
        if (
            t is not None
            and t.tipo == TIPO_CONSTANTE
            and t.codigo == CODIGO_CONSTANTE_NUMERICA
        ):
            self._avanzar()
            return t.lexema

        self._registrar_error("Se esperaba un número.", esperado="NUMERO")
        return None

    # -------------------------
    # Entrada principal
    # -------------------------
    def parsear(self):
        """
        Regresa: (arbol, errores_sintacticos)
        """
        if self._fin():
            self._registrar_error("Entrada vacía.")
            return None, self.errores_sintacticos

        arbol = None

        # Identificamos qué tipo de sentencia es
        if self._lexema_actual_mayus() == "CREATE":
            arbol = self._parsear_create_table()
        elif self._lexema_actual_mayus() == "DROP":
            arbol = self._parsear_drop_table()
        else:
            self._registrar_error("Sentencia DDL no reconocida. Se esperaba CREATE o DROP.", esperado="CREATE|DROP")
            return None, self.errores_sintacticos

        if not self._fin():
            self._registrar_error(
                f"Error de sintaxis. Se encontraron tokens inesperados después de finalizar la sentencia. ¿Pusiste un ')' de más?", 
                esperado="FIN_DE_ARCHIVO"
            )

        return arbol, self.errores_sintacticos


    def _parsear_drop_table(self):
        self._esperar_lexema("DROP")
        self._esperar_lexema("TABLE")

        nombre_tabla = self._consumir_identificador("nombre de tabla")

        if not self._aceptar_lexema(";"):
            self._registrar_error("Falta ';' al final de DROP TABLE.", esperado=";")

        return {
            "tipo": "DROP_TABLE",
            "tabla": nombre_tabla
        }

    
    def _parsear_create_table(self):
        self._esperar_lexema("CREATE")
        self._esperar_lexema("TABLE")
        nombre_tabla = self._consumir_identificador("nombre de tabla")
        self._esperar_lexema("(")
        columnas = []
        constraints = []

        while not self._fin() and self._lexema_actual_mayus() != ")":
            if self._lexema_actual_mayus() == "CONSTRAINT":
                c = self._parsear_constraint()
                if c is not None:
                    constraints.append(c)
            else:
                col = self._parsear_columna()
                if col is not None:
                    columnas.append(col)
            if self._lexema_actual_mayus() != ")":
                if not self._aceptar_lexema(","):
                    # ¡Falta la coma! Usamos tu propio sistema de errores para reportarlo sin que el programa truene.
                    self._registrar_error(
                        "Se esperaba ',' para separar las definiciones en la tabla.", 
                        esperado=","
                    )

        self._esperar_lexema(")")

        if not self._aceptar_lexema(";"):
            self._registrar_error("Falta ';' al final de CREATE TABLE.", esperado=";")

        return {
            "tipo": "CREATE_TABLE",
            "tabla": nombre_tabla,
            "columnas": columnas,
            "constraints": constraints
        }


    def _parsear_columna(self):
        nombre_columna = self._consumir_identificador("nombre de columna")

        tipo_dato = self._lexema_actual_mayus()
        if tipo_dato not in ("CHAR", "NUMERIC"):
            self._registrar_error("Se esperaba tipo de dato (CHAR o NUMERIC).", esperado="CHAR|NUMERIC")
            return None

        self._avanzar()  # consume CHAR o NUMERIC

        self._esperar_lexema("(")
        tam = self._consumir_numero()
        self._esperar_lexema(")")

        es_not_null = False
        if self._aceptar_lexema("NOT"):
            if self._esperar_lexema("NULL"):
                es_not_null = True

        return {
            "nombre": nombre_columna,
            "tipo": tipo_dato,
            "tamano": tam,
            "not_null": es_not_null
        }

    def _parsear_constraint(self):
        """
        Parsea (o al menos consume) una restricción tipo PRIMARY KEY o FOREIGN KEY.
        Usa un contador de paréntesis para no detenerse prematuramente si hay 
        paréntesis internos como en PRIMARY KEY (D#).
        """
        inicio = self.indice
        lexemas = []
        nivel_parentesis = 0  # <--- Agregamos un contador

        while self.indice < len(self.tokens):
            lex = str(self.tokens[self.indice].lexema)
            
            # Subimos el nivel si abrimos paréntesis
            if lex == "(":
                nivel_parentesis += 1
            # Lo bajamos si cerramos
            elif lex == ")":
                # Si el nivel es 0, significa que este es el paréntesis 
                # que cierra toda la tabla. ¡Aquí sí nos detenemos!
                if nivel_parentesis == 0:
                    break
                nivel_parentesis -= 1

            # Nos detenemos en la coma SOLO si no estamos dentro de unos paréntesis
            if lex == "," and nivel_parentesis == 0:
                break
                
            # Nos detenemos en el punto y coma por seguridad
            if lex == ";":
                break

            lexemas.append(lex)
            self.indice += 1

        return {
            "tipo": "CONSTRAINT",
            "raw": " ".join(lexemas),
            "inicio": inicio
         }
    