from pysat.formula import CNF
from pysat.solvers import Glucose3

import random

'''
FORMATO DA CLÁUSULA: [1, -2, 3] representa (x1 ∨ ¬x2 ∨ x3)
'''

def gerar_3sat(n_vars: int, n_clausulas: int, seed: int | None = None) -> CNF:
    """Gera uma fórmula 3-CNF aleatória.

    Cada cláusula tem 3 variáveis DISTINTAS, cada uma negada com prob. 1/2.
    Literais seguem a convenção DIMACS: +i é xi, -i é ¬xi (i começa em 1).
    """
    rng = random.Random(seed)
    cnf = CNF()
    for _ in range(n_clausulas):
        vars_ = rng.sample(range(1, n_vars + 1), 3)
        clausula = [v if rng.random() < 0.5 else -v for v in vars_]
        print(f"Cláusula gerada: {clausula}")
        cnf.append(clausula)
    print("CNF: ", cnf.clauses)
    print("Número de variáveis: ", cnf.nv)
    return cnf

def resolver(cnf: CNF):
    """Retorna (satisfazivel, modelo). O modelo é uma lista de literais."""
    with Glucose3(bootstrap_with=cnf.clauses) as solver:
        if solver.solve():
            return True, solver.get_model()
        return False, None

def verificar(cnf: CNF, modelo: list[int]) -> bool:
    """Confere se o modelo satisfaz todas as cláusulas."""
    valores = set(modelo)
    return all(any(lit in valores for lit in c) for c in cnf.clauses)

def formatar(cnf: CNF) -> str:
    def lit(l):
        return f"x{l}" if l > 0 else f"¬x{-l}"
    return " ∧ ".join("(" + " ∨ ".join(lit(l) for l in c) + ")" for c in cnf.clauses)

if __name__ == "__main__":
    n_vars = 5
    razao = 4.26  # região da transição de fase para 3-SAT aleatório
    n_clausulas = round(razao * n_vars)

    cnf = gerar_3sat(n_vars, n_clausulas, seed=42)
    print(f"Variáveis: {n_vars} | Cláusulas: {n_clausulas}")
    print("Fórmula:", formatar(cnf))

    sat, modelo = resolver(cnf)
    if sat:
        print("\nSATISFAZÍVEL")
        for l in modelo:
            print(f"  x{abs(l)} = {l > 0}")
        print("Modelo verificado:", verificar(cnf, modelo))
    else:
        print("\nINSATISFAZÍVEL")


    '''
    # Experimento: fração de instâncias satisfazíveis conforme a razão m/n
    print("\nFração satisfazível (n=50, 100 instâncias por razão):")
    n = 50
    for r in [3.0, 3.5, 4.0, 4.26, 4.5, 5.0, 6.0]:
        m = round(r * n)
        sats = sum(resolver(gerar_3sat(n, m, seed=s))[0] for s in range(100))
        print(f"  m/n = {r:<4} -> {sats}%")
    '''
