ESPACO = {' ', '\n', '\f', '\r', '\t', '\v'}

PALAVRAS_RESERVADAS = {
    'class', 'else', 'fi', 'if', 'in', 'inherits', 
    'isvoid', 'let', 'loop', 'pool', 'then', 'while', 
    'case', 'esac', 'new', 'of', 'not'
}

SIMBOLOS_UNICOS = {
    '+': 'MAIS', 
    '-': 'MENOS', 
    '*': 'MULT', 
    '/': 'DIV',
    '~': 'NEG', 
    '(': 'LPAREN', 
    ')': 'RPAREN', 
    ':': 'DOISP',
    ';': 'PONTOV', 
    ',': 'VIRG', 
    '.': 'PONTO', 
    '@': 'ARROBA',
    '{': 'LCHAVE', 
    '}': 'RCHAVE'   
}

class Token:
    def __init__(self, tipo, valor, linha):
        self.tipo = tipo    
        self.valor = valor  
        self.linha = linha   

    def __str__(self):
        valor_visivel = self.valor.replace('\n', '\\n').replace('\t', '\\t')
        return f"Linha {self.linha:3} | {self.tipo:15} | {valor_visivel}"


class LexicoCool:
    def __init__(self, codigo_fonte):
        self.codigo = codigo_fonte
        self.pos = 0
        self.linha = 1

    def _espiar(self, n=0):
        if self.pos + n < len(self.codigo):
            return self.codigo[self.pos+n]
        return None
    
    def _avancar(self):
        caractere = self.codigo[self.pos]
        
        self.pos += 1

        if caractere == '\n':
            self.linha += 1

        return caractere
    
    def _proximo_token(self):
        erro_comentario = self._pular_vazios_e_comentarios()

        if erro_comentario:
            return erro_comentario

        if self.pos >= len(self.codigo):
            return None

        caractere = self._espiar()

        if caractere == '"':
            return self._ler_string()
        
        if caractere.isdigit():
            return self._ler_inteiro()
        
        if caractere.isalpha():
            return self._ler_identificador()
        
        if caractere in  ('<', '='):
            return self._tratar_simbolo_composto()
        
        if caractere in SIMBOLOS_UNICOS:
            return self._tratar_simbolo_unico()
        
        return self._tratar_erro()

    def _ler_inteiro(self):
        acumulador = ""

        while self._espiar() and self._espiar().isdigit():
            acumulador += self._avancar()
        return Token("INT_CONST", acumulador, self.linha)
    
    def _ler_identificador(self):
        acumulador = ""

        while self._espiar() and (self._espiar().isalpha() or self._espiar().isalnum() or self._espiar() == '_'):
            acumulador += self._avancar()
        
        palavra_minuscula = acumulador.lower()

        # Tratar true e false
        if palavra_minuscula in ('true', 'false'):
            if acumulador[0].islower():
                return Token("BOOL_CONST", palavra_minuscula, self.linha)
    
        # Verificar se é uma palavra reservada
        if palavra_minuscula in PALAVRAS_RESERVADAS:
            return Token(palavra_minuscula.upper(), palavra_minuscula, self.linha)

        # Se não for palavra reservada é id
        if acumulador[0].isupper():
            return Token("TYPEID", acumulador, self.linha)
        else:
            return Token("OBJECTID", acumulador, self.linha)

    def _tratar_simbolo_composto(self):
        caractere = self._espiar()

        if caractere == '<':
            self._avancar()

            if self._espiar() == '-':
                self._avancar()
                return Token("ATRIBUICAO", "<-", self.linha)
            
            elif self._espiar() == '=':
                self._avancar()
                return Token("MENORIGUAL", "<=", self.linha)
            
            else:
                return Token("MENOR", "<", self.linha)

        if caractere == '=':
            self._avancar() 
            if self._espiar() == '>':
                self._avancar()
                return Token("SETACASE", "=>", self.linha)
            
            else:
                return Token("IGUAL", "=", self.linha)

    #Token Simples

    def _tratar_simbolo_unico(self):
        caractere = self._espiar()

        token = SIMBOLOS_UNICOS[caractere]
        self._avancar()
        return Token(token, caractere, self.linha)
              

    def _tratar_erro(self):
        caractere = self._espiar()

        print(Token("NÂO DEFINIDO", caractere, self.linha))
        self._avancar()
        return self._proximo_token()
    
    def _ler_string(self):
        self._avancar() # Consome a aspa inicial
        acumulador = ""
        
        while True:
            caractere = self._espiar()
            
            if caractere is None:
                return Token("ERRO", "EOF em constante de string", self.linha)
            
            if caractere == '\0':
                self._avancar() 
                return Token("ERRO", "String contém caractere nulo", self.linha)
            
            if caractere == '"':
                self._avancar()
                return Token("STR_CONST", acumulador, self.linha)
            
            if caractere == '\\':
                self._avancar() 
                proximo = self._espiar()
                
                if proximo == 'n':
                    acumulador += '\n'
                    self._avancar()
                elif proximo == 't':
                    acumulador += '\t'
                    self._avancar()
                elif proximo == 'b':
                    acumulador += '\b'
                    self._avancar()
                elif proximo == 'f':
                    acumulador += '\f'
                    self._avancar()
                elif proximo == '\n':
                    acumulador += self._avancar() 
                elif proximo is None:
                    continue 
                else:
                    acumulador += self._avancar()
            
            elif caractere == '\n':
                # O manual diz que isso é um erro e para a leitura da string
                return Token("ERRO", "String não terminada", self.linha)
            
            else:
                acumulador += self._avancar()

    def _pular_vazios_e_comentarios(self):
        while self.pos < len(self.codigo):
            char = self._espiar()
            
            if char in ESPACO:
                self._avancar()
                continue

            limpou = self._limpar_comentario()

            if limpou == "EOF_ERRO":
                return Token("ERRO", "EOF em comentário de bloco", self.linha)
            if limpou:
                continue
            break

        return None

    def _limpar_comentario(self):
        caractere = self._espiar()

        # Comentário de Linha "--"
        
        if caractere == '-' and self._espiar(1) == '-':
            self._avancar()
            self._avancar()

            while self._espiar() is not None and self._espiar() != '\n':
                self._avancar()

            return True

        # Comentário de Bloco (* ... *)

        if caractere == '(' and self._espiar(1) == '*':
            self._avancar() 
            self._avancar()
            
            #Para tratar o comentário aninhado
            nivel = 1

            while nivel > 0:
                proximo = self._espiar()
                
                if proximo is None:
                    return "EOF_ERRO" 
                
                if proximo == '(' and self._espiar(1) == '*':
                    self._avancar() 
                    self._avancar()
                    nivel += 1


                elif proximo == '*' and self._espiar(1) == ')':
                    self._avancar()
                    self._avancar()
                    nivel -= 1
                else:
                    self._avancar()
            return True

        return False 

# if __name__ == "__main__":
#     with open('exemplos/hello.cl', 'r') as arquivo:
#         codigo = arquivo.read()

#     lexer = LexicoCool(codigo)
    
#     print(f"{'LINHA':<9} | {'TIPO':<15} | {'VALOR'}")
#     print("-" * 45)
    
#     while True:
#         t = lexer._proximo_token()
#         if not t: break
#         print(t)