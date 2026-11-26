"""Confere os algoritmos nos mapas do simulador, com um robô falso que segue as regras do jogo."""

from pathlib import Path

import pytest

from labirinto.grade import DIRECOES, bfs, explorar, para_comandos

MAPAS = Path(__file__).resolve().parents[2] / 'culling_games' / 'src' / 'cg' / 'maps'


def carregar(arquivo):
    return [linha.strip().split(',') for linha in arquivo.read_text().splitlines() if linha.strip()]


def achar(grade, valor):
    return next((i, j) for i, linha in enumerate(grade) for j, c in enumerate(linha) if c == valor)


class RoboFalso:
    """Mesmas regras do `Robot` do culling_games: anda nas 4 direções e não entra em parede."""

    VIZINHOS = {**DIRECOES, 'up_left': (-1, -1), 'up_right': (-1, 1),
                'down_left': (1, -1), 'down_right': (1, 1)}

    def __init__(self, grade):
        self.grade = grade
        self.pos = achar(grade, 'r')
        self.chegou = False

    def mover(self, direcao):
        assert not self.chegou, 'o robô entrou no alvo durante a exploração'
        dl, dc = DIRECOES[direcao]
        nova = (self.pos[0] + dl, self.pos[1] + dc)
        if self.grade[nova[0]][nova[1]] == 'b':
            return False
        self.chegou = self.grade[nova[0]][nova[1]] == 't'
        self.pos = nova
        return True

    def sensores(self):
        resultado = {}
        for nome, (dl, dc) in self.VIZINHOS.items():
            valor = self.grade[self.pos[0] + dl][self.pos[1] + dc]
            resultado[nome] = 'f' if valor == 'r' else valor
        return resultado


@pytest.mark.parametrize('arquivo', sorted(MAPAS.glob('*.csv')), ids=lambda p: p.name)
def test_mapa_explorado_reproduz_a_rota_da_parte_1(arquivo):
    grade = carregar(arquivo)
    inicio, alvo = achar(grade, 'r'), achar(grade, 't')
    rota_real = bfs(lambda c: grade[c[0]][c[1]] != 'b', inicio, alvo)

    robo = RoboFalso(grade)
    mapa = explorar(robo.mover, robo.sensores)
    alvo_relativo = next(c for c, v in mapa.items() if v == 't')
    rota_mapeada = bfs(lambda c: mapa.get(c, 'b') != 'b', (0, 0), alvo_relativo)

    assert rota_real is not None
    assert para_comandos(rota_mapeada) == para_comandos(rota_real)
    assert robo.pos == inicio  # a exploração termina de volta na partida


def test_bfs_sem_caminho():
    grade = [list('bbbbb'), list('brbtb'), list('bbbbb')]
    assert bfs(lambda c: grade[c[0]][c[1]] != 'b', (1, 1), (1, 3)) is None
