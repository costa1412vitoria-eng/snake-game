import base64
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container { padding-top: 1.2rem; padding-bottom: 0.8rem; }
        #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Se preferir editar o HTML diretamente sem Base64, use aspas simples triplas '''...'''
# e evite usar ''' dentro do HTML.
html_source = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Jogo da Cobrinha</title>
<style>
  * { box-sizing: border-box; user-select: none; }
  body {
    margin: 0; padding: 10px; background: #0e1117; color: #f0f2f6;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex; flex-direction: column; align-items: center; overflow: hidden;
  }
  .hud {
    width: 100%; max-width: 536px; display: flex; justify-content: space-between;
    align-items: center; margin-bottom: 10px; padding: 10px 16px;
    background: #161b22; border: 1px solid #30363d; border-radius: 12px;
    font-size: 1.05rem; font-weight: 600;
  }
  .score-value { color: #58a6ff; font-size: 1.25rem; }
  .stage-wrap {
    position: relative; width: 100%; max-width: 536px; aspect-ratio: 1 / 1;
    border-radius: 8px; overflow: hidden; border: 8px solid #578a34;
    box-shadow: 0 12px 30px rgba(0,0,0,0.55); background: #578a34;
  }
  canvas { display: block; width: 100%; height: 100%; outline: none; }
  .overlay {
    position: absolute; inset: 0; background: rgba(11,15,20,0.86);
    backdrop-filter: blur(4px); display: none; flex-direction: column;
    align-items: center; justify-content: center; text-align: center;
    padding: 20px; gap: 14px;
  }
  .overlay.visible { display: flex; }
  .overlay h2 { margin: 0; font-size: 2rem; color: #ff6b6b; }
  .overlay p { margin: 0; font-size: 1.2rem; color: #e6edf3; }
  .final-score { color: #58a6ff; font-weight: 700; font-size: 1.6rem; }
  .btn-restart {
    margin-top: 8px; padding: 12px 28px; font-size: 1rem; font-weight: 600;
    color: #fff; background: linear-gradient(135deg, #1976d2, #2196f3);
    border: none; border-radius: 10px; cursor: pointer;
  }
  .hint { margin-top: 10px; font-size: 0.85rem; color: #8b949e; text-align: center; }
</style>
</head>
<body>
  <div class="hud">
    <div>Placar: <span id="score" class="score-value">0</span></div>
    <div>Velocidade: <span id="speedLabel">1.0x</span></div>
    <div>Fruta: <span id="fruitIcon">🍎</span></div>
  </div>
  <div class="stage-wrap" id="wrap">
    <canvas id="game" width="520" height="520" tabindex="0"></canvas>
    <div id="overlay" class="overlay">
      <h2>Fim de Jogo</h2>
      <p>Placar final: <span id="finalScore" class="final-score">0</span></p>
      <button id="restart" class="btn-restart" type="button">Reiniciar</button>
    </div>
  </div>
  <div class="hint">Clique na tela se preciso e use as <strong>setas do teclado</strong> (ou W, A, S, D).</div>

<script>
(() => {
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const speedEl = document.getElementById("speedLabel");
  const fruitEl = document.getElementById("fruitIcon");
  const overlayEl = document.getElementById("overlay");
  const finalScoreEl = document.getElementById("finalScore");
  const restartBtn = document.getElementById("restart");

  const GRID = 20;
  const CELL = canvas.width / GRID;
  const INITIAL_MS = 215;
  const MIN_MS = 70;
  const STEP_MS = 9;
  const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍉", "🍒"];

  let snake = [], prevSnake = [], dir = {x: 1, y: 0}, nextDir = {x: 1, y: 0};
  let fruit = {x: 12, y: 10, emoji: FRUITS[0]};
  let score = 0, interval = INITIAL_MS, acc = 0, lastTime = 0, gameOver = false;
  let chewMs = 0, bulges = [], tonguePhase = 0;

  function pickFruit(prevEmoji) {
    const pool = FRUITS.filter(e => e !== prevEmoji);
    const emoji = pool[Math.floor(Math.random() * pool.length)];
    let x, y;
    do {
      x = Math.floor(Math.random() * GRID);
      y = Math.floor(Math.random() * GRID);
    } while (snake.some(s => s.x === x && s.y === y));
    return {x, y, emoji};
  }

  function updateHud() {
    scoreEl.textContent = score;
    speedEl.textContent = (INITIAL_MS / interval).toFixed(1) + "x";
    fruitEl.textContent = fruit.emoji;
  }

  function reset() {
    score = 0; interval = INITIAL_MS; acc = 0; lastTime = 0; gameOver = false;
    chewMs = 0; bulges = []; dir = {x: 1, y: 0}; nextDir = {x: 1, y: 0};
    snake = [{x: 6, y: 10}, {x: 5, y: 10}, {x: 4, y: 10}];
    prevSnake = snake.map(s => ({...s}));
    fruit = pickFruit(null);
    overlayEl.classList.remove("visible");
    updateHud();
    canvas.focus();
  }

  function finish() {
    gameOver = true;
    finalScoreEl.textContent = score;
    overlayEl.classList.add("visible");
  }

  function tick() {
    prevSnake = snake.map(s => ({...s}));
    dir = nextDir;
    const head = snake[0];
    const nx = head.x + dir.x;
    const ny = head.y + dir.y;

    if (nx < 0 || nx >= GRID || ny < 0 || ny >= GRID) return finish();
    if (snake.some(s => s.x === nx && s.y === ny)) return finish();

    const ate = nx === fruit.x && ny === fruit.y;
    snake.unshift({x: nx, y: ny});

    if (ate) {
      score += 1;
      interval = Math.max(MIN_MS, interval - STEP_MS);
      chewMs = 420;
      bulges.push({pos: 0.4});
      fruit = pickFruit(fruit.emoji);
      updateHud();
    } else {
      snake.pop();
      if (prevSnake.length > snake.length) prevSnake.pop();
    }
  }

  window.addEventListener("keydown", e => {
    if (["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"," "].includes(e.key)) e.preventDefault();
    if (gameOver && (e.key === "Enter" || e.key === " ")) return reset();
    if ((e.key === "ArrowUp" || e.key.toLowerCase() === "w") && dir.y !== 1) nextDir = {x: 0, y: -1};
    else if ((e.key === "ArrowDown" || e.key.toLowerCase() === "s") && dir.y !== -1) nextDir = {x: 0, y: 1};
    else if ((e.key === "ArrowLeft" || e.key.toLowerCase() === "a") && dir.x !== 1) nextDir = {x: -1, y: 0};
    else if ((e.key === "ArrowRight" || e.key.toLowerCase() === "d") && dir.x !== -1) nextDir = {x: 1, y: 0};
  });

  canvas.addEventListener("click", () => canvas.focus());
  restartBtn.addEventListener("click", reset);

  function drawGrid() {
    for (let r = 0; r < GRID; r++) {
      for (let c = 0; c < GRID; c++) {
        ctx.fillStyle = (r + c) % 2 === 0 ? "#aad751" : "#a2d149";
        ctx.fillRect(c * CELL, r * CELL, CELL, CELL);
      }
    }
  }

  function drawFruit(now) {
    const cx = fruit.x * CELL + CELL / 2;
    const cy = fruit.y * CELL + CELL / 2;
    const pulse = 1 + Math.sin(now * 0.007) * 0.1;
    ctx.save();
    ctx.fillStyle = "rgba(20,45,10,0.25)";
    ctx.beginPath();
    ctx.ellipse(cx, cy + CELL * 0.28, CELL * 0.32 * pulse, CELL * 0.13, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.translate(cx, cy);
    ctx.scale(pulse, pulse);
    ctx.font = Math.floor(CELL * 0.94) + "px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.emoji, 0, 1);
    ctx.restore();
  }

  function drawSnake(now, dt) {
    if (!gameOver) {
      if (chewMs > 0) chewMs = Math.max(0, chewMs - dt);
      tonguePhase += dt * 0.008;
      const maxIdx = Math.max(1, snake.length - 1);
      const stepSeg = (dt / interval) * 1.35;
      for (let i = bulges.length - 1; i >= 0; i--) {
        bulges[i].pos += stepSeg;
        if (bulges[i].pos > maxIdx + 0.4) bulges.splice(i, 1);
      }
    }

    const alpha = gameOver ? 1 : Math.min(1, acc / interval);
    const pts = snake.map((s, i) => {
      const p = prevSnake[i] || s;
      return {
        x: (p.x + (s.x - p.x) * alpha) * CELL + CELL / 2,
        y: (p.y + (s.y - p.y) * alpha) * CELL + CELL / 2
      };
    });

    for (let i = pts.length - 1; i >= 1; i--) {
      let boost = 0;
      for (const b of bulges) {
        const d = Math.abs(b.pos - i);
        if (d < 1.35) boost = Math.max(boost, Math.cos((d / 1.35) * (Math.PI / 2)) * CELL * 0.2);
      }
      const r = CELL * 0.42 * (1 - (i / Math.max(1, pts.length - 1)) * 0.35) + boost;
      ctx.strokeStyle = boost > 1 ? "#42a5f5" : (i % 2 === 0 ? "#2196f3" : "#1e88e5");
      ctx.lineWidth = r * 2;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(pts[i].x, pts[i].y);
      ctx.lineTo(pts[i - 1].x, pts[i - 1].y);
      ctx.stroke();
    }

    const head = pts[0];
    const fcx = fruit.x * CELL + CELL / 2;
    const fcy = fruit.y * CELL + CELL / 2;
    const nearFruit = !gameOver && Math.hypot(head.x - fcx, head.y - fcy) / CELL <= 2.25;
    const chewing = chewMs > 0;
    const chewWave = chewing ? Math.abs(Math.sin(now * 0.035)) : 0;

    let ang = 0;
    if (dir.x === -1) ang = Math.PI;
    else if (dir.y === -1) ang = -Math.PI / 2;
    else if (dir.y === 1) ang = Math.PI / 2;

    ctx.save();
    ctx.translate(head.x, head.y);
    ctx.rotate(ang);

    if (!nearFruit && !chewing && Math.sin(tonguePhase) > 0.35) {
      ctx.strokeStyle = "#ff4d6d";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(CELL * 0.35, 0);
      ctx.lineTo(CELL * 0.62, 0);
      ctx.lineTo(CELL * 0.74, -3);
      ctx.moveTo(CELL * 0.62, 0);
      ctx.lineTo(CELL * 0.74, 3);
      ctx.stroke();
    }

    if (nearFruit || (chewing && chewWave > 0.35)) {
      const openH = nearFruit ? 6 : 4 * chewWave;
      ctx.fillStyle = "#8e1b2c";
      ctx.beginPath();
      ctx.moveTo(CELL * 0.1, -2);
      ctx.lineTo(CELL * 0.46, -openH);
      ctx.lineTo(CELL * 0.46, openH + 1);
      ctx.lineTo(CELL * 0.1, 3);
      ctx.closePath();
      ctx.fill();
    }

    ctx.fillStyle = "#1565c0";
    ctx.beginPath();
    ctx.ellipse(0, chewWave * 1.4, CELL * 0.47, CELL * 0.43 - chewWave * 1.2, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#0d47a1";
    ctx.lineWidth = 1.4;
    ctx.stroke();

    [-1, 1].forEach(side => {
      const ey = side * CELL * 0.22;
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(CELL * 0.12, ey, 3.4, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#0b0f14";
      ctx.beginPath();
      ctx.arc(CELL * 0.16, ey, 1.7, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.restore();
  }

  function loop(now) {
    if (!lastTime) lastTime = now;
    const dt = Math.min(50, now - lastTime);
    lastTime = now;
    if (!gameOver) {
      acc += dt;
      while (acc >= interval) {
        tick();
        acc -= interval;
        if (gameOver) break;
      }
    }
    drawGrid();
    drawFruit(now);
    drawSnake(now, dt);
    requestAnimationFrame(loop);
  }

  reset();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>'''

# Garante compatibilidade mesmo se o arquivo for reformatado em editores web
encoded = base64.b64encode(html_source.encode("utf-8")).decode("ascii")
decoded_html = base64.b64decode(encoded.encode("ascii")).decode("utf-8")

components.html(decoded_html, height=690, scrolling=False)
