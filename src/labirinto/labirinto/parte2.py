"""Parte 2: mapeia o labirinto só pelos sensores e prova que o mapa reproduz a rota da parte 1.

A prova tem duas etapas: a rota calculada no mapa explorado é comparada com a rota calculada
no mapa completo do /get_map (que só é lido para a comparação) e, depois do reset, o robô
percorre a rota do mapa explorado até o alvo.
"""

import rclpy

from labirinto.grade import bfs, explorar, para_comandos
from labirinto.parte1 import achar
from labirinto.robo import Robo


def desenhar(mapa):
    linhas = [c[0] for c in mapa]
    colunas = [c[1] for c in mapa]
    return '\n'.join(
        ''.join({'b': '#', 'f': '.', 't': 'T'}.get(mapa.get((i, j)), ' ') if (i, j) != (0, 0) else 'R'
                for j in range(min(colunas), max(colunas) + 1))
        for i in range(min(linhas), max(linhas) + 1))


def main():
    rclpy.init()
    robo = Robo('parte2')
    log = robo.get_logger()

    robo.reiniciar()
    mapa = explorar(robo.mover, robo.sensores)
    log.info(f'Mapa explorado com {len(mapa)} células:\n{desenhar(mapa)}')

    alvos = [c for c, v in mapa.items() if v == 't']
    if not alvos:
        log.error('O alvo não foi encontrado durante a exploração.')
    else:
        rota = para_comandos(bfs(lambda c: mapa.get(c, 'b') != 'b', (0, 0), alvos[0]))
        log.info(f'Rota no mapa explorado: {len(rota)} passos')

        grade = robo.mapa()
        real = bfs(lambda c: grade[c[0]][c[1]] != 'b', achar(grade, 'r'), achar(grade, 't'))
        rota_parte1 = para_comandos(real) if real else []
        log.info(f'Rota da parte 1 (mapa completo): {len(rota_parte1)} passos; '
                 f'{"iguais" if rota == rota_parte1 else "DIFERENTES"}')

        robo.reiniciar()
        if all(robo.mover(d) for d in rota):
            log.info('Rota do mapa explorado executada: o robô chegou ao alvo.')
        else:
            log.error('A rota do mapa explorado falhou no simulador.')
    robo.destroy_node()
    rclpy.shutdown()
