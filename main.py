from app.core.diagnostico.orquestador_general import ejecutar_sql_completo

def main():
    # Sentencia SQL de prueba
    texto_sql = """
    CREATE TABLE DEPARTAMENTOS(
    D# CHAR(2) NOT NULL,
    DNOMBRE CHAR(6) NOT NULL
    CONSTRAINT PK_DEPARTAMENTOS PRIMARY KEY (D#)
    );
    CREATE TABLE CARRERAS(
    C# CHAR(2) NOT NULL,
    CNOMBRE CHAR(3) NOT NULL,
    VIGENCIA CHAR(4) NOT NULL,
    SEMESTRES NUMERIC(2) NOT NULL,
    D# CHAR(2) NOT NULL,
    CONSTRAINT PK_CARRERAS PRIMARY KEY (C#),
    CONSTRAINT FK_CARRERAS FOREIGN KEY (D#) REFERENCES DEPARTAMENTOS(D#)
    );
    CREATE TABLE ALUMNOS(
    A# CHAR(2) NOT NULL,
    ANOMBRE CHAR(20) NOT NULL,
    GENERACION CHAR(4) NOT NULL,
    SEXO CHAR(1) NOT NULL,
    C# CHAR(2) NOT NULL,
    CONSTRAINT PK_ALUMNOS PRIMARY KEY(A#),
    CONSTRAINT FK_ALUMNOS FOREIGN KEY(C#)REFERENCES CARRERAS(C#)
    );
    CREATE TABLE MATERIAS(
    M# CHAR(2) NOT NULL,
    MNOMBRE CHAR(6) NOT NULL,
    CREDITOS NUMERIC(2) NOT NULL,
    C# CHAR(2) NOT NULL,
    CONSTRAINT PK_MATERIAS PRIMARY KEY (M#),
    CONSTRAINT FK_MATERIAS FOREIGN KEY (C#) REFERENCES CARRERAS(C#)
    );
    CREATE TABLE PROFESORES(
    P# CHAR(2) NOT NULL,
    PNOMBRE CHAR(20) NOT NULL,
    EDAD NUMERIC(2) NOT NULL,
    SEXO CHAR(1)NOT NULL,
    ESP CHAR(4) NOT NULL,
    GRADO CHAR(3) NOT NULL,
    D# CHAR(2) NOT NULL,
    CONSTRAINT PK_PROFESORES PRIMARY KEY (P#),
    CONSTRAINT FK_PROFESORES FOREIGN KEY (D#) REFERENCES DEPARTAMENTOS(D#)
    );
    CREATE TABLE INSCRITOS(
    R# CHAR(3) NOT NULL,
    A# CHAR(2) NOT NULL,
    M# CHAR(2) NOT NULL,
    P# CHAR(2) NOT NULL,

    TURNO CHAR(1) NOT NULL,
    SEMESTRE CHAR(6) NOT NULL,
    CALIFICACION NUMERIC(3) NOT NULL,
    CONSTRAINT PK_INSCRITOS PRIMARY KEY (R#),
    CONSTRAINT FK_INSCRITOS_01 FOREIGN KEY (A#) REFERENCES ALUMNOS(A#),
    CONSTRAINT FK_INSCRITOS_02 FOREIGN KEY (M#) REFERENCES MATERIAS(M#),
    CONSTRAINT FK_INSCRITOS_03 FOREIGN KEY (P#) REFERENCES PROFESORES(P#)
    );
    """

    # Orquestador General: Ejecuta el análisis léxico, sintáctico y semántico
    resultado = ejecutar_sql_completo(texto_sql)

    # Imprimimos el Reporte Léxico 
    print("\n--- REPORTE LÉXICO (ESCÁNER) ---")
    errores_lex = resultado.get("errores_lexicos", [])
    if errores_lex:
        print("Errores Léxicos:")
        for err in errores_lex:
            print(f"   Línea {err['linea']} | Símbolo desconocido: '{err['lexema']}' -> {err['descripcion']}")
    else:
        print("Análisis Limpio")

    print(f"\n   -> Identificadores encontrados: {list(resultado.get('identificadores', {}).keys())}")
    print(f"   -> Constantes encontradas: {list(resultado.get('constantes', {}).keys())}")

    # Si hay errores léxicos, el orquestador se detiene
    if errores_lex:
        return

    # Imprimimos el Reporte Sintáctico y Semántico
    print("\n--- REPORTE SINTÁCTICO Y SEMÁNTICO ---")
    
    # Revisamos las oraciones DDL (Los CREATE o DROP)
    errores_sintacticos_ddl = []
    for ddl in resultado.get("ddl", []):
        if ddl.get("errores_sintacticos"):
            errores_sintacticos_ddl.extend(ddl["errores_sintacticos"])

    # Revisamos las oraciones DML (Los SELECT o INSERT)
    errores_sintacticos_dml = []
    errores_semanticos_dml = []
    for dml in resultado.get("dml", []):
        if dml.get("errores_sintacticos"):
            errores_sintacticos_dml.extend(dml["errores_sintacticos"])
        if dml.get("errores_semanticos"):
            errores_semanticos_dml.extend(dml["errores_semanticos"])

    # Mostramos los errores si es que hubo
    if errores_sintacticos_ddl or errores_sintacticos_dml:
        print("Errores Sintácticos:")
        for err in errores_sintacticos_ddl + errores_sintacticos_dml:
            print(f"   Línea {err['linea']} | Esperaba: {err['esperado']} | Encontró: '{err['encontrado']}'")
    else:
        print("Análisis Sintáctico Limpio")

    if errores_semanticos_dml:
        print("\nErrores Semánticos:")
        for err in errores_semanticos_dml:
            print(f"   Tipo: {err['tipo']} | Detalles: {err['descripcion']}")
    elif not errores_sintacticos_dml and not errores_sintacticos_ddl:
        print("Análisis Semántico Limpio")

    # Mostramos el esquema registrado en memoria
    print("\n--- ESQUEMA REGISTRADO EN MEMORIA ---")
    esquema = resultado.get("esquema", {})
    if esquema:
        for tabla, columnas in esquema.items():
            print(f"   Tabla: {tabla} -> Columnas: {columnas}")
    else:
        print("No se registró ninguna tabla válida.")

if __name__ == "__main__":
    main()