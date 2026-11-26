"""Parte 1: com o mapa completo, calcula a rota mais curta até o alvo e conduz o robô por ela."""

import rclpy

from labirinto.grade import bfs, para_comandos
from labirinto.robo import Robo


def achar(grade, valor):
    return next((i, j) for i, linha in enumerate(grade) for j, c in enumerate(linha) if c == valor)


def main():
    rclpy.init()
    robo = Robo('parte1')
    grade = robo.mapa()
    inicio, alvo = achar(grade, 'r'), achar(grade, 't')
    caminho = bfs(lambda c: grade[c[0]][c[1]] != 'b', inicio, alvo)
    if caminho is None:
        robo.get_logger().error('Não há caminho até o alvo.')
    else:
        comandos = para_comandos(caminho)
        robo.get_logger().info(f'Rota com {len(comandos)} passos: {" ".join(comandos)}')
        for direcao in comandos:
            if not robo.mover(direcao):
                robo.get_logger().error(f'Movimento recusado: {direcao}')
                break
        else:
            robo.get_logger().info('Chegou ao alvo.')
    robo.destroy_node()
    rclpy.shutdown()
