class NoAST:
    def __init__(self, linha: int):
        self.linha = linha

class Programa(NoAST):
    def __init__(self, classes: list['Classe'], linha: int):
        super().__init__(linha)
        self.classes = classes

class Classe(NoAST):
    def __init__(self, nome: str, pai: str, features: list['NoAST'], linha: int):
        super().__init__(linha)
        self.nome = nome
        self.pai = pai 
        self.features = features 
        
class Formal(NoAST):
    def __init__(self, nome: str, tipo: str, linha: int):
        super().__init__(linha)
        self.nome = nome
        self.tipo = tipo

class Atributo(NoAST):
    def __init__(self, nome: str, tipo: str, expressao_inicial: 'NoAST', linha: int):
        super().__init__(linha)
        self.nome = nome
        self.tipo = tipo
        self.expressao_inicial = expressao_inicial

class Metodo(NoAST):
    def __init__(self, nome: str, formais: list['Formal'], tipo_retorno: str, corpo: 'NoAST', linha: int):
        super().__init__(linha)
        self.nome = nome
        self.formais = formais
        self.tipo_retorno = tipo_retorno
        self.corpo = corpo

class Atribuicao(NoAST):
    def __init__(self, nome_id: str, expressao: 'NoAST', linha: int):
        super().__init__(linha)
        self.nome_id = nome_id
        self.expressao = expressao

class ChamadaMetodo(NoAST):
    def __init__(self, expressao_base: 'NoAST', tipo_cast: str, nome_metodo: str, argumentos: list['NoAST'], linha: int):
        super().__init__(linha)
        self.expressao_base = expressao_base 
        self.tipo_cast = tipo_cast # (o @Tipo), pode ser None           
        self.nome_metodo = nome_metodo
        self.argumentos = argumentos

class Identificador(NoAST):
    def __init__(self, nome: str, linha: int):
        super().__init__(linha)
        self.nome = nome

class Inteiro(NoAST):
    def __init__(self, valor: str, linha: int):
        super().__init__(linha)
        self.valor = int(valor)

class StringConst(NoAST):
    def __init__(self, valor: str, linha: int):
        super().__init__(linha)
        self.valor = valor

class BoolConst(NoAST):
    def __init__(self, valor: str, linha: int):
        super().__init__(linha)
        self.valor = True if valor.lower() == 'true' else False

class OperacaoBinaria(NoAST):
    def __init__(self, operador: str, esq: 'NoAST', dir: 'NoAST', linha: int):
        super().__init__(linha)
        self.operador = operador 
        self.esq = esq           
        self.dir = dir

class OperacaoUnaria(NoAST):
    def __init__(self, operador: str, expressao: 'NoAST', linha: int):
        super().__init__(linha)
        self.operador = operador
        self.expressao = expressao 

class New(NoAST):
    def __init__(self, tipo: str, linha: int):
        super().__init__(linha)
        self.tipo = tipo

class If(NoAST):
    def __init__(self, condicao: 'NoAST', corpo_then: 'NoAST', corpo_else: 'NoAST', linha: int):
        super().__init__(linha)
        self.condicao = condicao
        self.corpo_then = corpo_then
        self.corpo_else = corpo_else

class While(NoAST):
    def __init__(self, condicao: 'NoAST', corpo: 'NoAST', linha: int):
        super().__init__(linha)
        self.condicao = condicao
        self.corpo = corpo

class Bloco(NoAST):
    def __init__(self, expressoes: list['NoAST'], linha: int):
        super().__init__(linha)
        self.expressoes = expressoes

class Let(NoAST):
    def __init__(self, declaracoes: list[tuple[str, str, 'NoAST']], corpo: 'NoAST', linha: int):
        super().__init__(linha)
        self.declaracoes = declaracoes
        self.corpo = corpo

class Case(NoAST):
    def __init__(self, expressao: 'NoAST', branches: list[tuple[str, str, 'NoAST']], linha: int):
        super().__init__(linha)
        self.expressao = expressao
        self.branches = branches

def imprimir_arvore(no: 'NoAST', prefixo: str = "", e_ultimo: bool = True, tag: str = "", e_raiz: bool = True):
    if no is None: return

    # 1. Formatar o nome do nó
    if isinstance(no, Inteiro): nome = f"Inteiro({no.valor})"
    elif isinstance(no, StringConst): nome = f"String(\"{no.valor.replace('\n', '\\n')}\")"
    elif isinstance(no, BoolConst): nome = f"Bool({no.valor})"
    elif isinstance(no, Identificador): nome = f"ID({no.nome})"
    elif isinstance(no, OperacaoBinaria): nome = f"OpBinaria({no.operador})"
    elif isinstance(no, OperacaoUnaria): nome = f"OpUnaria({no.operador})"
    elif isinstance(no, Classe): 
        heranca = f" inherits {no.pai}"
        nome = f"Classe({no.nome}{heranca})"
    elif isinstance(no, Metodo): nome = f"Metodo({no.nome})"
    elif isinstance(no, Atributo): nome = f"Atributo({no.nome}: {no.tipo})"
    elif isinstance(no, Formal): nome = f"Formal({no.nome}: {no.tipo})"
    elif isinstance(no, ChamadaMetodo): nome = f"ChamadaMetodo({no.nome_metodo})"
    elif isinstance(no, Atribuicao): nome = f"Atribuicao(var={no.nome_id})"
    elif isinstance(no, New): nome = f"New({no.tipo})"
    else: nome = type(no).__name__

    # Juntar a tag (se existir) com o nome
    texto_no = f"{tag}{nome}"

    # 2. Desenhar os galhos estilo 'tree' do Linux
    if e_raiz:
        print(texto_no) # É a raiz, não tem linha antes
        novo_prefixo = ""
    else:
        conector = "└── " if e_ultimo else "├── "
        print(f"{prefixo}{conector}{texto_no}")
        # Se for o último, o espaço de baixo fica vazio. Se não, a linha vertical continua.
        extensao = "    " if e_ultimo else "│   "
        novo_prefixo = prefixo + extensao

    # 3. Coletar TODOS os filhos numa lista
    filhos = [] 

    if isinstance(no, Programa):
        for c in no.classes: filhos.append((c, ""))
    elif isinstance(no, Classe):
        for f in no.features: filhos.append((f, ""))
    elif isinstance(no, Metodo):
        for f in no.formais: filhos.append((f, "[Param] "))
        filhos.append((no.corpo, "[Corpo] "))
    elif isinstance(no, Atributo):
        if no.expressao_inicial: filhos.append((no.expressao_inicial, "[Init] "))
    elif isinstance(no, If):
        filhos.append((no.condicao, "[Condicao] "))
        filhos.append((no.corpo_then, "[Then] "))
        filhos.append((no.corpo_else, "[Else] "))
    elif isinstance(no, While):
        filhos.append((no.condicao, "[Condicao] "))
        filhos.append((no.corpo, "[Loop] "))
    elif isinstance(no, Bloco):
        for e in no.expressoes: filhos.append((e, ""))
    elif isinstance(no, Let):
        for d in no.declaracoes:
            if d[2]: filhos.append((d[2], f"[Decl {d[0]}] "))
        filhos.append((no.corpo, "[Corpo Let] "))
    elif isinstance(no, Case):
        filhos.append((no.expressao, "[Case Expr] "))
        for b in no.branches: filhos.append((b[2], f"[Branch {b[0]}] "))
    elif isinstance(no, ChamadaMetodo):
        if no.expressao_base: filhos.append((no.expressao_base, "[Base] "))
        for arg in no.argumentos: filhos.append((arg, "[Arg] "))
    elif isinstance(no, Atribuicao):
        filhos.append((no.expressao, "[Valor] "))
    elif isinstance(no, OperacaoBinaria):
        filhos.append((no.dir, "[DIR] "))
        filhos.append((no.esq, "[ESQ] "))
    elif isinstance(no, OperacaoUnaria):
        filhos.append((no.expressao, "[Expr] "))

    filhos = [(f, t) for f, t in filhos if f is not None]

    # 4. Descer recursivamente (passando e_raiz=False para os filhos)
    for i, (filho, tag_filho) in enumerate(filhos):
        is_last = (i == len(filhos) - 1)
        imprimir_arvore(filho, novo_prefixo, is_last, tag_filho, False)
 