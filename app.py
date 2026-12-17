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
        /* Borda bem marcada ao redor da arena */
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

    // Configuração da grade (20 x 20 células ocupando exatamente 520x520)
    const GRID_COUNT = 20;
    const CELL_SIZE = canvas.width / GRID_COUNT; // 26px por linha/coluna

    const INITIAL_INTERVAL = 220; // ms por movimento (velocidade baixa no início)
    const MIN_INTERVAL = 65;      // velocidade máxima
    const SPEED_STEP = 10;        // diminui o intervalo a cada fruta

    let snake = [];
    let direction = { x: 1, y: 0 };
    let nextDirection = { x: 1, y: 0 };
    let fruit = { x: 12, y: 10, emoji: FRUITS[0] };
    let score = 0;
    let moveInterval = INITIAL_INTERVAL;
    let lastTime = 0;
    let accumulator = 0;
    let isGameOver = false;
    let animationFrameId = null;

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

        direction = { x: 1, y: 0 };
        nextDirection = { x: 1, y: 0 };

        // Cobrinha começa no meio ocupando 3 células seguidas da grade
        snake = [
            { x: 6, y: 10 },
            { x: 5, y: 10 },
            { x: 4, y: 10 }
        ];

        fruit = randomFruit();
        overlayEl.classList.remove("visible");
        updateHUD();
        canvas.focus();

        if (animationFrameId) {
            cancelAnimationFrame(animationFrameId);
        }
        animationFrameId = requestAnimationFrame(gameLoop);
    }

    // Controle pelas setas do teclado (e WASD)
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
        direction = nextDirection;
        const head = snake[0];

        const newX = head.x + direction.x;
        const newY = head.y + direction.y;

        // Encerrou o jogo se encostar nas bordas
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

        snake.unshift({ x: newX, y: newY });

        // Verifica se comeu a fruta
        if (newX === fruit.x && newY === fruit.y) {
            score += 1;
            moveInterval = Math.max(MIN_INTERVAL, moveInterval - SPEED_STEP);
            fruit = randomFruit(fruit.emoji);
            updateHUD();
        } else {
            snake.pop();
        }
    }

    function endGame() {
        isGameOver = true;
        finalScoreEl.textContent = score;
        overlayEl.classList.add("visible");
    }

    // Fundo xadrez em tons de verde
    function drawBackground() {
        for (let row = 0; row < GRID_COUNT; row++) {
            for (let col = 0; col < GRID_COUNT; col++) {
                ctx.fillStyle = (row + col) % 2 === 0 ? "#aad751" : "#a2d149";
                ctx.fillRect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE);
            }
        }
    }

    function draw() {
        drawBackground();

        // Desenha a fruta centralizada na célula da grade
        ctx.font = `${Math.floor(CELL_SIZE * 0.8)}px Arial`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(
            fruit.emoji,
            fruit.x * CELL_SIZE + CELL_SIZE / 2,
            fruit.y * CELL_SIZE + CELL_SIZE / 2 + 1
        );

        // Desenha a cobrinha azul ocupando exatamente cada célula da linha do fundo
        snake.forEach((seg, index) => {
            const x = seg.x * CELL_SIZE;
            const y = seg.y * CELL_SIZE;
            const isHead = index === 0;

            ctx.fillStyle = isHead ? "#1565c0" : (index % 2 === 0 ? "#2196f3" : "#1e88e5");
            ctx.fillRect(x, y, CELL_SIZE, CELL_SIZE);

            // Borda sutil para destacar cada gomo da cobrinha
            ctx.strokeStyle = "#0d47a1";
            ctx.lineWidth = 1;
            ctx.strokeRect(x, y, CELL_SIZE, CELL_SIZE);

            // Olhos brancos com pupila escura na cabeça seguindo a direção do movimento
            if (isHead) {
                const rOuter = 3.2;
                const rInner = 1.6;
                let e1x, e1y, e2x, e2y;

                if (direction.x === 1) {
                    e1x = x + CELL_SIZE - 7; e1y = y + 7;
                    e2x = x + CELL_SIZE - 7; e2y = y + CELL_SIZE - 7;
                } else if (direction.x === -1) {
                    e1x = x + 7; e1y = y + 7;
                    e2x = x + 7; e2y = y + CELL_SIZE - 7;
                } else if (direction.y === -1) {
                    e1x = x + 7; e1y = y + 7;
                    e2x = x + CELL_SIZE - 7; e2y = y + 7;
                } else {
                    e1x = x + 7; e1y = y + CELL_SIZE - 7;
                    e2x = x + CELL_SIZE - 7; e2y = y + CELL_SIZE - 7;
                }

                ctx.fillStyle = "#ffffff";
                ctx.beginPath();
                ctx.arc(e1x, e1y, rOuter, 0, Math.PI * 2);
                ctx.arc(e2x, e2y, rOuter, 0, Math.PI * 2);
                ctx.fill();

                ctx.fillStyle = "#0b0f14";
                ctx.beginPath();
                ctx.arc(e1x + direction.x * 1, e1y + direction.y * 1, rInner, 0, Math.PI * 2);
                ctx.arc(e2x + direction.x * 1, e2y + direction.y * 1, rInner, 0, Math.PI * 2);
                ctx.fill();
            }
        });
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

components.html(game_html, height=705, scrolling=False)
