# MotionArena · Circuito de luz

[![Read in English](docs/readme-en.svg)](README.md)

Guie um robô por três pistas, recolha células e complete a rota antes de perder a energia. Um diamante vale 10 pontos. Superar uma barreira com salto ou um arco agachado vale 20. A colisão custa uma das três unidades de energia.

![Partida reproduzida pelo próprio motor](docs/demo.gif)

## Rodar com teclado

Use Python 3.11 ou 3.12 na pasta do jogo. A primeira rota dura seis segundos. O modo livre oferece um minuto com ondas progressivas.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m motion_arena jogar --controle teclado
.\.venv\Scripts\python.exe -m motion_arena jogar --nivel livre --semente 39 --apelido Visitante --gravar saida/rodada.jsonl
.\.venv\Scripts\python.exe -m motion_arena ranking
~~~

| Ação | Controle |
|---|---|
| Trocar de pista | Setas esquerda e direita |
| Abaixar ou saltar | Segurar ↓ ou apertar Espaço |
| Pausar ou reiniciar | P ou R |
| Silenciar ou sair | M ou Esc |

O ranking local guarda as partidas completas. Para rever uma rodada livre use os mesmos valores de `--nivel` e `--semente` com `replay --comandos saida/rodada.jsonl`.

## Jogar por movimentos

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
.\.venv\Scripts\python.exe scripts/preparar_pose.py
.\.venv\Scripts\python.exe -m motion_arena jogar --controle camera --indice 0 --nivel livre
~~~

Permaneça no centro durante a calibração. Incline o tronco para trocar de faixa e retorne ao centro antes de repetir. Abaixe os quadris para passar pelo arco ou erga ambos os braços para saltar. Ao perder a pose por mais de meio segundo, a partida pausa. Use C para recalibrar, T para teclado e P para retomar. Ajuste a sensibilidade nas [configurações de controle](config/controles.json). O [detector MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python) opera localmente. As gravações são comandos e tempos, sem imagens pessoais.

Se a câmera ou o modelo não estiver disponível, a partida aguarda na tela inicial. Pressione **P** para jogar com teclado. Ao retomar uma partida pausada, o robô só volta agachado se a tecla ↓ ou o gesto ainda estiver ativo.

## Verificar a simulação

~~~powershell
.\.venv\Scripts\python.exe -m motion_arena replay --sem-janela --saida saida/partida.json
.\.venv\Scripts\python.exe -m motion_arena replay
.\.venv\Scripts\python.exe -m pytest -q
~~~

Espere **70 pontos e 2 de energia**. Compare a reprodução com o [resultado esperado](esperado/partida.json). Sem comandos, o robô recolhe duas células e soma 20.

| Evento | Cálculo |
|---|---|
| Três diamantes | 3 × 10 = 30 pontos |
| Dois obstáculos superados | 2 × 20 = 40 pontos |
| Colisão com a barreira B2 | 3 − 1 = 2 unidades de energia |

![Robô e disposição das pistas durante a partida de exemplo](docs/tela.png)

O motor usa passos de 20 ms e resolve entradas antes de obstáculos no mesmo instante. Os testes comparam cadências de desenho, saltos de 600 ms, 25 sementes e persistência do ranking. Todos os gráficos e sons são gerados pelo código do projeto.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
