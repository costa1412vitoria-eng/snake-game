import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered"
)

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
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Jogo da Cobrinha</title>
<style>
    * {
        box-sizing: border-box;
        user-select: none;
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
    }

    .hud {
        width: 100%;
        max-width: 536px;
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
        color: #58a6ff;
        font-size: 1.25rem;
    }

    .fruit-value {
        font-size: 1.2rem;
    }

    .canvas-wrapper {
        position: relative;
        width: 100%;
        max-width: 536px;
        aspect-ratio: 1 / 1;
        border-radius: 8px;
        overflow: hidden;
        border: 8px solid #578a34;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
        background: #578a34;
    }

    canvas {
        display: block;
        width: 100%;
        height: 100%;
        outline: none;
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
        color: #58a6ff;
        font-weight: 700;
        font-size: 1.6rem;
    }

    .btn-restart {
        margin-top: 8px;
        padding: 12px 28px;
        font-size: 1rem;
        font-weight: 600;
        color: #ffffff;
        background: linear-gradient(135deg, #1976d2, #2196f3);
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
        max-width: 536px;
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
    const speedLabelEl = document.getElementById("speedLabel");
    const currentFruitEl = document.getElementById("currentFruit");
    const overlayEl = document.getElementById("gameOverOverlay");
    const finalScoreEl = document.getElementById("finalScore");
    const restartBtn = document.getElementById("restartBtn");

    const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍊", "🍉", "🍒", "🥝"];

    // Grade 20x20 ocupando exatamente 520x520
    const GRID_COUNT = 20;
    const CELL_SIZE = canvas.width / GRID_COUNT; // 26px

    const INITIAL_INTERVAL = 210; // Velocidade baixa no início
    const MIN_INTERVAL = 65;
    const SPEED_STEP = 9;

    let snake = [];
    let prevSnake = [];
    let direction = { x: 1, y: 0 };
    let nextDirection = { x: 1, y: 0 };
    let fruit = { x: 12, y: 10, emoji: FRUITS[0] };
    let score = 0;
    let moveInterval = INITIAL_INTERVAL;
    let lastTime = 0;
    let accumulator = 0;
    let isGameOver = false;
    let animationFrameId = null;

    // Estados de animação da cobrinha
    let chewTimer = 0;          // Tempo restante mastigando (ms)
    let swallowingBulges = [];  // Lista de volumes passando pelo corpo: { pos: float }
    let tonguePhase = 0;

    function cloneSnake(arr) {
        return arr.map(seg => ({ x: seg.x, y: seg.y }));
    }

    function randomFruit(excludeEmoji = null) {
        const options = FRUITS.filter(f => f !== excludeEmoji);
        const emoji = options[Math.floor(Math.random() * options.length)];

        let x, y;
        let occupied = true;
        while (occupied) {
            x = Math.floor(Math.random() * GRID_COUNT);
            y = Math.floor(Math.random() * GRID_COUNT);
            occupied = snake.some(seg => seg.x === x && seg.y === y);
        }

        return { x, y, emoji };
    }

    function updateHUD() {
        scoreEl.textContent = score;
        const speedMultiplier = (INITIAL_INTERVAL / moveInterval).toFixed(1);
        speedLabelEl.textContent = `${speedMultiplier}x`;
        currentFruitEl.textContent = fruit.emoji;
    }

    function resetGame() {
        score = 0;
        moveInterval = INITIAL_INTERVAL;
        isGameOver = false;
        accumulator = 0;
        lastTime = 0;
        chewTimer = 0;
        swallowingBulges = [];
        tonguePhase = 0;

        direction = { x: 1, y: 0 };
        nextDirection = { x: 1, y: 0 };

        snake = [
            { x: 6, y: 10 },
            { x: 5, y: 10 },
            { x: 4, y: 10 }
        ];
        prevSnake = cloneSnake(snake);

        fruit = randomFruit();
        overlayEl.classList.remove("visible");
        updateHUD();
        canvas.focus();

        if (animationFrameId) {
            cancelAnimationFrame(animationFrameId);
        }
        animationFrameId = requestAnimationFrame(gameLoop);
    }

    window.addEventListener("keydown", (e) => {
        const key = e.key;

        if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].includes(key)) {
            e.preventDefault();
        }

        if (isGameOver && (key === "Enter" || key === " ")) {
            resetGame();
            return;
        }

        if ((key === "ArrowUp" || key === "w" || key === "W") && direction.y !== 1) {
            nextDirection = { x: 0, y: -1 };
        } else if ((key === "ArrowDown" || key === "s" || key === "S") && direction.y !== -1) {
            nextDirection = { x: 0, y: 1 };
        } else if ((key === "ArrowLeft" || key === "a" || key === "A") && direction.x !== 1) {
            nextDirection = { x: -1, y: 0 };
        } else if ((key === "ArrowRight" || key === "d" || key === "D") && direction.x !== -1) {
            nextDirection = { x: 1, y: 0 };
        }
    });

    canvas.addEventListener("click", () => canvas.focus());
    restartBtn.addEventListener("click", resetGame);

    function step() {
        prevSnake = cloneSnake(snake);
        direction = nextDirection;

        const head = snake[0];
        const newX = head.x + direction.x;
        const newY = head.y + direction.y;

        // Encerra o jogo se encostar nas bordas
        if (newX < 0 || newX >= GRID_COUNT || newY < 0 || newY >= GRID_COUNT) {
            endGame();
            return;
        }

        // Verifica colisão com o próprio corpo
        const hitSelf = snake.some(seg => seg.x === newX && seg.y === newY);
        if (hitSelf) {
            endGame();
            return;
        }

        const ateFruit = newX === fruit.x && newY === fruit.y;
        snake.unshift({ x: newX, y: newY });

        if (ateFruit) {
            score += 1;
            moveInterval = Math.max(MIN_INTERVAL, moveInterval - SPEED_STEP);
            chewTimer = 420; // Mastiga levemente por ~0,42s
            swallowingBulges.push({ pos: 0.4 }); // Inicia um volume logo atrás da cabeça
            fruit = randomFruit(fruit.emoji);
            updateHUD();
        } else {
            snake.pop();
            // Garante que prevSnake tenha o mesmo tamanho para interpolar bem
            if (prevSnake.length > snake.length) {
                prevSnake.pop();
            }
        }
    }

    function endGame() {
        isGameOver = true;
        finalScoreEl.textContent = score;
        overlayEl.classList.add("visible");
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

        // Sombra suave no chão para destacar a fruta
        ctx.fillStyle = "rgba(20, 45, 10, 0.28)";
        ctx.beginPath();
        ctx.ellipse(cx, cy + CELL_SIZE * 0.28, CELL_SIZE * 0.34 * pulse, CELL_SIZE * 0.14, 0, 0, Math.PI * 2);
        ctx.fill();

        // Halo sutil de destaque atrás da fruta
        const grad = ctx.createRadialGradient(cx, cy, 2, cx, cy, CELL_SIZE * 0.56 * pulse);
        grad.addColorStop(0, "rgba(255, 255, 255, 0.45)");
        grad.addColorStop(1, "rgba(255, 255, 255, 0)");
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(cx, cy, CELL_SIZE * 0.56 * pulse, 0, Math.PI * 2);
        ctx.fill();

        // Emoji da fruta maior e centralizado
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

    function drawSnake(t, delta, now) {
        const alpha = isGameOver ? 1 : Math.min(1, accumulator / moveInterval);

        if (!isGameOver) {
            if (chewTimer > 0) {
                chewTimer = Math.max(0, chewTimer - delta);
            }
            tonguePhase += delta * 0.008;

            // Avança os volumes engolidos ao longo do comprimento da cobrinha
            const maxIdx = Math.max(1, snake.length - 1);
            const speedInSegments = (delta / moveInterval) * 1.35;
            for (let b = swallowingBulges.length - 1; b >= 0; b--) {
                swallowingBulges[b].pos += speedInSegments;
                if (swallowingBulges[b].pos > maxIdx + 0.4) {
                    swallowingBulges.splice(b, 1);
                }
            }
        }

        // Calcula posições interpoladas (centros em pixels) de cada segmento
        const points = snake.map((seg, idx) => {
            const prev = prevSnake[idx] || seg;
            const ix = prev.x + (seg.x - prev.x) * alpha;
            const iy = prev.y + (seg.y - prev.y) * alpha;
            return {
                x: ix * CELL_SIZE + CELL_SIZE / 2,
                y: iy * CELL_SIZE + CELL_SIZE / 2
            };
        });

        // Verifica se a cabeça está perto da fruta (até 2.2 células de distância)
        const headPt = points[0];
        const fruitCenterX = fruit.x * CELL_SIZE + CELL_SIZE / 2;
        const fruitCenterY = fruit.y * CELL_SIZE + CELL_SIZE / 2;
        const distToFruitCells = Math.hypot(headPt.x - fruitCenterX, headPt.y - fruitCenterY) / CELL_SIZE;
        const nearFruit = !isGameOver && distToFruitCells <= 2.25;

        // Sombra suave sob todo o corpo da cobrinha
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.strokeStyle = "rgba(10, 35, 65, 0.22)";
        ctx.lineWidth = CELL_SIZE * 0.84;
        ctx.beginPath();
        points.forEach((pt, idx) => {
            if (idx === 0) ctx.moveTo(pt.x, pt.y + 4);
            else ctx.lineTo(pt.x, pt.y + 4);
        });
        ctx.stroke();
        ctx.restore();

        // Desenha os segmentos da cauda até o pescoço (deixando a cabeça por cima)
        for (let i = points.length - 1; i >= 1; i--) {
            const pt = points[i];
            const progressFromTail = i / Math.max(1, points.length - 1); // 0 = cabeça, 1 = cauda
            const baseRadius = (CELL_SIZE * 0.43) * (1 - progressFromTail * 0.36);

            // Calcula o volume extra se algum "bolo" estiver passando por este segmento
            let bulgeBoost = 0;
            for (const bulge of swallowingBulges) {
                const dist = Math.abs(bulge.pos - i);
                if (dist < 1.35) {
                    const bell = Math.cos((dist / 1.35) * (Math.PI / 2));
                    bulgeBoost = Math.max(bulgeBoost, bell * (CELL_SIZE * 0.22));
                }
            }

            const r = baseRadius + bulgeBoost;

            // Conecta suavemente ao segmento anterior para formar um corpo contínuo e elegante
            const nextPt = points[i - 1];
            ctx.strokeStyle = bulgeBoost > 1 ? "#42a5f5" : (i % 2 === 0 ? "#1e88e5" : "#1976d2");
            ctx.lineWidth = r * 2;
            ctx.lineCap = "round";
            ctx.beginPath();
            ctx.moveTo(pt.x, pt.y);
            ctx.lineTo(nextPt.x, nextPt.y);
            ctx.stroke();

            // Brilho sutil no topo do segmento
            ctx.fillStyle = i % 2 === 0 ? "#2196f3" : "#1e88e5";
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, r, 0, Math.PI * 2);
            ctx.fill();
        }

        // Desenha a cabeça com boca aberta (ao chegar perto) ou mastigando (ao comer)
        const angle = getDirectionAngle(direction);
        const chewOffset = chewTimer > 0 ? Math.sin(now * 0.045) * 2.2 : 0;
        const mouthOpenAmount = nearFruit ? 1 : (chewTimer > 0 ? Math.max(0, Math.sin(now * 0.045)) * 0.55 : 0);

        ctx.save();
        ctx.translate(headPt.x, headPt.y);
        ctx.rotate(angle);

        // Língua bifurcada animada quando não está com a boca aberta para a fruta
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

        // Se estiver perto da fruta, abre a boca (mandíbula inferior abaixa e mostra interior vermelho)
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

        // Cabeça da cobrinha com leve movimento de mastigação
        const headW = CELL_SIZE * 0.48 + chewOffset * 0.4;
        const headH = CELL_SIZE * 0.44 - chewOffset * 0.35;

        const headGrad = ctx.createLinearGradient(-headW, -headH, headW, headH);
        headGrad.addColorStop(0, "#42a5f5");
        headGrad.addColorStop(1, "#1565c0");

        ctx.fillStyle = headGrad;
        ctx.beginPath();
        ctx.ellipse(0, chewOffset * 0.3, headW, headH, 0, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = "#0d47a1";
        ctx.lineWidth = 1.5;
        ctx.stroke();

        // Olhos expressivos
        const eyeX = CELL_SIZE * 0.12;
        const eyeY = CELL_SIZE * 0.22;
        const eyeRadius = 3.6;

        [-1, 1].forEach(side => {
            const ey = side * eyeY;
            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.arc(eyeX, ey, eyeRadius, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = "#0b0f14";
            ctx.beginPath();
            ctx.arc(eyeX + 1.1, ey, 1.85, 0, Math.PI * 2);
            ctx.fill();

            // Brilho no olho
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
        drawSnake(timestamp, delta, timestamp);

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

components.html(game_html, height=705, scrolling=False)
