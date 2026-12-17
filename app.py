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
        .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
        #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Se preferir editar o HTML diretamente no VS Code / editor local, use '''...'''
# e evite usar ''' dentro do HTML.
raw_html = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Jogo da Cobrinha</title>
<style>
  * { box-sizing: border-box; user-select: none; }
  body {
    margin: 0; padding: 12px; background: #0e1117; color: #f0f2f6;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    overflow: hidden;
  }
  .hud {
    width: 100%; max-width: 536px; display: flex; justify-content: space-between;
    align-items: center; gap: 10px; margin-bottom: 10px; padding: 10px 16px;
    background: #161b22; border: 1px solid #30363d; border-radius: 12px;
    font-size: 1rem; font-weight: 600;
  }
  .score-group { display: flex; align-items: center; gap: 14px; }
  .badge { display: flex; align-items: center; gap: 5px; }
  .score-value { color: #58a6ff; font-size: 1.2rem; }
  .best-value { color: #ffd43b; font-size: 1.2rem; }
  .fruit-value { font-size: 1.2rem; }
  .canvas-wrapper {
    position: relative; width: 100%; max-width: 536px; aspect-ratio: 1 / 1;
    border-radius: 8px; overflow: hidden; border: 8px solid #578a34;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55); background: #578a34;
  }
  canvas { display: block; width: 100%; height: 100%; outline: none; }
  .overlay {
    position: absolute; inset: 0; background: rgba(11, 15, 20, 0.86);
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
    color: #ffffff; background: linear-gradient(135deg, #1976d2, #2196f3);
    border: none; border-radius: 10px; cursor: pointer;
  }
  .hint {
    margin-top: 10px; font-size: 0.85rem; color: #8b949e;
    text-align: center; max-width: 536px;
  }
</style>
</head>
<body>
  <div class="hud">
    <div class="score-group">
      <div class="badge"><span>Placar:</span><span id="score" class="score-value">0</span></div>
      <div class="badge"><span>Recorde:</span><span id="bestScore" class="best-value">0</span></div>
    </div>
    <div class="badge"><span>Vel.:</span><span id="speedLabel">1.0x</span></div>
    <div class="badge"><span>Fruta:</span><span id="currentFruit" class="fruit-value">🍎</span></div>
  </div>
  <div class="canvas-wrapper">
    <canvas id="gameCanvas" width="520" height="520" tabindex="0"></canvas>
    <div id="gameOverOverlay" class="overlay">
      <h2>Fim de Jogo</h2>
      <p>Placar final: <span id="finalScore" class="final-score">0</span></p>
      <button id="restartBtn" class="btn-restart" type="button">Reiniciar</button>
    </div>
  </div>
  <div class="hint">
    Clique na tela do jogo se necessário e use as <strong>setas do teclado</strong> (ou W, A, S, D). Cuidado com as bordas!
  </div>

<script>
(() => {
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const bestScoreEl = document.getElementById("bestScore");
  const speedLabelEl = document.getElementById("speedLabel");
  const currentFruitEl = document.getElementById("currentFruit");
  const overlayEl = document.getElementById("gameOverOverlay");
  const finalScoreEl = document.getElementById("finalScore");
  const restartBtn = document.getElementById("restartBtn");

  const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍉", "🍒", "🥝"];
  const STORAGE_KEY = "snake_max_score_v1";
  const GRID_COUNT = 20;
  const CELL_SIZE = canvas.width / GRID_COUNT;
  const INITIAL_INTERVAL = 210;
  const MIN_INTERVAL = 65;
  const SPEED_STEP = 9;

  let bestScore = Number(localStorage.getItem(STORAGE_KEY) || 0);
  if (!Number.isFinite(bestScore) || bestScore < 0) bestScore = 0;

  let snake = [], prevSnake = [], direction = { x: 1, y: 0 }, nextDirection = { x: 1, y: 0 };
  let fruit = { x: 12, y: 10, emoji: FRUITS[0] };
  let score = 0, moveInterval = INITIAL_INTERVAL, lastTime = 0, accumulator = 0, isGameOver = false;
  let chewTimer = 0, swallowingBulges = [], tonguePhase = 0;

  function cloneSnake(arr) { return arr.map(seg => ({ x: seg.x, y: seg.y })); }

  function randomFruit(excludeEmoji = null) {
    const options = FRUITS.filter(f => f !== excludeEmoji);
    const emoji = options[Math.floor(Math.random() * options.length)];
    let x, y, occupied = true;
    while (occupied) {
      x = Math.floor(Math.random() * GRID_COUNT);
      y = Math.floor(Math.random() * GRID_COUNT);
      occupied = snake.some(seg => seg.x === x && seg.y === y);
    }
    return { x, y, emoji };
  }

  function updateHUD() {
    scoreEl.textContent = score;
    bestScoreEl.textContent = bestScore;
    speedLabelEl.textContent = `${(INITIAL_INTERVAL / moveInterval).toFixed(1)}x`;
    currentFruitEl.textContent = fruit.emoji;
  }

  function resetGame() {
    score = 0; moveInterval = INITIAL_INTERVAL; isGameOver = false;
    accumulator = 0; lastTime = 0; chewTimer = 0; swallowingBulges = []; tonguePhase = 0;
    direction = { x: 1, y: 0 }; nextDirection = { x: 1, y: 0 };
    snake = [{ x: 6, y: 10 }, { x: 5, y: 10 }, { x: 4, y: 10 }];
    prevSnake = cloneSnake(snake);
    fruit = randomFruit();
    overlayEl.classList.remove("visible");
    updateHUD();
    canvas.focus();
  }

  window.addEventListener("keydown", (e) => {
    const key = e.key;
    if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(key)) e.preventDefault();
    if (isGameOver && (key === "Enter" || key === " ")) return resetGame();
    if ((key === "ArrowUp" || key === "w" || key === "W") && direction.y !== 1) nextDirection = { x: 0, y: -1 };
    else if ((key === "ArrowDown" || key === "s" || key === "S") && direction.y !== -1) nextDirection = { x: 0, y: 1 };
    else if ((key === "ArrowLeft" || key === "a" || key === "A") && direction.x !== 1) nextDirection = { x: -1, y: 0 };
    else if ((key === "ArrowRight" || key === "d" || key === "D") && direction.x !== -1) nextDirection = { x: 1, y: 0 };
  });

  canvas.addEventListener("click", () => canvas.focus());
  restartBtn.addEventListener("click", resetGame);

  function endGame() {
    isGameOver = true;
    finalScoreEl.textContent = score;
    bestScoreEl.textContent = bestScore;
    overlayEl.classList.add("visible");
  }

  function step() {
    prevSnake = cloneSnake(snake);
    direction = nextDirection;
    const head = snake[0];
    const newX = head.x + direction.x;
    const newY = head.y + direction.y;

    if (newX < 0 || newX >= GRID_COUNT || newY < 0 || newY >= GRID_COUNT) return endGame();
    if (snake.some(seg => seg.x === newX && seg.y === newY)) return endGame();

    const ateFruit = newX === fruit.x && newY === fruit.y;
    snake.unshift({ x: newX, y: newY });

    if (ateFruit) {
      score += 1;
      if (score > bestScore) {
        bestScore = score;
        try { localStorage.setItem(STORAGE_KEY, String(bestScore)); } catch (_) {}
      }
      moveInterval = Math.max(MIN_INTERVAL, moveInterval - SPEED_STEP);
      chewTimer = 420;
      swallowingBulges.push({ pos: 0.4 });
      fruit = randomFruit(fruit.emoji);
      updateHUD();
    } else {
      snake.pop();
      if (prevSnake.length > snake.length) prevSnake.pop();
    }
  }

  function drawBackground() {
    for (let row = 0; row < GRID_COUNT; row++) {
      for (let col = 0; col < GRID_COUNT; col++) {
        ctx.fillStyle = (row + col) % 2 === 0 ? "#aad751" : "#a2d149";
        ctx.fillRect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE);
      }
    }
  }

  function drawHighlightedFruit(now) {
    const cx = fruit.x * CELL_SIZE + CELL_SIZE / 2;
    const cy = fruit.y * CELL_SIZE + CELL_SIZE / 2;
    const pulse = 1 + Math.sin(now * 0.007) * 0.11;

    ctx.save();
    ctx.fillStyle = "rgba(20, 45, 10, 0.28)";
    ctx.beginPath();
    ctx.ellipse(cx, cy + CELL_SIZE * 0.28, CELL_SIZE * 0.34 * pulse, CELL_SIZE * 0.14, 0, 0, Math.PI * 2);
    ctx.fill();

    const grad = ctx.createRadialGradient(cx, cy, 2, cx, cy, CELL_SIZE * 0.56 * pulse);
    grad.addColorStop(0, "rgba(255, 255, 255, 0.45)");
    grad.addColorStop(1, "rgba(255, 255, 255, 0)");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(cx, cy, CELL_SIZE * 0.56 * pulse, 0, Math.PI * 2);
    ctx.fill();

    ctx.translate(cx, cy);
    ctx.scale(pulse, pulse);
    ctx.font = `${Math.floor(CELL_SIZE * 0.96)}px "Apple Color Emoji", "Segoe UI Emoji", Arial, sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.emoji, 0, 1);
    ctx.restore();
  }

  function getDirectionAngle(dir) {
    if (dir.x === 1) return 0;
    if (dir.y === 1) return Math.PI / 2;
    if (dir.x === -1) return Math.PI;
    return -Math.PI / 2;
  }

  function getSegmentRadius(index, totalSegments, bulges) {
    const ratio = index / Math.max(1, totalSegments - 1);
    const baseRadius = (CELL_SIZE * 0.42) * (1 - ratio * 0.36);
    let bulgeBoost = 0;
    for (const bulge of bulges) {
      const dist = Math.abs(bulge.pos - index);
      if (dist < 1.35) {
        const bell = Math.cos((dist / 1.35) * (Math.PI / 2));
        bulgeBoost = Math.max(bulgeBoost, bell * (CELL_SIZE * 0.2));
      }
    }
    return baseRadius + bulgeBoost;
  }

  function drawSnake(delta, now) {
    const alpha = isGameOver ? 1 : Math.min(1, accumulator / moveInterval);

    if (!isGameOver) {
      if (chewTimer > 0) chewTimer = Math.max(0, chewTimer - delta);
      tonguePhase += delta * 0.008;
      const maxIdx = Math.max(1, snake.length - 1);
      const speedInSegments = (delta / moveInterval) * 1.35;
      for (let b = swallowingBulges.length - 1; b >= 0; b--) {
        swallowingBulges[b].pos += speedInSegments;
        if (swallowingBulges[b].pos > maxIdx + 0.4) swallowingBulges.splice(b, 1);
      }
    }

    const points = snake.map((seg, idx) => {
      const prev = prevSnake[idx] || seg;
      return {
        x: (prev.x + (seg.x - prev.x) * alpha) * CELL_SIZE + CELL_SIZE / 2,
        y: (prev.y + (seg.y - prev.y) * alpha) * CELL_SIZE + CELL_SIZE / 2
      };
    });

    const headPt = points[0];
    const fruitCenterX = fruit.x * CELL_SIZE + CELL_SIZE / 2;
    const fruitCenterY = fruit.y * CELL_SIZE + CELL_SIZE / 2;
    const distToFruitCells = Math.hypot(headPt.x - fruitCenterX, headPt.y - fruitCenterY) / CELL_SIZE;
    const nearFruit = !isGameOver && distToFruitCells <= 2.25;

    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = "rgba(10, 35, 65, 0.22)";
    ctx.lineWidth = CELL_SIZE * 0.82;
    ctx.beginPath();
    points.forEach((pt, idx) => {
      if (idx === 0) ctx.moveTo(pt.x, pt.y + 4);
      else ctx.lineTo(pt.x, pt.y + 4);
    });
    ctx.stroke();
    ctx.restore();

    for (let i = points.length - 1; i >= 1; i--) {
      const p1 = points[i];
      const p2 = points[i - 1];
      const r1 = getSegmentRadius(i, points.length, swallowingBulges);
      const r2 = getSegmentRadius(i - 1, points.length, swallowingBulges);
      ctx.strokeStyle = "#1e88e5";
      ctx.lineWidth = ((r1 + r2) * 0.5) * 2;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    }

    if (points.length > 1) {
      const tail = points[points.length - 1];
      const tailRadius = getSegmentRadius(points.length - 1, points.length, swallowingBulges);
      ctx.fillStyle = "#1e88e5";
      ctx.beginPath();
      ctx.arc(tail.x, tail.y, tailRadius, 0, Math.PI * 2);
      ctx.fill();
    }

    const angle = getDirectionAngle(direction);
    const chewOffset = chewTimer > 0 ? Math.sin(now * 0.045) * 2.2 : 0;
    const mouthOpenAmount = nearFruit ? 1 : (chewTimer > 0 ? Math.max(0, Math.sin(now * 0.045)) * 0.55 : 0);

    ctx.save();
    ctx.translate(headPt.x, headPt.y);
    ctx.rotate(angle);

    if (!nearFruit && chewTimer === 0 && Math.sin(tonguePhase) > 0.35) {
      const tongueLen = (6 + Math.sin(tonguePhase * 2) * 3);
      ctx.strokeStyle = "#ff4d6d";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(CELL_SIZE * 0.36, 0);
      ctx.lineTo(CELL_SIZE * 0.36 + tongueLen, 0);
      ctx.lineTo(CELL_SIZE * 0.36 + tongueLen + 3.5, -3);
      ctx.moveTo(CELL_SIZE * 0.36 + tongueLen, 0);
      ctx.lineTo(CELL_SIZE * 0.36 + tongueLen + 3.5, 3);
      ctx.stroke();
    }

    if (mouthOpenAmount > 0.05) {
      ctx.fillStyle = "#8e1b2c";
      ctx.beginPath();
      ctx.moveTo(CELL_SIZE * 0.12, -2);
      ctx.lineTo(CELL_SIZE * 0.48, -4.5 * mouthOpenAmount);
      ctx.lineTo(CELL_SIZE * 0.48, 5.5 * mouthOpenAmount);
      ctx.lineTo(CELL_SIZE * 0.12, 3);
      ctx.closePath();
      ctx.fill();
    }

    const headW = CELL_SIZE * 0.47 + chewOffset * 0.35;
    const headH = CELL_SIZE * 0.42 - chewOffset * 0.3;
    ctx.fillStyle = "#1976d2";
    ctx.beginPath();
    ctx.ellipse(0, chewOffset * 0.25, headW, headH, 0, 0, Math.PI * 2);
    ctx.fill();

    const eyeX = CELL_SIZE * 0.12;
    const eyeY = CELL_SIZE * 0.21;
    const eyeRadius = 3.5;

    [-1, 1].forEach(side => {
      const ey = side * eyeY;
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(eyeX, ey, eyeRadius, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#0b0f14";
      ctx.beginPath();
      ctx.arc(eyeX + 1.1, ey, 1.8, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(eyeX + 1.6, ey - 0.8, 0.8, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.restore();
  }

  function gameLoop(timestamp) {
    if (!lastTime) lastTime = timestamp;
    const delta = timestamp - lastTime;
    lastTime = timestamp;
    if (!isGameOver) {
      accumulator += delta;
      while (accumulator >= moveInterval) {
        step();
        accumulator -= moveInterval;
        if (isGameOver) break;
      }
    }
    drawBackground();
    drawHighlightedFruit(timestamp);
    drawSnake(delta, timestamp);
    requestAnimationFrame(gameLoop);
  }

  resetGame();
  requestAnimationFrame(gameLoop);
})();
</script>
</body>
</html>'''

b64_payload = base64.b64encode(raw_html.encode("utf-8")).decode("ascii")
html_decoded = base64.b64decode(b64_payload.encode("ascii")).decode("utf-8")

components.html(html_decoded, height=705, scrolling=False)
