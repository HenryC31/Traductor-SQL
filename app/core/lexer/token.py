# token.py
# Estructura de datos para un Token del análisis léxico

class Token:
    def __init__(self, numero, linea, lexema, tipo, codigo):
        self.numero = numero      # No.
        self.linea = linea        # Línea
        self.lexema = lexema      # TOKEN (texto encontrado)
        self.tipo = tipo          # Tipo (1,4,5,6,8...)
        self.codigo = codigo      # Código (10, 50, 401, 61...)

    def como_fila(self):
        """
        Devuelve el token como una fila para mostrarlo en una tabla.
        Orden esperado: No, Línea, TOKEN, Tipo, Código
        """
        return [self.numero, self.linea, self.lexema, self.tipo, self.codigo]

    def __repr__(self):
        return f"Token(No={self.numero}, Linea={self.linea}, Token='{self.lexema}', Tipo={self.tipo}, Codigo={self.codigo})"
