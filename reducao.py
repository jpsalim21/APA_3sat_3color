from pysat.formula import CNF
from grafo import Grafo
from sat import gerar_3sat, resolver, verificar, formatar

def lit_vert(literal: int) -> int:
    if literal > 0:
        return 3 + (literal - 1) * 2  # Literais positivos
    else:
        return 3 + (-literal - 1) * 2 + 1  # Literais negativos

def sat_para_3color_grafo(cnf : CNF):
    clausulas = cnf.clauses # No formato [[1, -2, 3], [-1, 2, -3], ...]
    n_vars = cnf.nv
    # Os vértices 0, 1 e 2 vão representar false, true e dont care.
    # Os literais positivos vão se seguir.
    # Os literais negativos vão seguir após os positivos.
    # Os vértices adicionais vão representar as cláusulas.

    # Número total de nós = 3 (false, true, dont care) + 2 * n_vars (literais positivos e negativos) + 6 * n_clausulas (6 vértices por cláusula)
    numero_nos = 3 + (n_vars * 2) + (len(clausulas) * 6)
    arestas = []

    # Conectando os vértices 0, 1 e 2 entre si
    arestas.append((0, 1))
    arestas.append((1, 2))
    arestas.append((2, 0))

    # Conectando os vértices correspondentes aos literais positivos e negativos
    for i in range(1, n_vars + 1):
        arestas.append((lit_vert(i), lit_vert(-i)))

    # Conecta os literais opostos entre si e com o vértice 2 (dont care)
    for i in range(1, n_vars + 1):
        arestas.append((lit_vert(i), 2)) # literal positivo com dont care
        arestas.append((lit_vert(-i), 2)) # literal negativo com dont care

    indice_clausula = 3 + (n_vars * 2)  # Índice do primeiro vértice da primeira cláusula

    for clausula in clausulas:
        arestas.append((indice_clausula, lit_vert(clausula[0])))
        vertex_1 = indice_clausula
        indice_clausula += 1
        arestas.append((indice_clausula, lit_vert(clausula[1])))
        vertex_2 = indice_clausula
        indice_clausula += 1

        #Representa o OR dos primeiros literais da cláusula
        arestas.append((vertex_1, vertex_2))
        arestas.append((indice_clausula, vertex_1))
        arestas.append((indice_clausula, vertex_2))
        vertex_resultado_primeiro_or = indice_clausula
        indice_clausula += 1

        arestas.append((vertex_resultado_primeiro_or, indice_clausula))
        vertex_resultado_primeiro_or_2 = indice_clausula
        indice_clausula += 1

        arestas.append((indice_clausula, lit_vert(clausula[2])))
        vertex_3 = indice_clausula
        indice_clausula += 1

        arestas.append((vertex_resultado_primeiro_or_2, vertex_3))
        arestas.append((indice_clausula, vertex_resultado_primeiro_or_2))
        arestas.append((indice_clausula, vertex_3))
        vertex_resultado_final = indice_clausula
        indice_clausula += 1
        print(vertex_resultado_final)

        arestas.append((vertex_resultado_final, 0))  
        arestas.append((vertex_resultado_final, 2))

    grafo = Grafo(numero_nos, arestas)
    return grafo

def transformar_resposta(cores: list[int], n_vars: int):
    modelo = []
    for i in range(1, n_vars + 1):
        if cores[lit_vert(i)] == 1:  # Se a cor do literal positivo for 1 (true)
            modelo.append(True)
        elif cores[lit_vert(-i)] == 1:  # Se a cor do literal negativo for 1 (true)
            modelo.append(False)
    return modelo


if __name__ == "__main__":

    '''
    n_vars = 3
    razao = 4.26  # região da transição de fase para 3-SAT aleatório
    n_clausulas = 2  # round(razao * n_vars)
    cnf = gerar_3sat(n_vars, n_clausulas, seed=42)
    print(f"Variáveis: {n_vars} | Cláusulas: {n_clausulas}")
    print("Fórmula:", formatar(cnf))
    '''

    n_vars = 5
    cnf = CNF()
    clausulas = [[1, 5, -3], [5, 1, 3], [5, -1, -3]]
    n_clausulas = len(clausulas)
    cnf.extend(clausulas)

    sat, modelo = resolver(cnf)
    if sat:
        print("\nSATISFAZÍVEL")
        for l in modelo:
            print(f"  x{abs(l)} = {l > 0}")
        print("Modelo verificado:", verificar(cnf, modelo))
    else:
        print("\nINSATISFAZÍVEL")

    grafo = sat_para_3color_grafo(cnf)
    if grafo.colorir_3():
        print("\nGRAFO 3-COLORÍVEL")
        print("Cores atribuídas aos vértices:", grafo.cores)
    else:
        print("\nGRAFO NÃO É 3-COLORÍVEL")

    resposta = transformar_resposta(grafo.cores, n_vars)
    print("Resposta transformada para o modelo SAT:", resposta)
    
    grafo.desenhar(arquivo="grafo_3color.png", mostrar=True)