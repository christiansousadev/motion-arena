# MotionArena · Light Circuit

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Guide a robot through three lanes. Collect energy cells, jump over barriers and duck under arches before you run out of energy. Start with the keyboard or control the robot with your movements.

![A recorded run played back by the game engine](docs/demo.gif)

## Play with the keyboard

Use Python 3.11 or 3.12 in the game folder. The introductory track lasts six seconds. Free play offers one minute of progressively harder waves.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m motion_arena jogar --controle teclado
.\.venv\Scripts\python.exe -m motion_arena jogar --nivel livre --semente 39 --apelido Visitante --gravar saida/rodada.jsonl
.\.venv\Scripts\python.exe -m motion_arena ranking
~~~

| Action | Control |
|---|---|
| Switch lanes | Left and right arrows |
| Duck or jump | Hold ↓ or press Space |
| Pause or restart | P or R |
| Mute or exit | M or Esc |

The local leaderboard stores completed runs. To replay a free-play round, reuse the same `--nivel` and `--semente` with `replay --comandos saida/rodada.jsonl`.

## Play with body movements

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
.\.venv\Scripts\python.exe scripts/preparar_pose.py
.\.venv\Scripts\python.exe -m motion_arena jogar --controle camera --indice 0 --nivel livre
~~~

Stay centered during calibration. Lean to change lanes and return to center before repeating. Lower your hips to duck or raise both arms to jump. If the pose is lost for more than half a second, the game pauses. Use C to recalibrate, T to switch to the keyboard and P to resume. Adjust sensitivity in [the control settings](config/controles.json). [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python) runs locally. Recordings contain commands and timestamps without personal images.

If the camera or model is missing, the game waits on the start screen. Press **P** to play with the keyboard. After a pause, the robot stays crouched only if the down arrow or gesture is still active.

## Verify the replay

~~~powershell
.\.venv\Scripts\python.exe -m motion_arena replay --sem-janela --saida saida/partida.json
.\.venv\Scripts\python.exe -m motion_arena replay
.\.venv\Scripts\python.exe -m pytest -q
~~~

Expect **70 points and 2 energy units**. Compare the [expected result](esperado/partida.json) with the replay. With no commands the robot picks up two cells and scores 20 points.

| Event | Calculation |
|---|---|
| Three diamonds | 3 × 10 = 30 points |
| Two obstacles cleared | 2 × 20 = 40 points |
| Collision with barrier B2 | 3 − 1 = 2 energy units |

![Robot and lane layout during the sample run](docs/tela.png)

The engine advances in 20 ms steps. It processes input before obstacles at the same timestamp. Tests compare different rendering rates, 600 ms jumps, 25 seeds and leaderboard persistence. The game code generates the graphics and sounds.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
