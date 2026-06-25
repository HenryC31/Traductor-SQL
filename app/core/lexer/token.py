class Token:
    def __init__(self, numero, linea, lexema, tipo, codigo):
        self.numero = numero      # No.
        self.linea = linea        # Línea
        self.lexema = lexema      # TOKEN (texto encontrado)
        self.tipo = tipo          # Tipo
        self.codigo = codigo      # Código

    def como_fila(self):
        # Devuelve una lista con los atributos del token, útil para reportes o tablas.
        return [self.numero, self.linea, self.lexema, self.tipo, self.codigo]

    def __repr__(self):
        # Representación legible del token, útil para depuración.
        return f"Token(No={self.numero}, Linea={self.linea}, Token='{self.lexema}', Tipo={self.tipo}, Codigo={self.codigo})"
