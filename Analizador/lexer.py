import sys

# ==========================================
# CONFIGURACIÓN Y CONSTANTES
# ==========================================

# Definición de tipos de tokens para uso interno del scanner
T_KEYWORD = "PALABRA_RESERVADA"
T_ID      = "IDENTIFICADOR"
T_STRING  = "CADENA"
T_INT     = "ENTERO"
T_FLOAT   = "DECIMAL"
T_SYM     = "SIMBOLO"
T_EOF     = "EOF"

# Conjunto de palabras reservadas del lenguaje objetivo
# Se utiliza un set para optimizar la búsqueda a O(1)
RESERVADAS = {
    'public', 'private', 'protected', 'void', 'static', 'final', 
    'int', 'double', 'String', 'class', 'new', 'return', 'this', 
    'if', 'else', 'for', 'while'
}

# ==========================================
# ESTRUCTURAS DE DATOS
# ==========================================

class Token:
    """
    Representa una unidad léxica individual.
    Almacena el tipo, el valor literal (lexema) y su posición en el código fuente.
    """
    def __init__(self, tipo, lexema, fila, columna):
        self.tipo = tipo
        self.lexema = lexema
        self.fila = fila
        self.columna = columna

    def __str__(self):
        # Formato de salida estandarizado para la lista de tokens
        return f"[{self.fila}:{self.columna}] {self.tipo:.<20} {self.lexema}"

class RegistroDeSimbolos:
    """
    Tabla de símbolos encargada de almacenar los identificadores encontrados.
    Garantiza la unicidad de las entradas.
    """
    def __init__(self):
        self._datos = {} 

    def registrar(self, nombre):
        """Agrega un identificador si este no ha sido registrado previamente."""
        if nombre not in self._datos:
            self._datos[nombre] = "Identificador" 

    def obtener_reporte(self):
        """Genera una representación tabular del contenido actual de la tabla."""
        lineas = []
        lineas.append("┌──────────────────────┬────────────────┐")
        lineas.append("│ IDENTIFICADOR        │ TIPO           │")
        lineas.append("├──────────────────────┼────────────────┤")
        for nombre, tipo in self._datos.items():
            lineas.append(f"│ {nombre:<20} │ {tipo:<14} │")
        lineas.append("└──────────────────────┴────────────────┘")
        return "\n".join(lineas)

# ==========================================
# MOTOR DE ANÁLISIS LÉXICO
# ==========================================

class ScannerLexico:
    """
    Analizador léxico manual. 
    Procesa el buffer de entrada carácter por carácter.
    """
    def __init__(self, codigo):
        # Se añade un carácter centinela (\0) para simplificar el control de fin de archivo
        self.buffer = codigo + '\0' 
        self.idx = 0
        self.fila = 1
        self.col_inicio = 1
        self.simbolos = RegistroDeSimbolos()
        self.hubo_errores = False 
        
    def _char_actual(self):
        """Retorna el carácter bajo el puntero actual."""
        return self.buffer[self.idx]

    def _siguiente_char(self):
        """Lookahead: Mira el siguiente carácter sin avanzar el puntero."""
        return self.buffer[self.idx + 1]

    def _avanzar(self):
        """Consume el carácter actual y actualiza los contadores de posición."""
        char = self.buffer[self.idx]
        self.idx += 1
        if char == '\n':
            self.fila += 1
            self.col_inicio = 1
        else:
            self.col_inicio += 1
        return char

    def escanear(self):
        """
        Método principal. Recorre todo el buffer y genera la lista de tokens.
        """
        lista_tokens = []
        
        while self._char_actual() != '\0':
            char = self._char_actual()
            
            # 1. Gestión de espacios en blanco
            # Se ignoran para la generación de tokens, pero _avanzar() actualiza la posición.
            if char.isspace():
                self._avanzar()
                continue

            # 2. Gestión de comentarios (de línea y de bloque)
            if char == '/':
                if self._procesar_comentarios():
                    continue 

            # Registro de la posición inicial del token
            col_token = self.col_inicio

            # 3. Procesamiento de Identificadores y Palabras Reservadas
            if char.isalpha() or char == '_':
                lexema = self._extraer_palabra()
                # Clasificación: ¿Es palabra reservada o identificador?
                tipo = T_KEYWORD if lexema in RESERVADAS else T_ID
                
                if tipo == T_ID:
                    self.simbolos.registrar(lexema)
                
                lista_tokens.append(Token(tipo, lexema, self.fila, col_token))
                continue

            # 4. Procesamiento de Literales Numéricos
            if char.isdigit():
                lexema, es_float = self._extraer_numero()
                tipo = T_FLOAT if es_float else T_INT
                lista_tokens.append(Token(tipo, lexema, self.fila, col_token))
                continue

            # 5. Procesamiento de Cadenas de Texto
            if char == '"':
                lexema = self._extraer_cadena()
                lista_tokens.append(Token(T_STRING, lexema, self.fila, col_token))
                continue

            # 6. Procesamiento de Operadores y Símbolos
            token_simbolo = self._procesar_simbolo(col_token)
            if token_simbolo:
                lista_tokens.append(token_simbolo)
                continue

            # 7. Recuperación de Errores (Panic Mode)
            # Se reporta el error y se descarta el carácter inválido para continuar el análisis.
            print(f"!!! Error Léxico: Carácter inesperado '{char}' en línea {self.fila}, columna {col_token}")
            self.hubo_errores = True
            self._avanzar() 

        return lista_tokens

    # --- RUTINAS AUXILIARES DE EXTRACCIÓN ---

    def _procesar_comentarios(self):
        """Detecta y consume comentarios completos (//... o /*...*/)."""
        if self._siguiente_char() == '/': # Comentario de línea
            self._avanzar(); self._avanzar()
            while self._char_actual() != '\n' and self._char_actual() != '\0':
                self._avanzar()
            return True
        elif self._siguiente_char() == '*': # Comentario de bloque
            self._avanzar(); self._avanzar()
            while True:
                if self._char_actual() == '\0': break
                if self._char_actual() == '*' and self._siguiente_char() == '/':
                    self._avanzar(); self._avanzar()
                    break
                self._avanzar()
            return True
        return False

    def _extraer_palabra(self):
        inicio = self.idx
        while self._char_actual().isalnum() or self._char_actual() == '_':
            self._avanzar()
        return self.buffer[inicio : self.idx]

    def _extraer_numero(self):
        inicio = self.idx
        es_float = False
        while self._char_actual().isdigit():
            self._avanzar()
        
        # Detección de parte decimal
        if self._char_actual() == '.' and self._siguiente_char().isdigit():
            es_float = True
            self._avanzar()
            while self._char_actual().isdigit():
                self._avanzar()
                
        return self.buffer[inicio : self.idx], es_float

    def _extraer_cadena(self):
        inicio = self.idx
        self._avanzar() 
        while self._char_actual() != '"' and self._char_actual() != '\0':
            if self._char_actual() == '\\': 
                self._avanzar()
            self._avanzar()
        if self._char_actual() == '"':
            self._avanzar() 
        return self.buffer[inicio : self.idx]

    def _procesar_simbolo(self, col):
        char = self._char_actual()
        sig = self._siguiente_char()
        
        # Mapeo de operadores compuestos
        dobles = {"==": "IGUALDAD", "<=": "MENOR_IGUAL", ">=": "MAYOR_IGUAL", 
                  "++": "INCREMENTO", "--": "DECREMENTO", "+=": "MAS_IGUAL"}
        
        posible_doble = char + sig
        if posible_doble in dobles:
            self._avanzar(); self._avanzar()
            return Token(T_SYM, posible_doble, self.fila, col)
            
        # Mapeo de operadores simples
        simples = {
            '+': "SUMA", '-': "RESTA", '*': "MULT", '/': "DIV", '=': "ASIGNACION",
            '{': "LLAVE_IZQ", '}': "LLAVE_DER", '(': "PAR_IZQ", ')': "PAR_DER",
            ';': "PUNTO_COMA", '.': "PUNTO", ',': "COMA", '[': "CORCH_IZQ", ']': "CORCH_DER"
        }
        
        if char in simples:
            self._avanzar()
            return Token(T_SYM, char, self.fila, col)
            
        return None

# ==========================================
# PUNTO DE ENTRADA
# ==========================================
if __name__ == "__main__":
    # Código fuente de prueba (Caso de uso Java)
    codigo_java = """
public class PotionBrewer {
    // Ingredient costs in gold coins
    private static final double HERB_PRICE = 5.50;
    private static final int MUSHROOM_PRICE = 3;
    private String brewerName;
    private double goldCoins;
    private int potionsBrewed;

    public PotionBrewer(String name, double startingGold) {
        this.brewerName = name;
        this.goldCoins = startingGold;
        this.potionsBrewed = 0;
    }

    public static void main(String[] args) {
        PotionBrewer wizard = new PotionBrewer("Gandalf, the Wise", 100.0);
        String[] ingredients = {"Mandrake Root", "Dragon Scale", "Phoenix Feather"};

        wizard.brewHealthPotion(3, 2);  // 3 herbs, 2 mushrooms
        wizard.brewHealthPotion(5, 4);

        wizard.printStatus();
    }

    /* Brews a potion if we have enough gold */
    public void brewHealthPotion(int herbCount, int mushroomCount) {
        double totalCost = (herbCount * HERB_PRICE) + (mushroomCount * MUSHROOM_PRICE);

        if (totalCost <= this.goldCoins) {
            this.goldCoins -= totalCost;  // Deduct the cost
            this.potionsBrewed++;
            System.out.println("Success! Potion brewed for " + totalCost + " gold.");
        } else {
            System.out.println("Not enough gold! Need: " + totalCost);
        }
    }
}
    """
    
    print(">>> Iniciando Scanner Lexico...")
    
    scanner = ScannerLexico(codigo_java)
    todos_los_tokens = scanner.escanear()
    
    print("\n--- SECUENCIA DE TOKENS GENERADA ---")
    for t in todos_los_tokens:
        print(t)
        
    print("\n--- ESTADO FINAL DE LA TABLA DE SÍMBOLOS ---")
    print(scanner.simbolos.obtener_reporte())