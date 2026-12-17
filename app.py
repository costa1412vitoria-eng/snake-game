import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Defesa Espacial",
    page_icon="🚀",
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

game_html = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>Defesa Espacial</title>
<style>
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  body {
    margin: 0; padding: 10px; background: #0b0f17; color: #f0f6fc;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex; flex-direction: column; align-items: center; overflow: hidden;
    touch-action: none;
  }
  .hud {
    width: 100%; max-width: 600px; display: flex; justify-content: space-between;
    align-items: center; margin-bottom: 10px; padding: 10px 16px;
    background: #141a26; border: 1px solid #2b3548; border-radius: 12px;
    font-size: 0.98rem; font-weight: 600;
  }
  .hud span.val { color: #58a6ff; font-size: 1.15rem; margin-left: 4px; }
  .hud span.lives { color: #ff6b6b; letter-spacing: 2px; font-size: 1.1rem; margin-left: 4px; }
  .stage-wrap {
    position: relative; width: 100%; max-width: 600px; aspect-ratio: 4 / 3;
    border-radius: 12px; overflow: hidden; border: 2px solid #2b3548;
    box-shadow: 0 14px 36px rgba(0,0,0,0.6); background: #050811;
  }
  canvas { display: block; width: 100%; height: 100%; outline: none; }
  .overlay {
    position: absolute; inset: 0; background: rgba(7, 10, 18, 0.86);
    backdrop-filter: blur(4px); display: none; flex-direction: column;
    align-items: center; justify-content: center; text-align: center;
    padding: 20px; gap: 12px;
  }
  .overlay.visible { display: flex; }
  .overlay h2 { margin: 0; font-size: 2rem; color: #ff6b6b; }
  .overlay p { margin: 0; font-size: 1.15rem; color: #e6edf3; }
  .overlay .highlight { color: #58a6ff; font-weight: 700; }
  .btn-restart {
    margin-top: 8px; padding: 12px 28px; font-size: 1rem; font-weight: 600;
    color: #fff; background: linear-gradient(135deg, #1f6feb, #388bfd);
    border: none; border-radius: 10px; cursor: pointer;
  }
  .btn-restart:hover { filter: brightness(1.12); }
  .hint {
    margin-top: 8px; font-size: 0.83rem; color: #8b949e; text-align: center; max-width: 600px;
  }
</style>
</head>
<body>
  <div class="hud">
    <div>Placar:<span id="score" class="val">0</span></div>
    <div>Onda:<span id="wave" class="val">1</span></div>
    <div>Vidas:<span id="lives" class="lives">♥♥♥</span></div>
  </div>

  <div class="stage-wrap">
    <canvas id="game" width="600" height="450" tabindex="0"></canvas>
    <div id="overlay" class="overlay">
      <h2>Fim de Jogo</h2>
      <p>Placar final: <span id="finalScore" class="highlight">0</span></p>
      <p>Onda alcançada: <span id="finalWave" class="highlight">1</span></p>
      <button id="restartBtn" class="btn-restart" type="button">Reiniciar</button>
    </div>
  </div>

  <div class="hint">
    Teclado: <strong>← →</strong> (ou A/D) para mover e <strong>Espaço</strong> para atirar. Mobile: toque e arraste na tela (tiro automático).
  </div>

<script>
(() => {
  const canvas = document.getElementById("game");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const waveEl = document.getElementById("wave");
  const livesEl = document.getElementById("lives");
  const overlayEl = document.getElementById("overlay");
  const finalScoreEl = document.getElementById("finalScore");
  const finalWaveEl = document.getElementById("finalWave");
  const restartBtn = document.getElementById("restartBtn");

  const W = canvas.width;
  const H = canvas.height;

  // Estrelas de fundo
  const stars = Array.from({ length: 65 }, () => ({
    x: Math.random() * W,
    y: Math.random() * H,
    r: Math.random() * 1.6 + 0.4,
    s: Math.random() * 0.4 + 0.15
  }));

  let player, bullets, enemyBullets, enemies, shields, particles;
  let score = 0, wave = 1, lives = 3, gameOver = false;
  let enemyDir = 1, enemySpeed = 0.55, enemyShotTimer = 0;
  let fireCooldown = 0, waveBannerTimer = 0, invulnTimer = 0;
  let keys = { left: false, right: false, fire: false };
  let touchActive = false;
  let lastTime = 0;

  function createShields() {
    shields = [];
    const count = 4;
    const shieldW = 64;
    const shieldH = 26;
    const spacing = W / (count + 1);
    for (let i = 1; i <= count; i++) {
      shields.push({
        x: spacing * i - shieldW / 2,
        y: H - 92,
        w: shieldW,
        h: shieldH,
        hp: 10,
        maxHp: 10
      });
    }
  }

  function spawnWave(num) {
    enemies = [];
    const rows = Math.min(5, 3 + Math.floor((num - 1) / 2));
    const cols = Math.min(9, 7 + Math.floor(num / 3));
    const startX = (W - (cols * 52 - 14)) /
