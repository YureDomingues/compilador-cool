import ast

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
        raise ValueError(erro)

    def _consumir(self, tipo_esperado):
        if self.token_atual and self.token_atual.tipo == tipo_esperado:
            self.token_atual = self.lexer._proximo_token()
            return True
        else:
            self._registrar_erro(tipo_esperado)
        
    # program ::= [[class; ]]+
    def analisar_program(self):
        linha = self.token_atual.linha if self.token_atual else 1
        classes = []
        classes.append(self.analisar_class())
        self._consumir('PONTOV')

        while self.token_atual is not None:
            classes.append(self.analisar_class())
            self._consumir('PONTOV')

        return ast.Programa(classes = classes, linha = linha)

    # class ::= class TYPE [inherits TYPE] { [[feature; ]]∗ }
    def analisar_class(self):
        linha = self.token_atual.linha
        self._consumir('CLASS')
        nome = self.token_atual.valor
        self._consumir('TYPEID')

        pai = "Object" # Pai padrão

        if self.token_atual and self.token_atual.tipo == 'INHERITS':
            self._consumir('INHERITS')
            pai = self.token_atual.valor
            self._consumir('TYPEID')

        self._consumir('LCHAVE')
        
        features = []
        while self.token_atual and self.token_atual.tipo != 'RCHAVE':
            features.append(self.analisar_feature())
            self._consumir('PONTOV')

        self._consumir('RCHAVE')

        return ast.Classe(nome = nome,
                          pai = pai,
                          features = features,
                          linha = linha)

    # feature ::= ID( [ formal [[, formal]]∗ ] ) : TYPE { expr }
    #           | ID : TYPE [ <- expr ]

    def analisar_feature(self):
        linha = self.token_atual.linha
        nome = self.token_atual.valor
        self._consumir('OBJECTID')

        if self.token_atual and self.token_atual.tipo == 'LPAREN':
            self._consumir('LPAREN')
            
            formais = []
            if self.token_atual.tipo != 'RPAREN':
                formais.append(self.analisar_formal())

                while self.token_atual and self.token_atual.tipo == 'VIRG':
                    self._consumir('VIRG')
                    formais.append(self.analisar_formal())

            self._consumir('RPAREN')
            self._consumir('DOISP')
            tipo = self.token_atual.valor
            self._consumir('TYPEID')
            self._consumir('LCHAVE')
            corpo = self.analisar_expr()
            self._consumir('RCHAVE')

            return ast.Metodo(nome = nome,
                              formais = formais,
                              tipo_retorno = tipo,
                              corpo = corpo,
                              linha = linha)

        else:
            self._consumir('DOISP')
            tipo = self.token_atual.valor
            self._consumir('TYPEID')

            expr_inicial = None
            if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                self._consumir('ATRIBUICAO')
                expr_inicial = self.analisar_expr()

            return ast.Atributo(nome = nome,
                                tipo = tipo,
                                expressao_inicial = expr_inicial, 
                                linha = linha)
    
    # formal ::= ID:TYPE
    def analisar_formal(self):
        linha = self.token_atual.linha
        nome = self.token_atual.valor 
        self._consumir('OBJECTID')
        self._consumir('DOISP')
        tipo = self.token_atual.valor
        self._consumir('TYPEID')

        return ast.Formal(nome = nome,
                          tipo = tipo,
                          linha = linha)

    def analisar_expr(self):
        return self.analisar_not()
    
    def analisar_not(self):
        if self.token_atual and self.token_atual.tipo == 'NOT':
            linha = self.token_atual.linha
            self._consumir('NOT')

            return ast.OperacaoUnaria(operador = 'NOT',
                                      expressao = self.analisar_not(),
                                      linha = linha)
        else:
            return self.analisar_comparacao()

    def analisar_comparacao(self):
        esq = self.analisar_soma()
        while self.token_atual and self.token_atual.tipo in ['MENOR', 'MENORIGUAL', 'IGUAL']:
            operador = self.token_atual.tipo
            linha = self.token_atual.linha
            self._consumir(operador)

            dir = self.analisar_soma()

            esq = ast.OperacaoBinaria(operador = operador, 
                                      esq = esq, 
                                      dir = dir, 
                                      linha = linha)
        return esq

    def analisar_soma(self):
        esq = self.analisar_mult() 
        while self.token_atual and self.token_atual.tipo in ['MAIS', 'MENOS']:
            operador = self.token_atual.tipo
            linha = self.token_atual.linha
            self._consumir(operador)

            dir = self.analisar_mult() 

            esq = ast.OperacaoBinaria(operador = operador, 
                                      esq = esq, 
                                      dir = dir, 
                                      linha = linha)
        return esq

    def analisar_mult(self):
        esq = self.analisar_unario_forte()
        while self.token_atual and self.token_atual.tipo in ['MULT', 'DIV']:
            operador = self.token_atual.tipo
            linha = self.token_atual.linha
            self._consumir(operador)
            dir = self.analisar_unario_forte()

            esq = ast.OperacaoBinaria(operador = operador,
                                      esq = esq,
                                      dir = dir,
                                      linha = linha)
        return esq

    def analisar_unario_forte(self):
        if self.token_atual and self.token_atual.tipo in ['ISVOID', 'NEG']:
            operador = self.token_atual.tipo
            linha = self.token_atual.linha
            self._consumir(operador)
            return ast.OperacaoUnaria(operador = operador, 
                                      expressao = self.analisar_unario_forte(),
                                      linha = linha) 
        else:
            return self.analisar_dispatch()

    def analisar_base(self):
        if self.token_atual is None: return

        # ID <- expr
        # ou
        # ID( [ expr [[, expr]]∗ ] )
        # ou
        # ID
        if self.token_atual and self.token_atual.tipo == 'OBJECTID':
            nome_var = self.token_atual.valor
            linha_id = self.token_atual.linha
            self._consumir('OBJECTID')
            
            if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                self._consumir('ATRIBUICAO')
                expressao = self.analisar_expr()

                return ast.Atribuicao(nome_id = nome_var, 
                                      expressao = expressao, 
                                      linha = linha_id)

            elif self.token_atual and self.token_atual.tipo == 'LPAREN':
                self._consumir('LPAREN')
                argumentos = []

                if self.token_atual and self.token_atual.tipo != 'RPAREN':
                    argumentos.append(self.analisar_expr())

                    while self.token_atual and self.token_atual.tipo == 'VIRG':
                        self._consumir('VIRG')
                        argumentos.append(self.analisar_expr())
                self._consumir('RPAREN')

                expr_base = ast.Identificador('self', linha_id)

                return ast.ChamadaMetodo(expressao_base = expr_base, 
                                         tipo_cast = None,
                                         nome_metodo = nome_var,
                                         argumentos = argumentos,
                                         linha = linha_id)
            
            else:
                return ast.Identificador(nome = nome_var, 
                                         linha = linha_id)

        # if expr then expr else expr fi
        elif self.token_atual and self.token_atual.tipo == 'IF':
            linha = self.token_atual.linha
            self._consumir('IF')
            condicao = self.analisar_expr()
            self._consumir('THEN')
            corpo_then = self.analisar_expr()
            self._consumir('ELSE')
            corpo_else = self.analisar_expr()
            self._consumir('FI')

            return ast.If(condicao = condicao,
                          corpo_then = corpo_then,
                          corpo_else = corpo_else,
                          linha = linha)

        # { [[expr; ]]+ }
        elif self.token_atual and self.token_atual.tipo == 'LCHAVE':
            linha = self.token_atual.linha
            self._consumir('LCHAVE')
            
            expressoes = []
            expressoes.append(self.analisar_expr())

            self._consumir('PONTOV')

            while self.token_atual and self.token_atual.tipo != 'RCHAVE':
                expressoes.append(self.analisar_expr())
                self._consumir('PONTOV')

            self._consumir('RCHAVE')
            
            return ast.Bloco(expressoes = expressoes, 
                             linha = linha)

        # let ID : TYPE [ <- expr ] [[, ID : TYPE [ <- expr ]]]∗ in expr
        elif self.token_atual and self.token_atual.tipo == 'LET':
            linha = self.token_atual.linha
            self._consumir('LET')
            declaracoes = []
            
            nome_var = self.token_atual.valor
            self._consumir('OBJECTID')
            self._consumir('DOISP')
            tipo_var = self.token_atual.valor
            self._consumir('TYPEID')

            expr_inicial = None
            if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                self._consumir('ATRIBUICAO')
                expr_inicial = self.analisar_expr()

            declaracoes.append((nome_var, tipo_var, expr_inicial))

            while self.token_atual and self.token_atual.tipo == 'VIRG':
                self._consumir('VIRG')
                nome_var = self.token_atual.valor
                self._consumir('OBJECTID')
                self._consumir('DOISP')
                tipo_var = self.token_atual.valor
                self._consumir('TYPEID')

                expr_inicial = None
                if self.token_atual and self.token_atual.tipo == 'ATRIBUICAO':
                    self._consumir('ATRIBUICAO')
                    expr_inicial = self.analisar_expr()

                declaracoes.append((nome_var, tipo_var, expr_inicial))
                
            self._consumir('IN')
            corpo = self.analisar_expr()
            return ast.Let(declaracoes = declaracoes, 
                           corpo = corpo, 
                           linha = linha)

        # case expr of [[ID : TYPE => expr; ]]+ esac
        elif self.token_atual and self.token_atual.tipo == 'CASE':
            linha = self.token_atual.linha
            self._consumir('CASE')
            expressao = self.analisar_expr()
            self._consumir('OF')
            
            branches = []
            nome_var = self.token_atual.valor
            self._consumir('OBJECTID')
            self._consumir('DOISP')
            tipo_var = self.token_atual.valor
            self._consumir('TYPEID')
            self._consumir('SETACASE')
            corpo_branch = self.analisar_expr()
            self._consumir('PONTOV')

            branches.append((nome_var, tipo_var, corpo_branch))
            
            while self.token_atual and self.token_atual.tipo == 'OBJECTID':
                nome_var = self.token_atual.valor
                self._consumir('OBJECTID')
                self._consumir('DOISP')
                tipo_var = self.token_atual.valor
                self._consumir('TYPEID')
                self._consumir('SETACASE')
                corpo_branch = self.analisar_expr()
                self._consumir('PONTOV')
                branches.append((nome_var, tipo_var, corpo_branch))

            self._consumir('ESAC')

            return ast.Case(expressao = expressao,
                            branches = branches,
                            linha = linha)
    
        # while expr loop expr pool
        elif self.token_atual and self.token_atual.tipo == 'WHILE':
            linha = self.token_atual.linha
            self._consumir('WHILE')
            condicao = self.analisar_expr()
            self._consumir('LOOP')
            corpo_while = self.analisar_expr()            
            self._consumir('POOL')

            return ast.While(linha = linha,
                             condicao = condicao, 
                             corpo = corpo_while)

        # new TYPE
        elif self.token_atual and self.token_atual.tipo == 'NEW':
            linha = self.token_atual.linha
            self._consumir('NEW')
            tipo = self.token_atual.valor
            self._consumir('TYPEID')

            return ast.New(linha = linha, 
                           tipo = tipo)
        
        # true e false
        elif self.token_atual and self.token_atual.tipo == 'BOOL_CONST':
            valor = self.token_atual.valor
            linha = self.token_atual.linha
            self._consumir('BOOL_CONST')
            return ast.BoolConst(valor, linha)

        # (expr)
        elif self.token_atual and self.token_atual.tipo == 'LPAREN':
            self._consumir('LPAREN')
            expr = self.analisar_expr()
            self._consumir('RPAREN')
            return expr

        # int
        elif self.token_atual and self.token_atual.tipo == 'INT_CONST':
            valor = self.token_atual.valor
            linha = self.token_atual.linha
            self._consumir('INT_CONST')
            return ast.Inteiro(valor, linha)

        # string
        elif self.token_atual and self.token_atual.tipo == 'STR_CONST':
            valor = self.token_atual.valor
            linha = self.token_atual.linha
            self._consumir('STR_CONST')
            return ast.StringConst(valor, linha)
        
    def analisar_dispatch(self):
        base = self.analisar_base()

        while self.token_atual and self.token_atual.tipo in ['PONTO', 'ARROBA']:
            linha = self.token_atual.linha
            tipo_cast = None
            
            # @TYPEID
            if self.token_atual.tipo == 'ARROBA':
                self._consumir('ARROBA')
                tipo_cast = self.token_atual.valor
                self._consumir('TYPEID')
            
            # .ID( [args] )
            self._consumir('PONTO')
            nome_metodo = self.token_atual.valor
            self._consumir('OBJECTID')
            self._consumir('LPAREN')
            
            argumentos = []

            if self.token_atual and self.token_atual.tipo != 'RPAREN':
                argumentos.append(self.analisar_expr())
                while self.token_atual and self.token_atual.tipo == 'VIRG':
                    self._consumir('VIRG')
                    argumentos.append(self.analisar_expr())
            
            self._consumir('RPAREN')


            base = ast.ChamadaMetodo(expressao_base = base,
                                 tipo_cast = tipo_cast,
                                 nome_metodo = nome_metodo,
                                 argumentos = argumentos,
                                 linha = linha)
        
        return base

    def analisar(self):
        print("-- Inicianddo Análise Sintática --")
        try:
            raiz_arvore = self.analisar_program()

            if self.token_atual is not None:
                self._registrar_erro("Fim de arquivo (EOF)")
            
            print("Sucesso: Código sintaticamente correto!")

            return raiz_arvore
        except SystemExit:
            pass