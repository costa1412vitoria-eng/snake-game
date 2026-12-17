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

game_html = r"""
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
        gap: 10px;
        margin-bottom: 10px;
        padding: 10px 16px;
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        font-size: 1rem;
        font-weight: 600;
    }

    .score-group {
        display: flex;
        align-items: center;
        gap: 14px;
    }

    .badge {
        display: flex;
        align-items: center;
        gap: 5px;
    }

    .score-value {
        color: #58a6ff;
        font-size: 1.2rem;
    }

    .best-value {
        color: #ffd43b;
        font-size: 1.2rem;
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
        <div class="score-group">
            <div class="badge">
                <span>Placar:</span>
                <span id="score" class="score-value">0</span>
            </div>
            <div class="badge">
                <span>Recorde:</span>
                <span id="bestScore" class="best-value">0</span>
            </div>
        </div>
        <div class="badge">
            <span>Vel.:</span>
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

    let chewTimer = 0;
    let swallowingBulges = [];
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
        bestScoreEl.textContent = bestScore;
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

        const head = snake
