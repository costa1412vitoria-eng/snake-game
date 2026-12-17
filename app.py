import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha 3D",
    page_icon="🐍",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 0.8rem;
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
<title>Jogo da Cobrinha 3D</title>
<style>
    * {
        box-sizing: border-box;
        user-select: none;
    }

    body {
        margin: 0;
        padding: 10px;
        background: #0e1117;
        color: #f0f2f6;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        overflow: hidden;
    }

    .hud {
        width: 100%;
        max-width: 600px;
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

    .canvas-wrapper {
        position: relative;
        width: 100%;
        max-width: 600px;
        height: 520px;
        border-radius: 12px;
        overflow: hidden;
        border: 4px solid #578a34;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
        background: #102014;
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
        background: rgba(11, 15, 20, 0.84);
        backdrop-filter: blur(4px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 20px;
        gap: 14px;
        z-index: 10;
    }

    .overlay.visible {
        display: flex;
    }

    .overlay h2 {
        margin: 0;
        font-size: 2.1rem;
        color: #ff6b6b;
        letter-spacing: 0.5px;
    }

    .overlay p {
        margin: 0;
        font-size: 1.25rem;
        color: #e6edf3;
    }

    .final-score {
        color: #58a6ff;
        font-weight: 700;
        font-size: 1.7rem;
    }

    .btn-restart {
        margin-top: 8px;
        padding: 12px 30px;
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
    }
</style>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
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
            <span id="currentFruit">🍎</span>
        </div>
    </div>

    <div class="canvas-wrapper" id="stage" tabindex="0">
        <div id="gameOverOverlay" class="overlay">
            <h2>Fim de Jogo</h2>
            <p>Placar final: <span id="finalScore" class="final-score">0</span></p>
            <button id="restartBtn" class="btn-restart" type="button">Reiniciar</button>
        </div>
    </div>

    <div class="hint">
        Clique na arena se necessário e use as <strong>setas do teclado</strong> (ou W, A, S, D). Cuidado com as bordas!
    </div>

<script>
(() => {
    const stage = document.getElementById("stage");
    const scoreEl = document.getElementById("score");
    const speedLabelEl = document.getElementById("speedLabel");
    const currentFruitEl = document.getElementById("currentFruit");
    const overlayEl = document.getElementById("gameOverOverlay");
    const finalScoreEl = document.getElementById("finalScore");
    const restartBtn = document.getElementById("restartBtn");

    const GRID_COUNT = 20;
    const HALF = GRID_COUNT / 2;
    const INITIAL_INTERVAL = 220;
    const MIN_INTERVAL = 70;
    const SPEED_STEP = 10;

    const FRUITS = [
        { emoji: "🍎", color: 0xe53935 },
        { emoji: "🍊", color: 0xfb8c00 },
        { emoji: "🍌", color: 0xfdd835 },
        { emoji: "🍇", color: 0x8e24aa },
        { emoji: "🍓", color: 0xd81b60 },
        { emoji: "🍉", color: 0x43a047 },
        { emoji: "🍒", color: 0xc62828 },
    ];

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x101820);

    const width = stage.clientWidth || 600;
    const height = stage.clientHeight || 520;

    const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100);
    camera.position.set(0, 22, 16.5);
    camera.lookAt(0, 0, 0.8);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    stage.appendChild(renderer.domElement);

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.72);
    scene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
    dirLight.position.set(12, 26, 14);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    dirLight.shadow.camera.left = -13;
    dirLight.shadow.camera.right = 13;
    dirLight.shadow.camera.top = 13;
    dirLight.shadow.camera.bottom = -13;
    scene.add(dirLight);

    // Fundo xadrez em tons de verde
    const tileGeo = new THREE.BoxGeometry(1, 0.25, 1);
    const greenLight = new THREE.MeshStandardMaterial({ color: 0xaad751, roughness: 0.9 });
    const greenDark = new THREE.MeshStandardMaterial({ color: 0xa2d149, roughness: 0.9 });

    for (let z = 0; z < GRID_COUNT; z++) {
        for (let x = 0; x < GRID_COUNT; x++) {
            const tile = new THREE.Mesh(tileGeo, (x + z) % 2 === 0 ? greenLight : greenDark);
            tile.position.set(x - HALF + 0.5, -0.125, z - HALF + 0.5);
            tile.receiveShadow = true;
            scene.add(tile);
        }
    }

    // Bordas marcadas ao redor da arena
    const wallMat = new THREE.MeshStandardMaterial({ color: 0x4b7a2c, roughness: 0.7 });
    const wallThickness = 0.65;
    const wallHeight = 0.95;

    const topWall = new THREE.Mesh(
        new THREE.BoxGeometry(GRID_COUNT + wallThickness * 2, wallHeight, wallThickness),
