"""Algoritmos sobre a grade do labirinto, sem dependência de ROS.

Cada célula livre é um vértice do grafo; duas células vizinhas na horizontal ou na vertical
são ligadas por uma aresta de custo 1. Valores das células: 'b' parede, 'f' livre,
'r' robô, 't' alvo.
"""

from collections import deque

# Ordem fixa dos vizinhos: com a mesma ordem, a BFS devolve o mesmo caminho nos dois mapas.
DIRECOES = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1),
}


def bfs(livre, inicio, alvo):
    """Menor caminho de `inicio` até `alvo`, ou None se não houver.

    `livre(celula)` diz se o robô pode entrar na célula. Como toda aresta custa 1,
    a primeira vez que a busca em largura chega ao alvo já é pelo menor caminho.
    """
    anterior = {inicio: None}
    fila = deque([inicio])
    while fila:
        atual = fila.popleft()
        if atual == alvo:
            caminho = []
            while atual is not None:
                caminho.append(atual)
                atual = anterior[atual]
            return caminho[::-1]
        for dl, dc in DIRECOES.values():
            vizinho = (atual[0] + dl, atual[1] + dc)
            if vizinho not in anterior and livre(vizinho):
                anterior[vizinho] = atual
                fila.append(vizinho)
    return None


def para_comandos(caminho):
    """Converte a lista de células em direções do serviço /move_command."""
    passo = {v: k for k, v in DIRECOES.items()}
    return [passo[(b[0] - a[0], b[1] - a[1])] for a, b in zip(caminho, caminho[1:])]


def explorar(mover, ler_sensores):
    """Mapeia o labirinto por busca em profundidade com retorno (backtracking).

    `ler_sensores()` devolve o dicionário das 8 células em volta do robô e
    `mover(direcao)` move o robô e devolve se conseguiu. As posições são relativas
    à partida, que vira (0, 0): o robô não conhece a posição absoluta.

    O robô nunca entra no alvo, porque o jogo termina quando ele chega lá; o alvo
    é registrado quando aparece nos sensores. Devolve o mapa {celula: valor}.
    """
    deslocamento = {**DIRECOES, 'up_left': (-1, -1), 'up_right': (-1, 1),
                    'down_left': (1, -1), 'down_right': (1, 1)}
    volta = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}
    pos = (0, 0)
    mapa = {pos: 'f'}
    visitadas = {pos}
    pilha = []  # direções tomadas até aqui, para voltar pelo mesmo caminho

    def registrar():
        for nome, valor in ler_sensores().items():
            dl, dc = deslocamento[nome]
            mapa[(pos[0] + dl, pos[1] + dc)] = valor

    registrar()
    while True:
        for direcao, (dl, dc) in DIRECOES.items():
            vizinho = (pos[0] + dl, pos[1] + dc)
            if mapa.get(vizinho) == 'f' and vizinho not in visitadas:
                if not mover(direcao):
                    mapa[vizinho] = 'b'
                    continue
                pilha.append(direcao)
                pos = vizinho
                visitadas.add(pos)
                registrar()
                break
        else:
            if not pilha:
                return mapa
            direcao = volta[pilha.pop()]
            mover(direcao)
            dl, dc = DIRECOES[direcao]
            pos = (pos[0] + dl, pos[1] + dc)
