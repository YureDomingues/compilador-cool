from analise_lexica import LexicoCool
import sys

class ErroSintatico:
    def __init__(self, linha, token_esperado, token_encontrado):
        self.linha = linha
        self.token_esperado = token_esperado
        self.token_encontrado = token_encontrado

    def __str__(self):
        if self.linha == -1:
            return f"Erro EOF: aguardava o token '{self.token_esperado}', mas chegou ao final do arquivo."
        else:
            return f"Erro linha {self.linha}: esperava o token '{self.token_esperado}', mas recebeu '{self.token_encontrado}'."

class SintaticoCool:
    def __init__(self, lexer):
        self.lexer = lexer
        self.token_atual = self.lexer._proximo_token()
        self.erros = []

    def _registrar_erro(self, esperado):
        if self.token_atual:
            erro = ErroSintatico(self.token_atual.linha, esperado, self.token_atual.tipo)
        else:
            erro = ErroSintatico(-1, esperado, 'EOF')

        print("\n--- ERRO SINTÁTICO ENCONTRADO ---")
        print(erro)
        print("A compilação foi interrompida.")
        sys.exit(1) 

    def _consumir(self, tipo_esperado):
        if self.token_atual and self.token_atual.tipo == tipo_esperado:
            self.token_atual = self.lexer._proximo_token()
            return True
        else:
            self._registrar_erro(tipo_esperado)

            if self.token_atual is not None:
                self.token_atual = self.lexer._proximo_token()
            return False
        
    # program ::= [[class; ]]+
    def analisar_program(self):
        self.analisar_class()
        self._consumir('PONTOV')

        while self.token_atual is not None:
            self.analisar_class()
            self._consumir('PONTOV')

    # class ::= class TYPE [inherits TYPE] { [[feature; ]]∗ }
    def analisar_class(self):
        self._consumir('CLASS')
        self._consumir('TYPEID')

        if self.token_atual and self.token_atual.tipo == 'INHERITS':
            self._consumir('INHERITS')
            self._consumir('TYPEID')


        self._consumir('LCHAVE')
        
        while self.token_atual and self.token_atual.tipo != 'RCHAVE':
            self.analisar_feature()
            self._consumir('PONTOV')

        self._consumir('RCHAVE')

    # feature ::= ID( [ formal [[, formal]]∗ ] ) : TYPE { expr }
    #           | ID : TYPE [ <- expr ]

    def analisar_feature(self):
        self._consumir('OBJECTID')

        if self.token_atual and self.token_atual.tipo == 'LPAREN':
            self._consumir('LPAREN')
            
            if self.token_atual.tipo != 'RPAREN':
                self.analisar_formal()

                while self.token_atual and self.token_atual.tipo == 'VIRG':
                    self._consumir('VIRG')
                    self.analisar_formal()

            self._consumir('RPAREN')
            self._consumir('DOISP')
            self._consumir('TYPEID')
            self._consumir('LCHAVE')
            self.analisar_expr()
            self._consumir('RCHAVE')

        else:
            self._consumir('DOISP')
            self._consumir('TYPEID')

            if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                self._consumir('ATRIBUICAO')
                self.analisar_expr()
    
    # formal ::= ID:TYPE
    def analisar_formal(self):
        self._consumir('OBJECTID')
        self._consumir('DOISP')
        self._consumir('TYPEID')

    def analisar_expr(self):
        return self.analisar_not()
    
    def analisar_not(self):
        if self.token_atual and self.token_atual.tipo == 'NOT':
            self._consumir('NOT')
            self.analisar_not() 
        else:
            self.analisar_comparacao()

    def analisar_comparacao(self):
        self.analisar_soma()
        while self.token_atual and self.token_atual.tipo in ['MENOR', 'MENORIGUAL', 'IGUAL']:
            self._consumir(self.token_atual.tipo)
            self.analisar_soma()

    def analisar_mult(self):
        self.analisar_unario_forte()
        while self.token_atual and self.token_atual.tipo in ['MULT', 'DIV']:
            self._consumir(self.token_atual.tipo)
            self.analisar_unario_forte()
    
    def analisar_soma(self):
        self.analisar_mult() 
        while self.token_atual and self.token_atual.tipo in ['MAIS', 'MENOS']:
            self._consumir(self.token_atual.tipo)
            self.analisar_mult() 

    def analisar_unario_forte(self):
        if self.token_atual and self.token_atual.tipo in ['ISVOID', 'NEG']:
            self._consumir(self.token_atual.tipo)
            self.analisar_unario_forte() 
        else:
            self.analisar_dispatch()

    def analisar_base(self):
        if self.token_atual is None: return

        # ID <- expr
        # ou
        # ID( [ expr [[, expr]]∗ ] )
        # ou
        # ID
        if self.token_atual and self.token_atual.tipo == 'OBJECTID':
            self._consumir('OBJECTID')
            
            if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                self._consumir('ATRIBUICAO')
                self.analisar_expr()
            elif self.token_atual and self.token_atual.tipo == 'LPAREN':
                self._consumir('LPAREN')

                if self.token_atual and self.token_atual.tipo != 'RPAREN':
                    self.analisar_expr()
                    while self.token_atual and self.token_atual.tipo == 'VIRG':
                        self._consumir('VIRG')
                        self.analisar_expr()

                self._consumir('RPAREN')

        # if expr then expr else expr fi
        elif self.token_atual and self.token_atual.tipo == 'IF':
            self._consumir('IF')
            self.analisar_expr()
            self._consumir('THEN')
            self.analisar_expr()
            self._consumir('ELSE')
            self.analisar_expr()
            self._consumir('FI')

        # { [[expr; ]]+ }
        elif self.token_atual and self.token_atual.tipo == 'LCHAVE':
            self._consumir('LCHAVE')

            self.analisar_expr()
            self._consumir('PONTOV')

            while self.token_atual and self.token_atual.tipo != 'RCHAVE':
                self.analisar_expr()
                self._consumir('PONTOV')

            self._consumir('RCHAVE')

        # let ID : TYPE [ <- expr ] [[, ID : TYPE [ <- expr ]]]∗ in expr
        elif self.token_atual and self.token_atual.tipo == 'LET':
            self._consumir('LET')
            self._consumir('OBJECTID')
            self._consumir('DOISP')
            self._consumir('TYPEID')

            if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                self._consumir('ATRIBUICAO')
                self.analisar_expr()

            while self.token_atual and self.token_atual.tipo == 'VIRG':
                self._consumir('VIRG')
                self._consumir('OBJECTID')
                self._consumir('DOISP')
                self._consumir('TYPEID')

                if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                    self._consumir('ATRIBUICAO')
                    self.analisar_expr()
                
            self._consumir('IN')
            self.analisar_expr()

        # case expr of [[ID : TYPE => expr; ]]+ esac
        elif self.token_atual and self.token_atual.tipo == 'CASE':
            self._consumir('CASE')
            self.analisar_expr()
            self._consumir('OF')
            
            self._consumir('OBJECTID')
            self._consumir('DOISP')
            self._consumir('TYPEID')
            self._consumir('SETACASE')
            self.analisar_expr()
            
            while self.token_atual and self.token_atual.tipo == 'PONTOV':
                self._consumir('PONTOV')
                self._consumir('OBJECTID')
                self._consumir('DOISP')
                self._consumir('TYPEID')
                self._consumir('SETACASE')
                self.analisar_expr()

            self._consumir('ESAC')
    
        # while expr loop expr pool
        elif self.token_atual and self.token_atual.tipo == 'WHILE':
            self._consumir('WHILE')
            self.analisar_expr()
            self._consumir('LOOP')
            self.analisar_expr()            
            self._consumir('POOL')

        # new TYPE
        elif self.token_atual and self.token_atual.tipo == 'NEW':
            self._consumir('NEW')
            self._consumir('TYPEID')



        
        # true e false
        elif self.token_atual and self.token_atual.tipo == 'BOOL_CONST':
            self._consumir('BOOL_CONST')

        # (expr)
        elif self.token_atual and self.token_atual.tipo == 'LPAREN':
            self._consumir('LPAREN')
            self.analisar_expr()
            self._consumir('RPAREN')

        # int
        elif self.token_atual and self.token_atual.tipo == 'INT_CONST':
            self._consumir('INT_CONST')

        # string
        elif self.token_atual and self.token_atual.tipo == 'STR_CONST':
            self._consumir('STR_CONST')
        
    def analisar_dispatch(self):
        self.analisar_base()

        while self.token_atual and self.token_atual.tipo in ['PONTO', 'ARROBA']:
            
            # @TYPEID
            if self.token_atual.tipo == 'ARROBA':
                self._consumir('ARROBA')
                self._consumir('TYPEID')
            
            # .ID( [args] )
            self._consumir('PONTO')
            self._consumir('OBJECTID')
            self._consumir('LPAREN')
            
            if self.token_atual and self.token_atual.tipo != 'RPAREN':
                self.analisar_expr()
                while self.token_atual and self.token_atual.tipo == 'VIRG':
                    self._consumir('VIRG')
                    self.analisar_expr()
            
            self._consumir('RPAREN')

    def analisar(self):
        print("Iniciando análise...")
        try:
            self.analisar_program()
            if self.token_atual is not None:
                self._registrar_erro("Fim de arquivo (EOF)")
            
            print("Sucesso: Código sintaticamente correto!")
        except SystemExit:
            pass
        
if __name__ == "__main__":
    caminho = 'exemplos/primes.cl'
    try:
        with open(caminho, 'r') as arquivo:
            codigo = arquivo.read()
            
        lexer = LexicoCool(codigo)
        parser = SintaticoCool(lexer)
        parser.analisar()
        
    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho}' não foi encontrado.")
    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")