# Analizador Léxico 

**Autor:** Luis Gonzalez  
**Carné:** 23353  
**Universidad del Valle de Guatemala**

---

## Descripción

Este es un **Analizador Léxico** (también conocido como Scanner) implementado en Python. Su función principal es procesar código fuente estilo Java y descomponerlo en unidades léxicas llamadas **tokens**.

El análisis léxico representa la primera fase en el proceso de compilación, donde se identifican los elementos básicos del lenguaje: palabras reservadas, identificadores, literales numéricos, cadenas de texto y símbolos.

---

## Estructura

```
Compiladores/
├── lexer.py          # Archivo principal del analizador léxico
└── README.md         # Documentación
```

---

## Funcionamiento

El scanner realiza un recorrido **carácter por carácter** sobre el código fuente, construyendo tokens conforme avanza. A continuación se describen los componentes principales:

### 1. Tipos de Tokens Reconocidos

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| `PALABRA_RESERVADA` | Palabras con significado especial en el lenguaje | `public`, `void`, `if`, `while` |
| `IDENTIFICADOR` | Nombres definidos por el programador | `miVariable`, `contador` |
| `CADENA` | Literales de texto entre comillas | `"Hola Mundo"` |
| `ENTERO` | Literales numéricos sin parte decimal | `42`, `100`, `0` |
| `DECIMAL` | Literales numéricos con parte decimal | `3.14`, `2.5` |
| `SIMBOLO` | Operadores y delimitadores | `+`, `-`, `{`, `}`, `;` |

### 2. Palabras Reservadas Soportadas

El analizador reconoce las siguientes palabras reservadas del lenguaje:

```
public, private, protected, void, static, final, 
int, double, String, class, new, return, this, 
if, else, for, while
```

### 3. Operadores y Símbolos

**Operadores simples:**
- Aritméticos: `+`, `-`, `*`, `/`
- Asignación: `=`
- Delimitadores: `{`, `}`, `(`, `)`, `[`, `]`, `;`, `.`, `,`

**Operadores compuestos:**
- `==` → Igualdad
- `<=` → Menor o igual
- `>=` → Mayor o igual
- `++` → Incremento
- `--` → Decremento
- `+=` → Suma y asignación

---

## Ejecución

### Requisitos
- Python 3.x

### Instrucciones

Ejecutar el siguiente comando en la terminal:

```bash
python lexer.py
```

El programa incluye un código de prueba por defecto que permite visualizar el funcionamiento del scanner.

---

## Salida del Programa

El analizador genera dos tipos de salida:

### 1. Secuencia de Tokens

Lista de tokens encontrados con su posición en el código fuente:

```
>>> Iniciando Scanner Lexico...

--- SECUENCIA DE TOKENS GENERADA ---
[2:5] PALABRA_RESERVADA... public
[2:12] PALABRA_RESERVADA... void
[2:17] IDENTIFICADOR....... printStatus
[2:28] SIMBOLO............. (
[2:29] SIMBOLO............. )
...
```

### 2. Tabla de Símbolos

Registro de identificadores únicos encontrados:

```
--- ESTADO FINAL DE LA TABLA DE SÍMBOLOS ---
┌──────────────────────┬────────────────┐
│ IDENTIFICADOR        │ TIPO           │
├──────────────────────┼────────────────┤
│ printStatus          │ Identificador  │
│ System               │ Identificador  │
│ out                  │ Identificador  │
└──────────────────────┴────────────────┘
```

---

## Arquitectura del Código

El código está organizado en las siguientes clases:

### Clase `Token`
Representa una unidad léxica con los atributos:
- **tipo:** Categoría del token
- **lexema:** Valor textual del token
- **fila y columna:** Ubicación en el código fuente

### Clase `RegistroDeSimbolos`
Implementa la **tabla de símbolos** para almacenar identificadores únicos. Esta estructura es utilizada en fases posteriores del compilador.

### Clase `ScannerLexico`
Motor principal del analizador con los siguientes métodos:
- `_char_actual()` → Obtiene el carácter actual
- `_avanzar()` → Avanza al siguiente carácter
- `_procesar_comentarios()` → Ignora comentarios `//` y `/* */`
- `_extraer_palabra()` → Extrae identificadores y palabras reservadas
- `_extraer_numero()` → Extrae literales numéricos
- `_extraer_cadena()` → Extrae cadenas de texto
- `_procesar_simbolo()` → Identifica operadores y símbolos

---

## Características Principales

1. **Manejo de comentarios:** Soporta comentarios de línea (`//`) y de bloque (`/* */`).

2. **Recuperación de errores:** Implementa el modo "Panic Mode" para continuar el análisis tras encontrar caracteres no reconocidos.

3. **Tabla de símbolos:** Mantiene un registro de identificadores únicos para uso en fases posteriores.

4. **Seguimiento de posición:** Cada token registra su ubicación exacta (línea y columna) en el código fuente.

---

## Personalización

Para analizar código diferente, modificar la variable `codigo_java` al final del archivo `lexer.py`:

```python
codigo_java = """
// Código a analizar
public class MiClase {
    int numero = 42;
}
"""
Luis Gonzalez 