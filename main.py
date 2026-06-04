from analise_lexica  import LexicoCool
from analise_sintatica import SintaticoCool
from analise_semantica import SemanticoCool
from ast import imprimir_arvore

if __name__ == "__main__":
    caminho = 'exemplos/life.cl'

    try:
        with open(caminho, 'r') as arquivo:
            codigo = arquivo.read()     

            lexer = LexicoCool(codigo)
            
            parser = SintaticoCool(lexer)
            arvore = parser.analisar()

            print('\n-- Árvore Sintática Abstrata --')
            imprimir_arvore(arvore)

            semantico = SemanticoCool(arvore)
            semantico.analisar()
    
        
    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho}' não foi encontrado.")
    except Exception as e:
        print(e)