import ast

class ErroSemantico:
    def __init__(self, linha:int, mensagem: str):
        self.linha = linha
        self.mensagem = mensagem

    def __str__(self):
        return f"Erro Semântico (linha {self.linha}): {self.mensagem}"
    
class TabelaSimbolos:
    def __init__(self):
        self.pilha: list[dict[str, dict]] = [{}]

    def entrar_escopo(self):
        self.pilha.append({})
    
    def sair_escopo(self):
        if len(self.pilha) > 1:
            self.pilha.pop()

    def declarar_variavel(self, nome:str, tipo:str, linha:int) -> bool:
        escopo_atual = self.pilha[-1]

        if nome in escopo_atual:
            return False
        
        escopo_atual[nome] = {'tipo': tipo, 'linha': linha}
        return True
    
    def buscar_variavel(self, nome:str):
        for escopo in reversed(self.pilha):
            if nome in escopo:
                return escopo[nome]
        return None
    
class DescritorClasse:
    def __init__(self, nome: str, pai: str):
        self.nome = nome
        self.pai = pai
        self.atributos: dict[str, str] = {} # Dicionário: nome_atributo -> tipo
        self.metodos: dict[str, dict] = {}  # Dicionário: nome_metodo -> {'retorno': tipo, 'formais': [tipo1, tipo2...]}
        
    def __str__(self):
        return f"Descritor({self.nome} inherits {self.pai})"
    
class SemanticoCool:
    def __init__(self, raiz_ast: ast.NoAST):
        self.arvore = raiz_ast
        self.tabela = TabelaSimbolos()
        self.erros = []

        self.descritores: dict[str, DescritorClasse] = {}
        self._iniciar_classes_basicas()
        self._coletar_classes_usuario()

    def _iniciar_classes_basicas(self):
        # 1. Object (Manual: Página 13, Seção 8.1)
        obj = DescritorClasse('Object', None)
        obj.metodos['abort'] = {'retorno': 'Object', 'formais': []}
        obj.metodos['type_name'] = {'retorno': 'String', 'formais': []}
        obj.metodos['copy'] = {'retorno': 'SELF_TYPE', 'formais': []}
        self.descritores['Object'] = obj

        # 2. IO (Manual: Página 13, Seção 8.2)
        io = DescritorClasse('IO', 'Object')
        io.metodos['out_string'] = {'retorno': 'SELF_TYPE', 'formais': ['String']}
        io.metodos['out_int'] = {'retorno': 'SELF_TYPE', 'formais': ['Int']}
        io.metodos['in_string'] = {'retorno': 'String', 'formais': []}
        io.metodos['in_int'] = {'retorno': 'Int', 'formais': []}
        self.descritores['IO'] = io

        # 3. String (Manual: Página 14, Seção 8.4)
        string = DescritorClasse('String', 'Object')
        string.metodos['length'] = {'retorno': 'Int', 'formais': []}
        string.metodos['concat'] = {'retorno': 'String', 'formais': ['String']}
        string.metodos['substr'] = {'retorno': 'String', 'formais': ['Int', 'Int']}
        self.descritores['String'] = string

        # 4. Int (Manual: Página 14, Seção 8.3)
        inteiro = DescritorClasse('Int', 'Object')
        self.descritores['Int'] = inteiro 

        # 5. Bool (Manual: Página 14, Seção 8.5)
        booleano = DescritorClasse('Bool', 'Object')
        self.descritores['Bool'] = booleano

    def _coletar_classes_usuario(self):
        for no_classe in self.arvore.classes:
            nome_classe = no_classe.nome
            pai_classe = no_classe.pai
            
            # Regra: Classes não podem ser redefinidas.
            # Manual: Página 4, Seção 3 ("Classes may not be redefined.")
            if nome_classe in self.descritores:
                self.registrar_erro(no_classe.linha, f"Erro Semântico: A classe '{nome_classe}' já foi definida anteriormente.")
                continue
                
            # Regra: É proibido herdar das classes Int, String e Bool.
            # Manual: Página 14, Seções 8.3, 8.4 e 8.5 ("It is an error to inherit from or redefine...")
            if pai_classe in ['Int', 'String', 'Bool']:
                self.registrar_erro(no_classe.linha, f"Erro Semântico: A classe '{nome_classe}' não pode herdar da classe básica '{pai_classe}'.")
                pai_classe = 'Object' # Para o compilador não quebrar
                
            descritor = DescritorClasse(nome_classe, pai_classe)
            
            for feature in no_classe.features:
                if isinstance(feature, ast.Atributo):
                    if feature.nome not in descritor.atributos:
                        descritor.atributos[feature.nome] = feature.tipo
                    else:
                        self.registrar_erro(no_classe.linha, f"Atributo '{feature.nome}' já foi declarado nesta classe.")
                        
                elif isinstance(feature, ast.Metodo):
                    if feature.nome not in descritor.metodos:
                        tipos_parametros = [formal.tipo for formal in feature.formais]
                        descritor.metodos[feature.nome] = {
                            'retorno': feature.tipo_retorno,
                            'formais': tipos_parametros
                        }
                        
            self.descritores[nome_classe] = descritor
            
        # Regra: O programa tem que ter uma classe Main
        # Manual: Página 14, Seção 9 ("Every program must have a class Main.")
        if 'Main' not in self.descritores:
            self.registrar_erro(1, "Erro Semântico: Todo programa COOL deve conter uma classe chamada 'Main'.")

    def _pegar_ancestrais(self, nome_classe):
        # Retorna uma lista com a classe e todos os seus pais até o Object
        ancestrais = []
        atual = nome_classe
        while atual is not None:
            ancestrais.append(atual)
            if atual not in self.descritores:
                break
            atual = self.descritores[atual].pai
        return ancestrais
    
    def _encontrar_LUB(self, tipo_a, tipo_b):
        # Procura o Ancestral Comum Mais Próximo (Least Upper Bound) entre dois tipos
        if tipo_a == tipo_b:
            return tipo_a
            
        ancestrais_a = self._pegar_ancestrais(tipo_a)
        ancestrais_b = self._pegar_ancestrais(tipo_b)
        
        # Encontra o primeiro ancestral comum na lista (LUB).
        for ancestral in ancestrais_a:
            if ancestral in ancestrais_b:
                return ancestral
                
        return 'Object'
    
    def _conforma(self, tipo_filho, tipo_pai):
        # Regra de Conformância (<=): Verifica se tipo_filho herda de tipo_pai
        # Manual: Página 6, Seção 4
        return tipo_pai in self._pegar_ancestrais(tipo_filho)
    
    def _buscar_metodo(self, nome_classe, nome_metodo):
        # Procura a assinatura de um método na classe ou em seus pais
        atual = nome_classe
        while atual is not None and atual in self.descritores:
            desc = self.descritores[atual]
            if nome_metodo in desc.metodos:
                return desc.metodos[nome_metodo]
            atual = desc.pai
        return None

    def registrar_erro(self, linha: int, mensagem: str):
        erro = ErroSemantico(linha, mensagem)
        self.erros.append(erro)

    def analisar(self):
        print('\n-- Inicianddo Análise Semântica --')
        self.visitar(self.arvore)

        if not self.erros:
            print("Sucesso: Nenhum erro semântico encontrado!")
            return True
        
        else:
            self.erros.sort(key = lambda erro: erro.linha)
            print(f"Foram encontrados {len(self.erros)} erros semânticos:")
            for erro in self.erros:
                print(erro)
            return False        
        

    def visitar(self, no: ast.NoAST):
        if no is None:
            return None
        
        nome_classe = type(no).__name__
        metodo = getattr(self, f'visitar_{nome_classe}', self.visitar_Padrao)

        return metodo(no)

    def visitar_Padrao(self, no):
        pass

    def visitar_Programa(self, no):
        for classe in no.classes:
            self.visitar(classe)
        
    def visitar_Classe(self, no):
        self.tabela.entrar_escopo()

        # Regra: Toda classe em Cool tem uma variável implícita chamada 'self'
        # Página 9, Seção 7.2
        self.tabela.declarar_variavel('self', no.nome, no.linha)
        
        ancestrais = reversed(self._pegar_ancestrais(no.nome))
        for ancestral in ancestrais:
            if ancestral in self.descritores:
                for nome_attr, tipo_attr in self.descritores[ancestral].atributos.items():
                    self.tabela.pilha[-1][nome_attr] = {'tipo': tipo_attr, 'linha': no.linha}

        for feature in no.features:
            self.visitar(feature)

        self.tabela.sair_escopo()

    def visitar_Atributo(self, no):
        if no.nome == 'self':
            self.registrar_erro(no.linha, "A classe não pode ter um atributo chamado 'self'.")

        if no.expressao_inicial:
            tipo_expr = self.visitar(no.expressao_inicial)
            
            if tipo_expr != 'Object' and not self._conforma(tipo_expr, no.tipo):
                 self.registrar_erro(no.linha, f"Erro de tipo: Atributo '{no.nome}' do tipo '{no.tipo}' recebeu '{tipo_expr}'.")
                 

    def visitar_Metodo(self, no):

        self.tabela.entrar_escopo()

        for formal in no.formais:
            self.visitar(formal)

        self.visitar(no.corpo)

        self.tabela.sair_escopo()

    def visitar_Formal(self, no):
        # Regra: Parâmetro não pode se chamar 'self'
        # Manual: Página 9, Seção 7.2
        if no.nome == 'self':
            self.registrar_erro(no.linha, "O parâmetro de um método não pode se chamar 'self'.")

            
        sucesso = self.tabela.declarar_variavel(no.nome, no.tipo, no.linha)
        
        # Regra: Parâmetros não podem ter nomes duplicados no mesmo método
        # Manual: Página 8, Seção 6
        if not sucesso:
            self.registrar_erro(no.linha, f"Parâmetro '{no.nome}' duplicado na declaração do método.")

    def visitar_Identificador(self, no):
        # Regra: A variável tem que existir no escopo
        # Manual: Página 9, Seção 7.2
        simbolo = self.tabela.buscar_variavel(no.nome)

        
        if simbolo is None:
            self.registrar_erro(no.linha, f"Variável '{no.nome}' não foi declarada neste escopo.")
            return 'Object'
        
        return simbolo['tipo']

    def visitar_Atribuicao(self, no):
        # Regra de escopo: É proibido atribuir um valor para 'self'
        # Manual: Página 9, Seção 7.2
        if no.nome_id == 'self':
            self.registrar_erro(no.linha, "É proibido atribuir um valor para 'self'.")

        tipo_expressao = self.visitar(no.expressao)

        simbolo = self.tabela.buscar_variavel(no.nome_id)

        # Regra de escopo: Só pode se atribuir valor a uma variável se ela já existir na memória
        # Manual: Página 9, Seção 7.2
        if simbolo is None:
            self.registrar_erro(no.linha, f"Tentativa de atribuição a uma variável não declarada: '{no.nome_id}'.")
            return tipo_expressao
        
        tipo_variavel = simbolo['tipo']

        # Regra de tipo: O lado direito tem que ser compatível com o esquerdo.
        # Manual: Página 9, Seção 7.3 ("The static type of the expression must conform to the declared type of the identifier.")

        if not self._conforma(tipo_expressao, tipo_variavel):
            self.registrar_erro(no.linha, f"Não se pode atribuir um valor '{tipo_expressao}' a uma variável do tipo '{tipo_variavel}'")
        
        return tipo_expressao

    def visitar_Let(self, no):
        escopos_criados = 0

        for nome_var, tipo_var, expr_inicial in no.declaracoes:
            if expr_inicial:
                tipo_expr = self.visitar(expr_inicial)
                
                # REGRA: O tipo da inicialização deve conformar com o tipo declarado
                # Manual: Página 11, Seção 7.8
                if not self._conforma(tipo_expr, tipo_var):
                    self.registrar_erro(no.linha, f"Erro de tipo: Não se pode iniciar a variável '{nome_var}' do tipo '{tipo_var}' com o valor '{tipo_expr}'.")
            
            self.tabela.entrar_escopo()
            escopos_criados += 1

        # Regra: Não pode criar uma variável chamada 'self' no let
        # Manual: Página 9, Seção 7.2 ("...it is an error to (...) bind 'self' in a let...")
            if nome_var == 'self':
                self.registrar_erro(no.linha, "A variável de um bloco 'let' não pode se chamar 'self'.")
            else:
                self.tabela.declarar_variavel(nome_var, tipo_var, no.linha)
        
        tipo_corpo = self.visitar(no.corpo)

        for _ in range(escopos_criados):
            self.tabela.sair_escopo()

        return tipo_corpo

    def visitar_Case(self, no):
        self.visitar(no.expressao)

        tipos_branches = []
        
        for nome_var, tipo_var, corpo_branch in no.branches:
            self.tabela.entrar_escopo()
            
            # Regra: Não pode criar variável chamada 'self' no branch do case
            # Manual: Página 9, Seção 7.2 ("...it is an error to [...] bind self in [...] a case...")
            if nome_var == 'self':
                self.registrar_erro(no.linha, "A variável de um 'case' não pode se chamar 'self'.")
            else:
                self.tabela.declarar_variavel(nome_var, tipo_var, no.linha)
                
            tipos_branches.append(self.visitar(corpo_branch))
            self.tabela.sair_escopo()

        if not tipos_branches:
            return 'Object'
        
        lub = tipos_branches[0]
        for t in tipos_branches[1:]:
            lub = self._encontrar_LUB(lub,t)

        return lub

    def visitar_Bloco(self, no):
        tipo_final = 'Object' # Fallback de segurança
        
        for expr in no.expressoes:
            tipo_final = self.visitar(expr)
            
        # Regra: O tipo de um bloco { ... } é exatamente o tipo da sua ÚLTIMA expressão avaliada.
        # Manual: Página 11, Seção 7.7 ("The static type of a block is the static type of the last expression.")
        return tipo_final

    def visitar_If(self, no):
        tipo_condicao = self.visitar(no.condicao)

        # Regra: O condição do 'if' tem que ser obrigatoriamente Bool.
        # Manual: Página 10, Seção 7.5 ("The predicate must have static type Bool.")
        if tipo_condicao != 'Bool':
            self.registrar_erro(no.linha, f"Erro de tipo: A condição do 'if' deve ser 'Bool', mas recebeu '{tipo_condicao}'.")

        tipo_then = self.visitar(no.corpo_then)
        tipo_else = self.visitar(no.corpo_else)

        # REGRA: O tipo de um 'if' é a junção (Least Upper Bound) dos tipos do Then e do Else.
        # Manual: Página 10, Seção 7.5 ("The static type of the conditional is T ⊔ F.")
        return self._encontrar_LUB(tipo_then, tipo_else)

    def visitar_While(self, no):
        # 1. Visita a condição e verifica o tipo dela
        tipo_condicao = self.visitar(no.condicao)
        
        # Regra: O predicado (condição) do 'while' tem que ser obrigatoriamente Bool.
        # Manual: Página 11, Seção 7.6 ("The predicate must have static type Bool.")
        if tipo_condicao != 'Bool':
            self.registrar_erro(no.linha, f"Erro de tipo: A condição do 'while' deve ser 'Bool', mas recebeu '{tipo_condicao}'.")
            
        # 2. Visita o corpo do loop para garantir que não há erros lá dentro
        self.visitar(no.corpo)
        
        # Regra: O tipo de retorno de um laço 'while' em COOL é sempre Object.
        # Manual: Página 11, Seção 7.6 ("The static type of a loop expression is Object.")
        return 'Object'

    def visitar_OperacaoBinaria(self, no):
        tipo_esq = self.visitar(no.esq)
        tipo_dir = self.visitar(no.dir)

        # Operações aritméticas
        if no.operador in ['MAIS', 'MENOS', 'MULT', 'DIV']:
            # Regra: Os dois lados precisam ser 'Int'. O resultado é 'Int'.
            # Manual: Página 13, Seção 7.12

            if tipo_esq != 'Int' or tipo_dir != 'Int':
                self.registrar_erro(no.linha, f"Erro de tipo: Operação aritmética '{no.operador}' requer dois 'Int', mas recebeu '{tipo_esq}' e '{tipo_dir}'.")
            return 'Int'
                                    
        # Comparações Numéricas
        elif no.operador in ['MENOR', 'MENORIGUAL']:
            # Regra: Os dois lados precisam ser 'Int'. O resultado é 'Bool'.
            # Manual: Página 13, Seção 7.12
            if tipo_esq != 'Int' or tipo_dir != 'Int':
                self.registrar_erro(no.linha, f"Erro de tipo: Comparação '{no.operador}' requer dois 'Int', mas recebeu '{tipo_esq}' e '{tipo_dir}'.")
            return 'Bool'
        
        elif no.operador == 'IGUAL':
            # Regra: Se um dos lados for Int, String ou Bool, o outro lado obrigatoriamente tem que ser do mesmo tipo.
            # Manual: Página 13, Seção 7.12
            tipos_basicos = ['Int', 'String', 'Bool']
            if (tipo_esq in tipos_basicos or tipo_dir in tipos_basicos) and (tipo_esq != tipo_dir):
                self.registrar_erro(no.linha, f"Erro de tipo: Comparação de igualdade proibida entre tipos básicos diferentes ('{tipo_esq}' e '{tipo_dir}').")
            return 'Bool'

    def visitar_OperacaoUnaria(self, no):
        tipo_expr = self.visitar(no.expressao)

        if no.operador == 'NOT':
            # Regra: A expressão precisa ser 'Bool'. O resultado é 'Bool'.
            # Manual: Página 13, Seção 7.12
            if tipo_expr != 'Bool':
                self.registrar_erro(no.linha, f"Erro de tipo: Operador 'not' requer 'Bool', mas recebeu '{tipo_expr}'.")
            return 'Bool'
        
        elif no.operador == 'NEG': 
            # Regra: A expressão precisa ser 'Int'. O resultado é 'Int'.
            # Manual: Página 13, Seção 7.12
            if tipo_expr != 'Int':
                self.registrar_erro(no.linha, f"Erro de tipo: Operador '~' requer 'Int', mas recebeu '{tipo_expr}'.")
            return 'Int'
        
        elif no.operador == 'ISVOID':
            # Regra: Pode ser aplicada sobre qualquer tipo. O resultado é 'Bool'.
            # Manual: Página 12, Seção 7.11
            return 'Bool'

    def visitar_ChamadaMetodo(self, no):
        tipo_base = self.visitar(no.expressao_base)
        
        if tipo_base not in self.descritores:
            return 'Object'
        
        # Regra: O método chamado deve existir no descritor da classe da expressão base ou em seus ancestrais.
        # Manual: Página 10, Seção 7.4
        assinatura = self._buscar_metodo(tipo_base, no.nome_metodo)
        
        if assinatura is None:
            self.registrar_erro(no.linha, f"Erro Semântico: Método '{no.nome_metodo}' não foi encontrado na classe '{tipo_base}'.")
            return 'Object'
            
        # Regra: O número de argumentos passados na chamada deve ser exatamente igual ao número de parâmetros formais declarados no método.
        # Manual: Página 10, Seção 7.4
        formais = assinatura['formais']
        if len(no.argumentos) != len(formais):
            self.registrar_erro(no.linha, f"Erro Semântico: O método '{no.nome_metodo}' da classe '{tipo_base}' espera {len(formais)} argumentos, mas recebeu {len(no.argumentos)}.")
            
        # Regra: O tipo de cada argumento passado na chamada deve conformar (<=) com o tipo do parâmetro formal correspondente na assinatura do método.
        # Manual: Página 10, Seção 7.4
        for i, arg_ast in enumerate(no.argumentos):
            tipo_arg_passado = self.visitar(arg_ast)
            
            if i < len(formais):
                tipo_esperado = formais[i]
                # Verifica se o tipo passado herda do tipo esperado
                if not self._conforma(tipo_arg_passado, tipo_esperado):
                    self.registrar_erro(no.linha, f"Erro de tipo no argumento {i+1} do método '{no.nome_metodo}': esperado '{tipo_esperado}', recebido '{tipo_arg_passado}'.")
        
        # Regra: O tipo estático do dispatch é o tipo de retorno declarado no método. Se o retorno for SELF_TYPE, o tipo resultante será o tipo estático da expressão base.
        # Manual: Página 10, Seção 7.4
        tipo_retorno = assinatura['retorno']
        
        if tipo_retorno == 'SELF_TYPE':
            return tipo_base
            
        return tipo_retorno

    def visitar_Inteiro(self, no):
        # Regra: A constante inteira pertence à classe básica Int.
        # Manual: Página 9, Seção 7.1
        return 'Int'
    
    def visitar_StringConst(self, no):
        # Regra: A constante de texto pertence à classe básica String.
        # Manual: Página 9, Seção 7.1
        return 'String'
    
    def visitar_BoolConst(self, no):
        # Regra: As constantes true e false pertencem à classe básica Bool.
        # Manual: Página 9, Seção 7.1
        return 'Bool'
    
    def visitar_New(self, no):
        # Regra: O tipo de um `new Class` é  a `Class`
        return no.tipo