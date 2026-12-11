"""Solver de 3-coloração de grafos com visualização.

Cores: 0 = vermelho, 1 = verde, 2 = azul.
Dependência (apenas para desenhar): pip install matplotlib
"""
from __future__ import annotations

import math
import random

NOMES_CORES = {0: "Falso", 1: "Verdadeiro", 2: "Neutro"}
HEX_CORES = {0: "#e74c3c", 1: "#2ecc71", 2: "#3498db"}
COR_SEM_COR = "#d0d0d0"


class Grafo:
    def __init__(self, n_vertices: int, arestas: list[tuple[int, int]] | None = None):
        self.n = n_vertices
        self.adj: list[set[int]] = [set() for _ in range(n_vertices)]
        self.arestas: list[tuple[int, int]] = []
        self.cores: list[int | None] = [None] * n_vertices
        self.cores[0] = 0
        self.cores[1] = 1
        self.cores[2] = 2
        for u, v in arestas or []:
            self.adicionar_aresta(u, v)

    # ------------------------------------------------------------------ #
    # Construção
    # ------------------------------------------------------------------ #
    def adicionar_aresta(self, u: int, v: int) -> None:
        if u == v:
            raise ValueError("Laços (u == v) tornam o grafo não colorível.")
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"Vértice fora do intervalo [0, {self.n - 1}].")
        if v not in self.adj[u]:
            self.adj[u].add(v)
            self.adj[v].add(u)
            self.arestas.append((min(u, v), max(u, v)))

    @classmethod
    def aleatorio(cls, n: int, p: float, seed: int | None = None) -> "Grafo":
        """Grafo de Erdős–Rényi G(n, p)."""
        rng = random.Random(seed)
        g = cls(n)
        for u in range(n):
            for v in range(u + 1, n):
                if rng.random() < p:
                    g.adicionar_aresta(u, v)
        return g

    # ------------------------------------------------------------------ #
    # Solver
    # ------------------------------------------------------------------ #
    def colorir_3(self) -> bool:
        """Tenta 3-colorir o grafo por backtracking com heurística DSATUR.

        Em cada passo escolhe o vértice não colorido com mais cores distintas
        entre os vizinhos (maior "saturação"); empates são quebrados pelo
        maior grau. Também quebra a simetria das cores: a cor k só é tentada
        se as cores 0..k-1 já foram usadas.

        Retorna True e preenche self.cores se existir coloração; caso
        contrário retorna False e deixa o grafo sem cores.
        """
        self.cores = [None] * self.n
        self.cores[0] = 0 
        self.cores[1] = 1
        self.cores[2] = 2
        if self._backtrack(3):
            return True
        self.cores = [None] * self.n
        self.cores[0] = 0
        self.cores[1] = 1
        self.cores[2] = 2
        return False

    def _cores_vizinhas(self, v: int) -> set[int]:
        return {self.cores[w] for w in self.adj[v] if self.cores[w] is not None}

    def _escolher_vertice(self) -> int:
        melhor, chave_melhor = -1, (-1, -1)
        for v in range(self.n):
            if self.cores[v] is None:
                chave = (len(self._cores_vizinhas(v)), len(self.adj[v]))
                if chave > chave_melhor:
                    melhor, chave_melhor = v, chave
        return melhor

    def _backtrack(self, usadas: int) -> bool:
        if all(c is not None for c in self.cores):
            return True
        v = self._escolher_vertice()
        proibidas = self._cores_vizinhas(v)
        # simetria: só tenta uma cor "nova" (a de menor índice ainda não usada)
        for cor in range(min(3, usadas + 1)):
            if cor in proibidas:
                continue
            self.cores[v] = cor
            if self._backtrack(max(usadas, cor + 1)):
                return True
            self.cores[v] = None
        return False

    # ------------------------------------------------------------------ #
    # Verificação
    # ------------------------------------------------------------------ #
    def coloracao_valida(self) -> bool:
        """True se todos os vértices têm cor e nenhuma aresta é monocromática."""
        if any(c is None for c in self.cores):
            return False
        return all(self.cores[u] != self.cores[v] for u, v in self.arestas)

    # ------------------------------------------------------------------ #
    # Visualização
    # ------------------------------------------------------------------ #
    def desenhar(self, arquivo: str | None = None, titulo: str | None = None,
                 mostrar: bool = True) -> None:
        """Desenha o grafo com layout circular, colorindo os vértices.

        Vértices sem cor ficam cinza. Arestas monocromáticas (conflitos)
        são destacadas em vermelho tracejado.
        """
        import matplotlib.pyplot as plt
        from matplotlib.lines import Line2D

        # Layout circular
        pos = [
            (math.cos(2 * math.pi * i / self.n + math.pi / 2),
             math.sin(2 * math.pi * i / self.n + math.pi / 2))
            for i in range(self.n)
        ]

        fig, ax = plt.subplots(figsize=(7, 7))
        for u, v in self.arestas:
            conflito = (self.cores[u] is not None and self.cores[u] == self.cores[v])
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                    color="red" if conflito else "#555555",
                    linestyle="--" if conflito else "-",
                    linewidth=2.5 if conflito else 1.2, zorder=1)

        for v, (x, y) in enumerate(pos):
            cor = self.cores[v]
            ax.scatter(x, y, s=900, color=HEX_CORES.get(cor, COR_SEM_COR),
                       edgecolors="black", linewidths=1.5, zorder=2)
            ax.text(x, y, str(v), ha="center", va="center",
                    fontsize=12, fontweight="bold", zorder=3)

        legenda = [
            Line2D([0], [0], marker="o", color="w", markerfacecolor=HEX_CORES[c],
                   markeredgecolor="black", markersize=12, label=f"{c} = {NOMES_CORES[c]}")
            for c in range(3)
        ]
        ax.legend(handles=legenda, loc="upper right", frameon=True)

        if titulo is None:
            if all(c is None for c in self.cores):
                titulo = "Grafo (sem coloração)"
            else:
                titulo = ("3-coloração válida" if self.coloracao_valida()
                          else "Coloração inválida")
        ax.set_title(titulo, fontsize=14)
        ax.set_aspect("equal")
        ax.axis("off")
        fig.tight_layout()

        if arquivo:
            fig.savefig(arquivo, dpi=150, bbox_inches="tight")
        if mostrar:
            plt.show()
        plt.close(fig)

    def __repr__(self) -> str:
        return f"Grafo(n={self.n}, arestas={len(self.arestas)})"


# ---------------------------------------------------------------------- #
# Demonstração
# ---------------------------------------------------------------------- #
if __name__ == "__main__":
    # 1) Pentágono (ciclo ímpar): precisa de 3 cores
    pentagono = Grafo(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])
    if pentagono.colorir_3():
        print("Pentágono:", [NOMES_CORES[c] for c in pentagono.cores])
    pentagono.desenhar(arquivo="pentagono.png", mostrar=False)

    # 2) K4: não é 3-colorível
    k4 = Grafo(4, [(i, j) for i in range(4) for j in range(i + 1, 4)])
    print("K4 é 3-colorível?", k4.colorir_3())

    # 3) Grafo aleatório
    g = Grafo.aleatorio(n=12, p=0.25, seed=7)
    print(g)
    if g.colorir_3():
        print("Coloração:", g.cores, "| válida:", g.coloracao_valida())
        g.desenhar(arquivo="aleatorio.png", mostrar=False)
    else:
        print("Grafo aleatório não é 3-colorível.")
