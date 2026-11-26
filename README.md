# Desafio de navegação autônoma no labirinto

Solução das duas partes do desafio no simulador [Culling Games](https://github.com/rmnicola/culling_games), em ROS 2 Jazzy e Python.

- **Parte 1, navegação com mapa:** lê o labirinto completo pelo serviço `/get_map`, calcula a rota mais curta até o alvo com busca em largura (BFS) e conduz o robô pelo serviço `/move_command`.
- **Parte 2, mapeamento:** sem usar o mapa, explora o labirinto com busca em profundidade com retorno (DFS com *backtracking*), lendo as 8 células vizinhas no tópico `/culling_games/robot_sensors`. Depois calcula a rota no mapa construído, compara com a rota da parte 1 e, após um `/reset`, conduz o robô por ela até o alvo.

## Como executar

```bash
git clone --recurse-submodules <este repositório> && cd ponderada-labirinto
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash

# Terminal 1: simulador (labirinto aleatório; --generate cria um novo)
ros2 run cg maze

# Terminal 2
ros2 run labirinto parte1
ros2 run labirinto parte2
```

Testes dos algoritmos, sem ROS, em todos os mapas do simulador: `python3 -m pytest src/labirinto/test`.

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| `src/labirinto/labirinto/grade.py` | BFS, conversão da rota em comandos e exploração por DFS, sem dependência de ROS |
| `src/labirinto/labirinto/robo.py` | Cliente ROS: `/get_map`, `/move_command`, `/reset` e o tópico dos sensores |
| `src/labirinto/labirinto/parte1.py` | Nó da parte 1 |
| `src/labirinto/labirinto/parte2.py` | Nó da parte 2 |
| `src/labirinto/test/test_grade.py` | Exploração e rota conferidas nos 11 mapas, com um robô falso que segue as regras do jogo |
| `src/culling_games` | Simulador, como submódulo |

## Representação do labirinto como grafo

Cada célula livre é um vértice, e duas células vizinhas na horizontal ou na vertical são ligadas por uma aresta de custo 1. O grafo não é guardado explicitamente: os vizinhos de uma célula são calculados na hora, somando os deslocamentos das quatro direções à posição. Na parte 1 a grade é uma lista de linhas; na parte 2 o mapa é um dicionário `{(linha, coluna): valor}`, porque o tamanho do labirinto não é conhecido de antemão.

## Algoritmos

**BFS (parte 1 e rota da parte 2).** Visita as células em camadas de distância, usando uma fila. Como todas as arestas custam o mesmo, a primeira vez que a busca chega ao alvo é pelo menor caminho. O dicionário `anterior` guarda de onde cada célula foi alcançada, e a rota é reconstruída do alvo de volta à partida. Dijkstra daria o mesmo resultado com mais custo, porque só é necessário quando as arestas têm pesos diferentes; o A* reduziria as células visitadas com a distância de Manhattan como estimativa, ganho pequeno em labirintos deste tamanho.

**DFS com retorno (parte 2).** O robô só conhece o que os sensores mostram, então a exploração precisa ser feita andando: ele entra na primeira célula livre ainda não visitada e, quando não há nenhuma em volta, volta um passo pelo caminho guardado numa pilha. A DFS é a escolha natural porque a próxima célula a visitar está sempre ao lado do robô; uma BFS exigiria atravessar o labirinto a cada célula da fila. A exploração termina quando a pilha esvazia, com o robô de volta na partida e todas as células alcançáveis visitadas.

As posições da parte 2 são relativas à partida, que vira (0, 0), porque o robô não recebe a própria posição pelos sensores. O robô nunca entra no alvo durante a exploração, porque o jogo termina quando ele chega lá; o alvo é registrado quando aparece nos sensores.

## Limitações

- A exploração percorre todo o labirinto, mesmo depois de ver o alvo: cada aresta da árvore de exploração é andada duas vezes (ida e volta). Parar ao ver o alvo daria uma rota válida, mas sem garantia de ser a mais curta, porque poderia existir um atalho por uma região ainda não vista.
- A rota da parte 2 é igual à da parte 1 porque a exploração completa vê toda a região alcançável e as duas buscas usam a mesma ordem de vizinhos.
- Depois do `/reset`, o simulador aplica a mudança no quadro seguinte; o nó espera meio segundo antes de mover.
