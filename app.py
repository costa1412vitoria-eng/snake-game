import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered"
)

# Estilo para deixar a interface do Streamlit mais limpa e integrada ao jogo
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
        }
        #MainMenu, footer {
            visibility: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>Jogo da Cobrinha</title>
<style>
    * {
        box-sizing: border-box;
        user-select: none;
        -webkit-user-select: none;
    }

    body {
        margin: 0;
        padding: 12px;
        background: #0e1117;
        color: #f0f2f6;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        touch-action: none;
    }

    .hud {
        width: 100%;
        max-width: 520px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        padding: 10px 16px;
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        font-size: 1.05rem;
        font-weight: 600;
    }

    .badge {
        display: flex;
        align-items: center;
        gap: 6px;
    }

    .score-value {
        color: #3fb950;
        font-size: 1.25rem;
    }

    .fruit-value {
        font-size: 1.2rem;
    }

    .canvas-wrapper {
        position: relative;
        width: 100%;
        max-width: 520px;
        aspect-ratio: 1 / 1;
        border-radius: 14px;
        overflow: hidden;
        border: 2px solid #30363d;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
        background: #0b0f14;
    }

    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
        touch-action: none;
    }

    .overlay {
        position: absolute;
        inset: 0;
        background: rgba(11, 15, 20, 0.86);
        backdrop-filter: blur(4px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 20px;
        gap: 14px;
    }

    .overlay.visible {
        display: flex;
    }

    .overlay h2 {
        margin: 0;
        font-size: 2rem;
        color: #ff6b6b;
        letter-spacing: 0.5px;
    }

    .overlay p {
        margin: 0;
        font-size: 1.2rem;
        color: #e6edf3;
    }

    .final-score {
        color: #3fb950;
        font-weight: 700;
        font-size: 1.6rem;
    }

    .btn-restart {
        margin-top: 8px;
        padding: 12px 28px;
        font-size: 1rem;
        font-weight: 600;
        color: #ffffff;
        background: linear-gradient(135deg, #238636, #2ea043);
        border: none;
        border-radius: 10px;
        cursor: pointer;
        transition: transform 0.12s ease, filter 0.15s ease;
    }

    .btn-restart:hover {
        filter: brightness(1.12);
    }

    .btn-restart:active {
        transform: scale(0.96);
    }

    .hint {
        margin-top: 10px;
        font-size: 0.85rem;
        color: #8b949e;
        text-align: center;
        max-width: 520px;
    }
</style>
</head>
<body>

    <div class="hud">
        <div class="badge">
            <span>Placar:</span>
            <span id="score" class="score-value">0</span>
        </div>
        <div class="badge">
            <span>Velocidade:</span>
            <span id="speedLabel">1.0x</span>
        </div>
        <div class="badge">
            <span>Fruta:</span>
            <span id="currentFruit" class="fruit-value">🍎</span>
        </div>
    </div>

    <div class="canvas-wrapper">
        <canvas id="gameCanvas" width="520" height="520"></canvas>

        <div id="gameOverOverlay" class="overlay">
            <h2>Fim de Jogo</h2>
            <p>Placar final: <span id="finalScore" class="final-score">0</span></p>
            <button id="restartBtn" class="btn-restart" type="button">Reiniciar</button>
        </div>
    </div>

    <div class="hint">
        Desktop: mova o ponteiro do mouse para guiar a cobrinha.<br>
        Mobile: toque e arraste o dedo na tela para controlar a direção.
    </div>

<script>
(() => {
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");

    const scoreEl = document.getElementById("score");
    const speedLabelEl = document.getElementById("speedLabel");
    const currentFruitEl = document.getElementById("currentFruit");
    const overlayEl = document.getElementById("gameOverOverlay");
    const finalScoreEl = document.getElementById("finalScore");
    const restartBtn = document.getElementById("restartBtn");

    const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍉", "🍒", "🥝"];

    const WIDTH = canvas.width;
    const HEIGHT = canvas.height;
    const SEGMENT_RADIUS = 10;
    const FRUIT_RADIUS = 13;
    const INITIAL_SPEED = 1.9;        // Velocidade baixa no início
    const SPEED_INCREMENT = 0.22;     // Aumento de velocidade a cada fruta
    const MAX_SPEED = 6.5;
    const SEGMENT_SPACING = 6.5;      // Distância entre os pontos do corpo

    let snake = [];
    let targetLength = 18;            // Quantidade de pontos no corpo
    let angle = 0;
    let targetAngle = 0;
    let speed = INITIAL_SPEED;
    let score = 0;
    let fruit = { x: 320, y: 260, emoji: FRUITS[0] };
    let isGameOver = false;
    let pointerActive = false;
    let pointerX = WIDTH / 2;
    let pointerY = HEIGHT / 2;
    let animationFrameId = null;

    function randomFruit(excludeEmoji = null) {
        const options = FRUITS.filter(f => f !== excludeEmoji);
        const emoji = options[Math.floor(Math.random() * options.length)];

        const margin = 35;
        let x, y;
        let safe = false;
        let attempts = 0;

        while (!safe && attempts < 40) {
            x = margin + Math.random() * (WIDTH - margin * 2);
            y = margin + Math.random() * (HEIGHT - margin * 2);
            safe = snake.every(seg => Math.hypot(seg.x - x, seg.y - y) > 36);
            attempts++;
        }

        return { x, y, emoji };
    }

    function updateHUD() {
        scoreEl.textContent = score;
        const speedMultiplier = (speed / INITIAL_SPEED).toFixed(1);
        speedLabelEl.textContent = `${speedMultiplier}x`;
        currentFruitEl.textContent = fruit.emoji;
    }

    function resetGame() {
        score = 0;
        speed = INITIAL_SPEED;
        isGameOver = false;
        angle = 0;
        targetAngle = 0;
        pointerActive = false;
        targetLength = 18;

        const startX = WIDTH * 0.35;
        const startY = HEIGHT * 0.5;
        snake = [];
        for (let i = 0; i < targetLength; i++) {
            snake.push({
                x: startX - i * (SEGMENT_SPACING * 0.6),
                y: startY
            });
        }

        fruit = randomFruit();
        overlayEl.classList.remove("visible");
        updateHUD();

        if (animationFrameId) {
            cancelAnimationFrame(animationFrameId);
        }
        gameLoop();
    }

    function updatePointerPosition(clientX, clientY) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = WIDTH / rect.width;
        const scaleY = HEIGHT / rect.height;
        pointerX = (clientX - rect.left) * scaleX;
        pointerY = (clientY - rect.top) * scaleY;
        pointerActive = true;
    }

    // Controle por Mouse (Desktop)
    canvas.addEventListener("mousemove", (e) => {
        if (isGameOver) return;
        updatePointerPosition(e.clientX, e.clientY);
    });

    canvas.addEventListener("mousedown", (e) => {
        if (isGameOver) return;
        updatePointerPosition(e.clientX, e.clientY);
    });

    // Controle por Touch (Mobile)
    canvas.addEventListener("touchstart", (e) => {
        if (isGameOver) return;
        e.preventDefault();
        const touch = e.touches[0];
        updatePointerPosition(touch.clientX, touch.clientY);
    }, { passive: false });

    canvas.addEventListener("touchmove", (e) => {
        if (isGameOver) return;
        e.preventDefault();
        const touch = e.touches[0];
        updatePointerPosition(touch.clientX, touch.clientY);
    }, { passive: false });

    restartBtn.addEventListener("click", resetGame);

    function normalizeAngle(a) {
        while (a > Math.PI) a -= Math.PI * 2;
        while (a < -Math.PI) a += Math.PI * 2;
        return a;
    }

    function update() {
        if (isGameOver) return;

        const head = snake[0];

        // Atualiza o ângulo em direção ao ponteiro do mouse/toque
        if (pointerActive) {
            const dx = pointerX - head.x;
            const dy = pointerY - head.y;
            if (Math.hypot(dx, dy) > 8) {
                targetAngle = Math.atan2(dy, dx);
            }
        }

        // Rotação suave para evitar giros bruscos que geram autocolisão acidental
        const diff = normalizeAngle(targetAngle - angle);
        const turnRate = 0.14;
        angle += diff * turnRate;

        // Nova posição da cabeça (sem obstáculos e atravessando bordas suavemente)
        let newX = head.x + Math.cos(angle) * speed;
        let newY = head.y + Math.sin(angle) * speed;

        if (newX < 0) newX += WIDTH;
        if (newX > WIDTH) newX -= WIDTH;
        if (newY < 0) newY += HEIGHT;
        if (newY > HEIGHT) newY -= HEIGHT;

        // Insere nova cabeça
        snake.unshift({ x: newX, y: newY });

        // Mantém o espaçamento uniforme apenas quando o corpo se afasta
        for (let i = 1; i < snake.length; i++) {
            const prev = snake[i - 1];
            const curr = snake[i];
            let dx = prev.x - curr.x;
            let dy = prev.y - curr.y;

            // Corrige cálculo de distância quando atravessa a borda (wrap-around)
            if (dx > WIDTH / 2) dx -= WIDTH;
            if (dx < -WIDTH / 2) dx += WIDTH;
            if (dy > HEIGHT / 2) dy -= HEIGHT;
            if (dy < -HEIGHT / 2) dy += HEIGHT;

            const dist = Math.hypot(dx, dy);
            if (dist > SEGMENT_SPACING) {
                const moveRatio = (dist - SEGMENT_SPACING) / dist;
                curr.x += dx * moveRatio;
                curr.y += dy * moveRatio;

                if (curr.x < 0) curr.x += WIDTH;
                if (curr.x > WIDTH) curr.x -= WIDTH;
                if (curr.y < 0) curr.y += HEIGHT;
                if (curr.y > HEIGHT) curr.y -= HEIGHT;
            }
        }

        // Limita ao tamanho atual da cobrinha
        while (snake.length > targetLength) {
            snake.pop();
        }

        // Verifica se comeu a fruta
        const distToFruit = Math.hypot(newX - fruit.x, newY - fruit.y);
        if (distToFruit < SEGMENT_RADIUS + FRUIT_RADIUS) {
            score += 1;
            targetLength += 8; // Aumenta o tamanho da cobrinha
            speed = Math.min(MAX_SPEED, speed + SPEED_INCREMENT); // Aumenta velocidade
            fruit = randomFruit(fruit.emoji); // Troca a fruta e a posição
            updateHUD();
        }

        // Verifica colisão com o próprio corpo (ignora os primeiros segmentos próximos da cabeça)
        const ignoreSegments = 18;
        for (let i = ignoreSegments; i < snake.length; i++) {
            const seg = snake[i];
            const dx = newX - seg.x;
            const dy = newY - seg.y;
            const dist = Math.hypot(dx, dy);

            if (dist < SEGMENT_RADIUS * 1.15) {
                endGame();
                return;
            }
        }
    }

    function endGame() {
        isGameOver = true;
        finalScoreEl.textContent = score;
        overlayEl.classList.add("visible");
    }

    function drawGrid() {
        ctx.strokeStyle = "rgba(48, 54, 61, 0.25)";
        ctx.lineWidth = 1;
        const step = 40;
        for (let x = 0; x <= WIDTH; x += step) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, HEIGHT);
            ctx.stroke();
        }
        for (let y = 0; y <= HEIGHT; y += step) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(WIDTH, y);
            ctx.stroke();
        }
    }

    function draw() {
        ctx.clearRect(0, 0, WIDTH, HEIGHT);
        drawGrid();

        // Desenha a fruta
        ctx.font = "24px Arial";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(fruit.emoji, fruit.x, fruit.y);

        // Desenha o corpo da cobrinha (da cauda para a cabeça)
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const isHead = i === 0;
            const ratio = 1 - i / snake.length;
            const radius = isHead ? SEGMENT_RADIUS + 2 : Math.max(5.5, SEGMENT_RADIUS * (0.65 + 0.35 * ratio));

            ctx.beginPath();
            ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
            ctx.fillStyle = isHead ? "#56d364" : `rgb(${Math.floor(35 + ratio * 25)}, ${Math.floor(140 + ratio * 65)}, ${Math.floor(65 + ratio * 30)})`;
            ctx.fill();

            if (isHead) {
                // Olhos voltados para a direção do movimento
                const eyeOffset = 5;
                const eyeSpread = 0.55;
                const eye1X = seg.x + Math.cos(angle + eyeSpread) * eyeOffset;
                const eye1Y = seg.y + Math.sin(angle + eyeSpread) * eyeOffset;
                const eye2X = seg.x + Math.cos(angle - eyeSpread) * eyeOffset;
                const eye2Y = seg.y + Math.sin(angle - eyeSpread) * eyeOffset;

                ctx.fillStyle = "#0b0f14";
                ctx.beginPath();
                ctx.arc(eye1X, eye1Y, 2.2, 0, Math.PI * 2);
                ctx.arc(eye2X, eye2Y, 2.2, 0, Math.PI * 2);
                ctx.fill();
            }
        }
    }

    function gameLoop() {
        update();
        draw();
        if (!isGameOver) {
            animationFrameId = requestAnimationFrame(gameLoop);
        }
    }

    resetGame();
})();
</script>
</body>
</html>
"""

components.html(game_html, height=690, scrolling=False)
