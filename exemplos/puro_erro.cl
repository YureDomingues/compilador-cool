class Animal {
    som() : String { "???" };
};

class Cachorro inherits Animal {
    som() : String { "Au Au" };
};

-- ERRO 1: Herdar de classe básica (Int)
class Gato inherits Int {
    
    -- ERRO 2: Atributo com nome duplicado
    vidas : Int;
    vidas : String;

    -- ERRO 3: Atributo chamado 'self'
    self : Bool;

    -- ERRO 4: Parâmetros duplicados e um chamado 'self'
    miar(vezes: Int, vezes: Int, self: String) : String {
        "Miau"
    };
};

-- ERRO 5: Redefinição de uma classe que já existe
class Animal {
    teste : Int;
};

class Main inherits IO {
    a : Int <- 10;
    b : String <- "texto";
    dog : Cachorro <- new Cachorro;
    gato : Gato <- new Gato;

    main() : Object {
        {
            -- ERRO 6: Uso e atribuição de variável não declarada
            fantasma <- 5;
            
            -- ERRO 7: Atribuição com tipo incompatível (String em Int)
            a <- "falso"; 

            -- ERRO 8: Tentativa de reatribuir valor a 'self'
            self <- new Main;

            -- ERRO 9: Operação aritmética misturando maçãs e bananas
            a + b;

            -- ERRO 10: Comparação numérica com tipos errados
            a < b;

            -- ERRO 11: Igualdade ilegal entre tipos básicos diferentes
            a = b;

            -- ERRO 12 e 13: Unários com tipos errados
            not a;
            ~b;

            -- ERRO 14: Condição do IF não é Bool (Int)
            if 42 then new Cachorro else new Animal fi;

            -- ERRO 15: Condição do WHILE não é Bool (String)
            while "infinito" loop a <- a + 1 pool;

            -- ERRO 16: Chamada a um método que não existe no Descritor
            dog.voar();

            -- ERRO 17: Chamada com número errado de argumentos
            dog.som("alto");

            gato.som();

            -- ERRO 18: Chamada com argumento de tipo errado (out_int espera Int)
            out_int("dez");

            -- ERRO 19: Criação de variável 'self' no LET
            let self : Int <- 0 in self + 1;

            -- ERRO 20: Criação de variável 'self' no branch do CASE
            case dog of
                self : Cachorro => out_string("dog");
                x : Animal => out_string("animal");
            esac;
        }
    };
};