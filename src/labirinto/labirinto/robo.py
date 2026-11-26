"""Cliente ROS do simulador: serviços /get_map, /move_command e /reset e o tópico dos sensores."""

import time

import rclpy
from cg_interfaces.msg import RobotSensors
from cg_interfaces.srv import GetMap, MoveCmd, Reset
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

CAMPOS_SENSOR = ('up', 'down', 'left', 'right', 'up_left', 'up_right', 'down_left', 'down_right')


class Robo(Node):
    def __init__(self, nome):
        super().__init__(nome)
        self.cli_mapa = self.create_client(GetMap, 'get_map')
        self.cli_mover = self.create_client(MoveCmd, 'move_command')
        self.cli_reset = self.create_client(Reset, 'reset')
        for cliente in (self.cli_mapa, self.cli_mover, self.cli_reset):
            while not cliente.wait_for_service(timeout_sec=1.0):
                self.get_logger().info(f'Esperando o serviço {cliente.srv_name}...')
        self.leituras = 0
        self.ultima = None
        self.create_subscription(RobotSensors, '/culling_games/robot_sensors',
                                 self._ao_ler, qos_profile_sensor_data)

    def _ao_ler(self, msg):
        self.ultima = {campo: getattr(msg, campo) for campo in CAMPOS_SENSOR}
        self.leituras += 1

    def _chamar(self, cliente, pedido):
        futuro = cliente.call_async(pedido)
        rclpy.spin_until_future_complete(self, futuro)
        return futuro.result()

    def mapa(self):
        """Grade completa do labirinto como lista de linhas."""
        resp = self._chamar(self.cli_mapa, GetMap.Request())
        linhas, colunas = resp.occupancy_grid_shape
        celulas = list(resp.occupancy_grid_flattened)
        return [celulas[i * colunas:(i + 1) * colunas] for i in range(linhas)]

    def mover(self, direcao):
        return self._chamar(self.cli_mover, MoveCmd.Request(direction=direcao)).success

    def sensores(self):
        """Leitura publicada depois da chamada: espera duas mensagens novas para não usar a da posição anterior."""
        alvo = self.leituras + 2
        while self.leituras < alvo:
            rclpy.spin_once(self, timeout_sec=0.1)
        return self.ultima

    def reiniciar(self):
        """Volta o robô à partida no mesmo labirinto. O jogo aplica o reset no próximo quadro."""
        self._chamar(self.cli_reset, Reset.Request(is_random=False, map_name=''))
        time.sleep(0.5)
