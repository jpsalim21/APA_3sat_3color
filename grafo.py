
class Grafo():
    def __init__(self, vertices, arestas):
        self.vertices = {}

    def add_vertice(self, id : str):
        novo_nodo = Nodo(id)
        self.vertices[id] = novo_nodo

    def get_vertice(self, id : str):
        return self.vertices.get(id)

    def add_aresta(self, origem : str, destino : str):
        nodo_origem = self.get_vertice(origem)
        nodo_destino = self.get_vertice(destino)

        if nodo_origem and nodo_destino:
            nodo_origem.add_aresta(nodo_destino)
            nodo_destino.add_aresta(nodo_origem)


class Nodo():
    def __init__(self, id : str):
        self.id = id
        self.vizinhos = {}
        self.cor = None

    def add_aresta(self, destino):
        self.arestas[destino.id] = destino
    