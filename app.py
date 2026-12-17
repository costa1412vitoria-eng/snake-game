import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Mundo 3D • Mapa Gigante & Pista Vermelha",
    page_icon="🏎️",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 0.9rem;
            padding-bottom: 0.5rem;
        }
        #MainMenu, footer {
            visibility: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>Mundo 3D • Mapa Gigante & Pista Vermelha</title>
<style>
  * { box-sizing: border-box; user-select: none; }
  body {
    margin: 0;
    padding: 8px;
    background: #0e1117;
    color: #f0f6fc;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .shell {
    width: 100%;
    max-width: 880px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .hud {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 8px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 9px 12px;
  }
  .stat { display: flex; flex-direction: column; gap: 2px; }
  .label { font-size: 0.68rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.4px; }
  .val { font-size: 1rem; font-weight: 700; }
  .money { color: #3fb950; }
  .dist { color: #58a6ff; }
  .region { color: #ffd43b; }
  .spd { color: #a5d6ff; }
  .rank { color: #f472b6; }

  .stage-box {
    position: relative;
    width: 100%;
    height: 475px;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #30363d;
    background: #182638;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
    outline: none;
    cursor: grab;
  }
  .stage-box:active { cursor: grabbing; }
  canvas.main-view { display: block; width: 100%; height: 100%; }

  .countdown-box {
    position: absolute;
    inset: 0;
    display: none;
    align-items: center;
    justify-content: center;
    background: rgba(9, 13, 22, 0.35);
    z-index: 9;
    pointer-events: none;
  }
  .countdown-box.open { display: flex; }
  .countdown-num {
    font-size: 5rem;
    font-weight: 900;
    color: #facc15;
    text-shadow: 0 6px 24px rgba(0, 0, 0, 0.85);
    background: rgba(15, 23, 42, 0.78);
    border: 3px solid #facc15;
    border-radius: 20px;
    padding: 12px 34px;
  }

  .minimap-card {
    position: absolute;
    top: 10px;
    right: 10px;
    background: rgba(13, 17, 23, 0.88);
    border: 1px solid #38bdf8;
    border-radius: 10px;
    padding: 6px;
    z-index: 6;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.45);
  }
  .minimap-title {
    font-size: 0.7rem;
    font-weight: 700;
    color: #bae6fd;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  canvas.minimap-canvas {
    display: block;
    width: 146px;
    height: 146px;
    border-radius: 6px;
    background: #0f172a;
  }
  .minimap-legend {
    margin-top: 4px;
    font-size: 0.62rem;
    color: #94a3b8;
    display: flex;
    justify-content: space-between;
    gap: 3px;
  }

  .prompt-banner {
    position: absolute;
    left: 12px;
    bottom: 10px;
    background: rgba(13, 17, 23, 0.88);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 0.78rem;
    color: #e2e8f0;
    z-index: 6;
    max-width: 72%;
  }

  .modal-overlay {
    position: absolute;
    inset: 0;
    background: rgba(9, 13, 22, 0.92);
    backdrop-filter: blur(5px);
    display: none;
    flex-direction: column;
    justify-content: space-between;
    padding: 14px;
    z-index: 12;
  }
  .modal-overlay.open { display: flex; }
  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #30363d;
    padding-bottom: 8px;
  }
  .modal-header h3 { margin: 0; font-size: 1.12rem; color: #38bdf8; }
  .modal-grid {
    display: grid;
    grid-template-columns: 1.45fr 0.85fr;
    gap: 10px;
    margin: 8px 0;
    overflow-y: auto;
  }
  .card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .card h4 { margin: 0; font-size: 0.9rem; }

  .result-card {
    margin: auto;
    width: 100%;
    max-width: 440px;
    background: #161b22;
    border: 2px solid #38bdf8;
    border-radius: 14px;
    padding: 20px;
    text-align: center;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .result-pos { font-size: 2.3rem; font-weight: 900; color: #facc15; }
  .result-prize { font-size: 1.5rem; font-weight: 800; color: #3fb950; }
  .result-sub { font-size: 0.85rem; color: #94a3b8; }

  .catalog-list { display: flex; flex-direction: column; gap: 8px; }
  .outfit-list { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .preview-card {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #0d1117;
    border: 1px solid #2b313a;
    border-radius: 9px;
    padding: 7px 9px;
  }
  .car-thumb {
    width: 72px;
    height: 46px;
    flex-shrink: 0;
    border-radius: 7px;
    background: #161f2e;
    border: 1px solid #334155;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .outfit-thumb {
    width: 48px;
    height: 62px;
    flex-shrink: 0;
    border-radius: 7px;
    background: #161f2e;
    border: 1px solid #334155;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .card-body { display: flex; flex-direction: column; gap: 4px; min-width: 0; flex: 1; }
  .item-name { font-weight: 700; font-size: 0.83rem; }
  .item-sub { font-size: 0.71rem; color: #8b949e; }

  .item-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0d1117;
    border: 1px solid #2b313a;
    border-radius: 8px;
    padding: 8px 10px;
    gap: 8px;
  }
  .item-info { display: flex; flex-direction: column; gap: 2px; }
  .color-row { display: flex; gap: 8px; flex-wrap: wrap; }
  .swatch {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    border: 2px solid #fff;
    cursor: pointer;
  }
  .swatch:hover { transform: scale(1.12); }

  .bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 9px 14px;
    flex-wrap: wrap;
  }
  .hint { font-size: 0.79rem; color: #8b949e; }
  .btn {
    border: none;
    border-radius: 7px;
    padding: 6px 10px;
    font-weight: 600;
    font-size: 0.78rem;
    cursor: pointer;
    color: #fff;
    background: #1f6feb;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #30363d; }
  .btn-green { background: #238636; }
  .btn-amber { background: #b45309; }
  .btn-purple { background: #7c3aed; }
  .btn-pink { background: #db2777; }
  .btn-red { background: #da3633; }
  .btn-teal { background: #0f766e; }

  @media (max-width: 760px) {
    .hud { grid-template-columns: repeat(2, 1fr); }
    .modal-grid { grid-template-columns: 1fr; }
    .outfit-list { grid-template-columns: 1fr; }
    .stage-box { height: 420px; }
  }
</style>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
</head>
<body>
<div class="shell">
  <div class="hud">
    <div class="stat">
      <span class="label">Dinheiro</span>
      <span id="moneyEl" class="val money">R$ 500</span>
    </div>
    <div class="stat">
      <span class="label">Distância</span>
      <span id="distEl" class="val dist">0 m</span>
    </div>
    <div class="stat">
      <span class="label">Região Atual</span>
      <span id="regionEl" class="val region">Cidade</span>
    </div>
    <div class="stat">
      <span class="label">Velocidade</span>
      <span id="spdEl" class="val spd">0 km/h</span>
    </div>
    <div class="stat">
      <span class="label">Corrida</span>
      <span id="raceEl" class="val rank">Livre</span>
    </div>
  </div>

  <div class="stage-box" id="stage" tabindex="0">
    <div id="countdownBox" class="countdown-box">
      <div id="countdownNum" class="countdown-num">3</div>
    </div>

    <div class="minimap-card">
      <div class="minimap-title">
        <span>MAPA</span>
        <span id="modeMini" style="color:#ffd43b;">CARRO</span>
      </div>
      <canvas id="minimapCanvas" class="minimap-canvas" width="146" height="146"></canvas>
      <div class="minimap-legend">
        <span>🏪 Carros</span>
        <span>👔 Roupas</span>
        <span style="color:#f87171;">━ Pista</span>
      </div>
    </div>

    <div id="promptBanner" class="prompt-banner">
      <strong>Setas (↑↓←→):</strong> mover/virar • <strong>Mouse:</strong> câmera • <strong>E:</strong> sair/entrar • Retas longas para acelerar!
    </div>

    <div id="raceResultOverlay" class="modal-overlay">
      <div class="result-card">
        <div class="result-sub">🏁 CORRIDA CONCLUÍDA</div>
        <div id="resultPosEl" class="result-pos">1º LUGAR</div>
        <div id="resultPrizeEl" class="result-prize">+ R$ 450</div>
        <div id="resultDetailEl" class="result-sub">Você cruzou o arco de chegada!</div>
        <button id="closeResultBtn" class="btn btn-green" type="button" style="padding:10px 16px; font-size:0.9rem;">
          Continuar Jogando
        </button>
      </div>
    </div>

    <div id="carShopOverlay" class="modal-overlay">
      <div class="modal-header">
        <h3>🏪 Loja de Carros, Cor & Tuning</h3>
        <button id="closeCarShopBtn" class="btn btn-red" type="button">Fechar (Esc)</button>
      </div>
      <div class="modal-grid">
        <div class="card">
          <h4>🚘 Carros Disponíveis</h4>
          <div class="catalog-list" id="carsList"></div>
        </div>
        <div class="card">
          <h4>🔧 Tuning & Pintura do Carro Atual</h4>
          <div class="item-row">
            <div class="item-info">
              <span class="item-name" id="motorLabel">Motor Nv. 1</span>
              <span class="item-sub">+Velocidade máxima e +Ganho</span>
            </div>
            <button id="buyMotorBtn" class="btn btn-green" type="button">R$ 450</button>
          </div>
          <div>
            <div class="item-sub" style="margin-bottom:6px;">🎨 Mudar cor do carro:</div>
            <div class="color-row" id="carColorSwatches"></div>
          </div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.8rem; color:#8b949e;">
        <span>Saldo: <strong id="carShopMoney" style="color:#3fb950;">R$ 500</strong></span>
        <span>Acesso liberado perto da Loja de Carros</span>
      </div>
    </div>

    <div id="clothShopOverlay" class="modal-overlay">
      <div class="modal-header">
        <h3>👔 Loja de Roupas Premium</h3>
        <button id="closeClothShopBtn" class="btn btn-red" type="button">Fechar (Esc)</button>
      </div>
      <div class="modal-grid">
        <div class="card">
          <h4>🧥 Conjuntos Detalhados (Terno é o mais caro)</h4>
          <div class="outfit-list" id="outfitsList"></div>
        </div>
        <div class="card">
          <h4>🧢 Acessório na Cabeça</h4>
          <div class="item-row">
            <div class="item-info">
              <span class="item-name" id="capLabel">Boné Ativado</span>
              <span class="item-sub">Exibe ou oculta o boné</span>
            </div>
            <button id="toggleCapBtn" class="btn btn-purple" type="button">Tirar Boné</button>
          </div>
          <div class="item-sub">
            Mais caro: <strong>Terno Executivo</strong> (lapela, gravata, lenço e sapatos).
          </div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.8rem; color:#8b949e;">
        <span>Saldo: <strong id="clothShopMoney" style="color:#3fb950;">R$ 500</strong></span>
        <span>Acesso liberado perto da Loja de Roupas</span>
      </div>
    </div>
  </div>

  <div class="bar">
    <div class="hint" id="statusHint">Mapa gigante com retas longas e poucas curvas para acelerar no máximo!</div>
    <div style="display:flex; gap:8px; flex-wrap:wrap;">
      <button id="beatBtn" class="btn btn-teal" type="button">♪ Toque: OFF</button>
      <button id="startRaceBtn" class="btn btn-pink" type="button" disabled>Iniciar Corrida</button>
      <button id="toggleBtn" class="btn" type="button">Sair do Carro (E)</button>
      <button id="openClothShopBtn" class="btn btn-purple" type="button" disabled>Loja de Roupas (Longe)</button>
      <button id="openCarShopBtn" class="btn btn-amber" type="button" disabled>Loja de Carros (Longe)</button>
    </div>
  </div>
</div>

<script>
(function () {
  var WORLD_SIZE = 320;
  var HALF_W = WORLD_SIZE / 2;
  var SHOP_INTERACT_DIST = 11.5;
  var WATER_MIN_X = 124;

  var CAR_SHOP_POS = { x: 22, z: -30 };
  var CLOTH_SHOP_POS = { x: -22, z: -30 };

  // Circuito grande com poucas curvas e retas bem longas para carros rápidos
  var CIRCUIT_WAYPOINTS = [
    { x: 0, z: 112 },
    { x: 96, z: 112 },
    { x: 132, z: 76 },
    { x: 132, z: -76 },
    { x: 96, z: -112 },
    { x: -96, z: -112 },
    { x: -132, z: -76 },
    { x: -132, z: 76 },
    { x: -96, z: 112 }
  ];

  function getCircuitHeightAt(x, z) {
    var dx = 0;
    if (x < 120) dx = 120 - x;
    else if (x > 144) dx = x - 144;

    var dz = 0;
    if (z < -42) dz = -42 - z;
    else if (z > 32) dz = z - 32;

    var distBridgeZone = Math.hypot(dx, dz);
    if (distBridgeZone >= 18) return 0;
    var t = 1 - distBridgeZone / 18;
    return t * t * (3 - 2 * t) * 1.85;
  }

  function getWaterSurfaceY(x, z, timeSec) {
    return 0.14 + Math.sin(x * 0.22 + timeSec * 2.4) * 0.05 + Math.cos(z * 0.18 + timeSec * 1.9) * 0.05;
  }

  function isInWater(x, z, y) {
    return x >= WATER_MIN_X && y <= 0.28;
  }

  // Áudio: toquinho musical original + som suave do motor do carro andando
  var audioCtx = null;
  var beatTimer = null;
  var beatPlaying = false;
  var beatStep = 0;
  var lastEngineSoundTime = 0;

  // Melodia original em Lá menor / Fá / Dó / Sol para o "toquinho"
  var melodyNotes = [440.00, 523.25, 659.25, 587.33, 523.25, 392.00, 440.00, 329.63];
  var bassNotes = [110.00, 110.00, 87.31, 87.31, 130.81, 130.81, 98.00, 98.00];

  function ensureAudio() {
    if (!audioCtx) {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (AC) audioCtx = new AC();
    }
    if (audioCtx && audioCtx.state === "suspended") {
      audioCtx.resume();
    }
    return audioCtx;
  }

  function playTone(freq, type, dur, vol, slideToFreq) {
    var ctx = ensureAudio();
    if (!ctx) return;
    var now = ctx.currentTime;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.type = type || "triangle";
    osc.frequency.setValueAtTime(freq, now);
    if (slideToFreq) {
      osc.frequency.exponentialRampToValueAtTime(slideToFreq, now + dur);
    }
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.linearRampToValueAtTime(vol || 0.09, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.0008, now + dur);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + dur + 0.02);
  }

  function playEngineTick(speedAbs) {
    var ctx = ensureAudio();
    if (!ctx) return;
    var now = ctx.currentTime;
    var interval = Math.max(0.065, 0.16 - Math.min(0.09, speedAbs * 0.0018));
    if (now - lastEngineSoundTime < interval) return;
    lastEngineSoundTime = now;

    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.type = "sawtooth";
    var baseHz = 52 + Math.min(95, speedAbs * 2.1);
    osc.frequency.setValueAtTime(baseHz, now);
    osc.frequency.exponentialRampToValueAtTime(baseHz * 0.78, now + 0.07);

    // Som baixo para não incomodar
    gain.gain.setValueAtTime(0.0008, now);
    gain.gain.linearRampToValueAtTime(0.022, now + 0.012);
    gain.gain.exponentialRampToValueAtTime(0.0004, now + 0.075);

    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.08);
  }

  function playBeatStep() {
    if (!beatPlaying) return;
    var ctx = ensureAudio();
    if (!ctx) return;
    var now = ctx.currentTime;
    var idx = beatStep % melodyNotes.length;

    // Toquinho de baixo macio
    var bOsc = ctx.createOscillator();
    var bGain = ctx.createGain();
    bOsc.type = "sine";
    bOsc.frequency.setValueAtTime(bassNotes[idx], now);
    bGain.gain.setValueAtTime(0.001, now);
    bGain.gain.linearRampToValueAtTime(0.09, now + 0.015);
    bGain.gain.exponentialRampToValueAtTime(0.0008, now + 0.22);
    bOsc.connect(bGain).connect(ctx.destination);
    bOsc.start(now);
    bOsc.stop(now + 0.23);

    // Toquinho principal (plucked / marimba suave)
    var mOsc = ctx.createOscillator();
    var mGain = ctx.createGain();
    mOsc.type = "sine";
    mOsc.frequency.setValueAtTime(melodyNotes[idx], now);
    mOsc.frequency.exponentialRampToValueAtTime(melodyNotes[idx] * 1.004, now + 0.14);
    mGain.gain.setValueAtTime(0.001, now);
    mGain.gain.linearRampToValueAtTime(0.075, now + 0.012);
    mGain.gain.exponentialRampToValueAtTime(0.0006, now + 0.19);
    mOsc.connect(mGain).connect(ctx.destination);
    mOsc.start(now);
    mOsc.stop(now + 0.2);

    beatStep++;
  }

  function toggleBeat() {
    beatPlaying = !beatPlaying;
    var beatBtn = document.getElementById("beatBtn");
    if (beatPlaying) {
      ensureAudio();
      beatStep = 0;
      playBeatStep();
      beatTimer = setInterval(playBeatStep, 220);
      beatBtn.textContent = "♪ Toque: ON";
      beatBtn.className = "btn btn-green";
    } else {
      clearInterval(beatTimer);
      beatTimer = null;
      beatBtn.textContent = "♪ Toque: OFF";
      beatBtn.className = "btn btn-teal";
    }
  }

  // Preços mais altos nos carros
  var CAR_CATALOG = [
    { id: "hatch", name: "Hatch Urbano", price: 0, baseSpeed: 30, moneyMult: 1, level: 1, w: 1.95, h: 0.74, l: 3.8, cabinL: 1.95, color: 0xe63946, style: "hatch" },
    { id: "sport", name: "Esportivo GT", price: 1400, baseSpeed: 44, moneyMult: 2, level: 2, w: 2.1, h: 0.6, l: 4.35, cabinL: 1.8, color: 0x0ea5e9, style: "sport" },
    { id: "super", name: "Supercarro V12", price: 3200, baseSpeed: 58, moneyMult: 3, level: 3, w: 2.22, h: 0.52, l: 4.65, cabinL: 1.65, color: 0xfacc15, style: "super" }
  ];

  var PAINTS = [
    { name: "Vermelho", hex: 0xe63946, css: "#e63946" },
    { name: "Azul", hex: 0x0ea5e9, css: "#0ea5e9" },
    { name: "Amarelo", hex: 0xfacc15, css: "#facc15" },
    { name: "Verde", hex: 0x22c55e, css: "#22c55e" },
    { name: "Roxo", hex: 0xa855f7, css: "#a855f7" },
    { name: "Branco", hex: 0xf8fafc, css: "#f8fafc" }
  ];

  // Roupas mais caras e elaboradas — Terno sendo o mais caro (R$ 1.800)
  var OUTFIT_CATALOG = [
    {
      id: "calca",
      name: "Urbano com Calça",
      tag: "Jaqueta + Cinto + Calça",
      price: 0,
      bottomType: "pants",
      skin: 0xf5cfa0,
      hair: 0x2b1b12,
      top: 0x0284c7,
      accent: 0x38bdf8,
      bottom: 0x1e293b,
      cap: 0x38bdf8
    },
    {
      id: "shorts",
      name: "Esportivo Shorts",
      tag: "Camisa Polo + Faixa + Shorts",
      price: 650,
      bottomType: "shorts",
      skin: 0xe0ac69,
      hair: 0x111827,
      top: 0x16a34a,
      accent: 0xfacc15,
      bottom: 0x1e3a8a,
      cap: 0x4ade80
    },
    {
      id: "praia",
      name: "Resort Praia",
      tag: "Camisa Estampada + Bermuda",
      price: 1150,
      bottomType: "shorts",
      skin: 0xd49a6a,
      hair: 0x3b2314,
      top: 0xf97316,
      accent: 0xfef08a,
      bottom: 0x0284c7,
      cap: 0xfef08a
    },
    {
      id: "terno",
      name: "Terno Executivo",
      tag: "Blazer + Gravata + Lenço + Social",
      price: 1800,
      bottomType: "pants",
      skin: 0xf5cfa0,
      hair: 0x1f2937,
      top: 0x111827,
      accent: 0xdc2626,
      bottom: 0x090d16,
      cap: 0x475569
    }
  ];

  function createCarSVG(car, paintHex) {
    var col = "#" + paintHex.toString(16).padStart(6, "0");
    var spoiler = car.style === "super"
      ? '<rect x="54" y="12" width="9" height="3" rx="1" fill="#0f172a"/><rect x="57" y="15" width="2" height="7" fill="#475569"/>'
      : '';
    var stripe = '<rect x="12" y="25" width="46" height="2" fill="#ffffff" opacity="0.45"/>';
    return (
      '<svg width="66" height="42" viewBox="0 0 68 42" xmlns="http://www.w3.org/2000/svg">' +
        spoiler +
        '<path d="M10 26 L16 16 L43 16 L54 24 L62 25 L62 31 L8 31 Z" fill="' + col + '"/>' +
        stripe +
        '<polygon points="18,18 41,18 49,24 14,24" fill="#bae6fd"/>' +
        '<circle cx="19" cy="31" r="5.5" fill="#0f172a"/><circle cx="19" cy="31" r="2.4" fill="#e2e8f0"/>' +
        '<circle cx="51" cy="31" r="5.5" fill="#0f172a"/><circle cx="51" cy="31" r="2.4" fill="#e2e8f0"/>' +
      '</svg>'
    );
  }

  function createOutfitSVG(item) {
    var skinCss = "#" + item.skin.toString(16).padStart(6, "0");
    var hairCss = "#" + item.hair.toString(16).padStart(6, "0");
    var topCss = "#" + item.top.toString(16).padStart(6, "0");
    var accCss = "#" + item.accent.toString(16).padStart(6, "0");
    var botCss = "#" + item.bottom.toString(16).padStart(6, "0");
    var isSuit = item.id === "terno";
    var isShorts = item.bottomType === "shorts";

    var bottomSvg = isShorts
      ? '<rect x="17" y="40" width="7" height="10" rx="2" fill="' + botCss + '"/>' +
        '<rect x="26" y="40" width="7" height="10" rx="2" fill="' + botCss + '"/>' +
        '<rect x="17" y="50" width="7" height="10" rx="2" fill="' + skinCss + '"/>' +
        '<rect x="26" y="50" width="7" height="10" rx="2" fill="' + skinCss + '"/>'
      : '<rect x="17" y="40" width="7" height="20" rx="2" fill="' + botCss + '"/>' +
        '<rect x="26" y="40" width="7" height="20" rx="2" fill="' + botCss + '"/>';

    var detailSvg = isSuit
      ? '<polygon points="25,22 22.5,27 25,38 27.5,27" fill="' + accCss + '"/>' +
        '<rect x="28" y="24" width="4" height="2.5" fill="' + accCss + '"/>' +
        '<rect x="16" y="38.5" width="18" height="2.2" fill="#facc15"/>'
      : '<rect x="16" y="38.5" width="18" height="2" fill="' + accCss + '"/>';

    return (
      '<svg width="44" height="60" viewBox="0 0 50 64" xmlns="http://www.w3.org/2000/svg">' +
        '<rect x="18" y="5" width="14" height="14" rx="3" fill="' + skinCss + '"/>' +
        '<rect x="18" y="4" width="14" height="4" rx="2" fill="' + hairCss + '"/>' +
        '<circle cx="22" cy="12" r="1.4" fill="#0f172a"/>' +
        '<circle cx="28" cy="12" r="1.4" fill="#0f172a"/>' +
        '<rect x="16" y="21" width="18" height="19" rx="3" fill="' + topCss + '"/>' +
        detailSvg +
        '<rect x="10" y="22" width="5" height="16" rx="2" fill="' + topCss + '"/>' +
        '<rect x="35" y="22" width="5" height="16" rx="2" fill="' + topCss + '"/>' +
        bottomSvg +
      '</svg>'
    );
  }

  function makeAsphaltTexture() {
    var c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    var g = c.getContext("2d");
    g.fillStyle = "#22272e";
    g.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 900; i++) {
      var v = 28 + Math.floor(Math.random() * 22);
      g.fillStyle = "rgb(" + v + "," + (v + 3) + "," + (v + 6) + ")";
      g.fillRect(Math.random() * 128, Math.random() * 128, 2, 2);
    }
    var tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(10, 40);
    return tex;
  }

  function makeGrassTexture() {
    var c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    var g = c.getContext("2d");
    g.fillStyle = "#3b873a";
    g.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 800; i++) {
      g.fillStyle = i % 2 === 0 ? "#479946" : "#317530";
      g.fillRect(Math.random() * 128, Math.random() * 128, 3, 3);
    }
    var tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(42, 42);
    return tex;
  }

  function makeSandTexture() {
    var c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    var g = c.getContext("2d");
    g.fillStyle = "#edd094";
    g.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 700; i++) {
      g.fillStyle = i % 2 === 0 ? "#f5dfa9" : "#dec080";
      g.fillRect(Math.random() * 128, Math.random() * 128, 2, 2);
    }
    var tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(14, 42);
    return tex;
  }

  var stage = document.getElementById("stage");
  var minimapCanvas = document.getElementById("minimapCanvas");
  var mctx = minimapCanvas.getContext("2d");
  var promptBanner = document.getElementById("promptBanner");
  var countdownBox = document.getElementById("countdownBox");
  var countdownNum = document.getElementById("countdownNum");

  var raceResultOverlay = document.getElementById("raceResultOverlay");
  var resultPosEl = document.getElementById("resultPosEl");
  var resultPrizeEl = document.getElementById("resultPrizeEl");
  var resultDetailEl = document.getElementById("resultDetailEl");
  var closeResultBtn = document.getElementById("closeResultBtn");

  var moneyEl = document.getElementById("moneyEl");
  var distEl = document.getElementById("distEl");
  var regionEl = document.getElementById("regionEl");
  var spdEl = document.getElementById("spdEl");
  var raceEl = document.getElementById("raceEl");
  var modeMini = document.getElementById("modeMini");
  var statusHint = document.getElementById("statusHint");
  var startRaceBtn = document.getElementById("startRaceBtn");
  var toggleBtn = document.getElementById("toggleBtn");

  var openCarShopBtn = document.getElementById("openCarShopBtn");
  var closeCarShopBtn = document.getElementById("closeCarShopBtn");
  var carShopOverlay = document.getElementById("carShopOverlay");
  var carsListEl = document.getElementById("carsList");
  var carColorSwatchesEl = document.getElementById("carColorSwatches");
  var buyMotorBtn = document.getElementById("buyMotorBtn");
  var motorLabel = document.getElementById("motorLabel");
  var carShopMoney = document.getElementById("carShopMoney");

  var openClothShopBtn = document.getElementById("openClothShopBtn");
  var closeClothShopBtn = document.getElementById("closeClothShopBtn");
  var clothShopOverlay = document.getElementById("clothShopOverlay");
  var outfitsListEl = document.getElementById("outfitsList");
  var toggleCapBtn = document.getElementById("toggleCapBtn");
  var capLabel = document.getElementById("capLabel");
  var clothShopMoney = document.getElementById("clothShopMoney");

  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x69b5e8);
  scene.fog = new THREE.Fog(0x7cc4f0, 95, 290);

  var width = stage.clientWidth || 860;
  var height = stage.clientHeight || 475;
  var camera = new THREE.PerspectiveCamera(56, width / height, 0.1, 420);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.appendChild(renderer.domElement);

  scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x2d4a32, 0.92));
  var sun = new THREE.DirectionalLight(0xfff5d6, 1.12);
  sun.position.set(60, 85, 45);
  sun.castShadow = true;
  sun.shadow.mapSize.width = 1024;
  sun.shadow.mapSize.height = 1024;
  scene.add(sun);

  var ground = new THREE.Mesh(
    new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ map: makeGrassTexture(), roughness: 0.92 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.05;
  ground.receiveShadow = true;
  scene.add(ground);

  var cityPlaza = new THREE.Mesh(
    new THREE.PlaneGeometry(92, 92),
    new THREE.MeshStandardMaterial({ color: 0x526071, roughness: 0.85 })
  );
  cityPlaza.rotation.x = -Math.PI / 2;
  cityPlaza.position.set(0, 0.01, -24);
  cityPlaza.receiveShadow = true;
  scene.add(cityPlaza);

  var roadTex = makeAsphaltTexture();
  var roadMat = new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.85 });
  var mainRoadNS = new THREE.Mesh(new THREE.PlaneGeometry(11, 240), roadMat);
  mainRoadNS.rotation.x = -Math.PI / 2;
  mainRoadNS.position.set(0, 0.02, 0);
  mainRoadNS.receiveShadow = true;
  scene.add(mainRoadNS);

  var mainRoadEW = new THREE.Mesh(new THREE.PlaneGeometry(240, 10), roadMat);
  mainRoadEW.rotation.x = -Math.PI / 2;
  mainRoadEW.position.set(0, 0.02, 0);
  mainRoadEW.receiveShadow = true;
  scene.add(mainRoadEW);

  var sand = new THREE.Mesh(
    new THREE.PlaneGeometry(34, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ map: makeSandTexture(), roughness: 0.9 })
  );
  sand.rotation.x = -Math.PI / 2;
  sand.position.set(108, 0.0, 0);
  sand.receiveShadow = true;
  scene.add(sand);

  var seabed = new THREE.Mesh(
    new THREE.PlaneGeometry(36, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ color: 0x99794c, roughness: 0.95 })
  );
  seabed.rotation.x = -Math.PI / 2;
  seabed.position.set(142, -0.35, 0);
  scene.add(seabed);

  var waterGeo = new THREE.PlaneGeometry(36, WORLD_SIZE, 28, 56);
  var waterBasePos = waterGeo.attributes.position.array.slice();
  var waterMat = new THREE.MeshPhysicalMaterial({
    color: 0x0ea5e9,
    transparent: true,
    opacity: 0.72,
    roughness: 0.14,
    metalness: 0.1,
    transmission: 0.25
  });
  var waterMesh = new THREE.Mesh(waterGeo, waterMat);
  waterMesh.rotation.x = -Math.PI / 2;
  waterMesh.position.set(142, 0.14, 0);
  scene.add(waterMesh);

  var splashes = [];
  var splashGeo = new THREE.SphereGeometry(0.16, 6, 6);
  var splashMat = new THREE.MeshBasicMaterial({ color: 0xe0f2fe });

  function spawnSplashes(x, z, count) {
    for (var i = 0; i < count; i++) {
      var sm = new THREE.Mesh(splashGeo, splashMat);
      sm.position.set(x + (Math.random() - 0.5) * 1.3, 0.25, z + (Math.random() - 0.5) * 1.3);
      scene.add(sm);
      splashes.push({
        mesh: sm,
        vx: (Math.random() - 0.5) * 3.5,
        vy: 2.2 + Math.random() * 2.5,
        vz: (Math.random() - 0.5) * 3.5,
        life: 0.45 + Math.random() * 0.25
      });
    }
  }

  var trackMat = new THREE.MeshStandardMaterial({ color: 0x242933, roughness: 0.72 });
  var centerLineMat = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
  var bridgeDeckMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.52, metalness: 0.25 });
  var railMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.4 });
  var pillarMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.8 });
  var curbMatA = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.55 });
  var curbMatB = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.55 });

  var sampledPoints = [];
  var stepsPerSeg = 18;
  for (var i = 0; i < CIRCUIT_WAYPOINTS.length; i++) {
    var pA = CIRCUIT_WAYPOINTS[i];
    var pB = CIRCUIT_WAYPOINTS[(i + 1) % CIRCUIT_WAYPOINTS.length];
    for (var s = 0; s < stepsPerSeg; s++) {
      var t = s / stepsPerSeg;
      var px = pA.x + (pB.x - pA.x) * t;
      var pz = pA.z + (pB.z - pA.z) * t;
      sampledPoints.push({ x: px, y: getCircuitHeightAt(px, pz), z: pz });
    }
  }

  for (var k = 0; k < sampledPoints.length; k++) {
    var pt0 = sampledPoints[k];
    var pt1 = sampledPoints[(k + 1) % sampledPoints.length];
    var mx = (pt0.x + pt1.x) / 2;
    var my = (pt0.y + pt1.y) / 2;
    var mz = (pt0.z + pt1.z) / 2;
    var segLen = Math.hypot(pt1.x - pt0.x, pt1.z - pt0.z) + 0.65;
    var ang = Math.atan2(pt1.x - pt0.x, pt1.z - pt0.z);
    var pitch = -Math.atan2(pt1.y - pt0.y, Math.hypot(pt1.x - pt0.x, pt1.z - pt0.z));

    var isBridge = my > 0.25;
    var segMesh = new THREE.Mesh(
      new THREE.BoxGeometry(10.6, isBridge ? 0.3 : 0.08, segLen),
      isBridge ? bridgeDeckMat : trackMat
    );
    segMesh.position.set(mx, my + 0.04, mz);
    segMesh.rotation.order = "YXZ";
    segMesh.rotation.y = ang;
    segMesh.rotation.x = pitch;
    segMesh.receiveShadow = true;
    scene.add(segMesh);

    if (k % 2 === 0) {
      var dash = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.03, segLen * 0.45), centerLineMat);
      dash.position.set(mx, my + (isBridge ? 0.2 : 0.09), mz);
      dash.rotation.order = "YXZ";
      dash.rotation.y = ang;
      dash.rotation.x = pitch;
      scene.add(dash);
    }

    if (isBridge) {
      var leftRail = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.78, segLen), railMat);
      leftRail.position.set(mx - Math.cos(ang) * 5.1, my + 0.48, mz + Math.sin(ang) * 5.1);
      leftRail.rotation.order = "YXZ";
      leftRail.rotation.y = ang;
      leftRail.rotation.x = pitch;

      var rightRail = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.78, segLen), railMat);
      rightRail.position.set(mx + Math.cos(ang) * 5.1, my + 0.48, mz - Math.sin(ang) * 5.1);
      rightRail.rotation.order = "YXZ";
      rightRail.rotation.y = ang;
      rightRail.rotation.x = pitch;
      scene.add(leftRail, rightRail);

      if (k % 4 === 0 && my > 0.55) {
        var pillarH = my + 0.45;
        var pillar = new THREE.Mesh(new THREE.BoxGeometry(1.2, pillarH, 1.2), pillarMat);
        pillar.position.set(mx, my - pillarH / 2 + 0.05, mz);
        scene.add(pillar);
      }
    } else {
      var curbRight = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.14, segLen * 0.85), k % 2 === 0 ? curbMatA : curbMatB);
      curbRight.position.set(mx + Math.cos(ang) * 5.45, my + 0.07, mz - Math.sin(ang) * 5.45);
      curbRight.rotation.y = ang;

      var curbLeft = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.14, segLen * 0.85), k % 2 === 0 ? curbMatB : curbMatA);
      curbLeft.position.set(mx - Math.cos(ang) * 5.45, my + 0.07, mz + Math.sin(ang) * 5.45);
      curbLeft.rotation.y = ang;
      scene.add(curbRight, curbLeft);
    }
  }

  var startPt = sampledPoints[0];
  var nextStartPt = sampledPoints[1];
  var startAng = Math.atan2(nextStartPt.x - startPt.x, nextStartPt.z - startPt.z);

  var startLine = new THREE.Mesh(
    new THREE.PlaneGeometry(10.0, 1.8),
    new THREE.MeshBasicMaterial({ color: 0xfacc15 })
  );
  startLine.rotation.x = -Math.PI / 2;
  startLine.rotation.z = -startAng;
  startLine.position.set(startPt.x, startPt.y + 0.1, startPt.z);
  scene.add(startLine);

  function makeArchBanner(text) {
    var c = document.createElement("canvas");
    c.width = 640;
    c.height = 112;
    var g = c.getContext("2d");
    g.fillStyle = "#0f172a";
    g.fillRect(0, 0, 640, 112);
    g.fillStyle = "#ef4444";
    g.fillRect(0, 0, 640, 14);
    g.fillStyle = "#facc15";
    g.fillRect(0, 98, 640, 14);
    g.fillStyle = "#ffffff";
    g.font = "bold 36px sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(text, 320, 56);
    return new THREE.Mesh(
      new THREE.PlaneGeometry(10.4, 1.6),
      new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), side: THREE.DoubleSide })
    );
  }

  var archGroup = new THREE.Group();
  var archPillarMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.4 });
  var archAccentMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.45 });

  var leftTower = new THREE.Mesh(new THREE.BoxGeometry(0.85, 5.6, 0.85), archPillarMat);
  leftTower.position.set(-5.3, 2.8, 0);
  leftTower.castShadow = true;

  var rightTower = new THREE.Mesh(new THREE.BoxGeometry(0.85, 5.6, 0.85), archPillarMat);
  rightTower.position.set(5.3, 2.8, 0);
  rightTower.castShadow = true;

  var topBeam = new THREE.Mesh(new THREE.BoxGeometry(11.6, 0.75, 0.95), archAccentMat);
  topBeam.position.set(0, 5.4, 0);
  topBeam.castShadow = true;

  var archBanner = makeArchBanner("LARGADA • CHEGADA");
  archBanner.position.set(0, 5.4, 0.5);

  var archBannerBack = makeArchBanner("LARGADA • CHEGADA");
  archBannerBack.rotation.y = Math.PI;
  archBannerBack.position.set(0, 5.4, -0.5);

  archGroup.add(leftTower, rightTower, topBeam, archBanner, archBannerBack);
  archGroup.position.set(startPt.x, startPt.y, startPt.z);
  archGroup.rotation.y = startAng;
  scene.add(archGroup);

  var solidBoxes = [];
  function addSolidBox(cx, cz, w, d) {
    solidBoxes.push({ minX: cx - w / 2, maxX: cx + w / 2, minZ: cz - d / 2, maxZ: cz + d / 2 });
  }

  function makeBuildingTex(baseColor) {
    var c = document.createElement("canvas");
    c.width = 128;
    c.height = 256;
    var g = c.getContext("2d");
    g.fillStyle = baseColor;
    g.fillRect(0, 0, 128, 256);
    for (var y = 16; y < 240; y += 28) {
      for (var x = 14; x < 114; x += 28) {
        g.fillStyle = Math.random() > 0.35 ? "#fef08a" : "#1e293b";
        g.fillRect(x, y, 16, 16);
      }
    }
    return new THREE.CanvasTexture(c);
  }

  var bColors = ["#334155", "#475569", "#2c4c6e", "#4a3b5c"];
  var buildingCoords = [
    [-22, -52, 10, 15, 10],
    [22, -52, 10, 14, 10],
    [-26, 24, 10, 13, 9],
    [26, 24, 10, 12, 9]
  ];
  buildingCoords.forEach(function (bc, idx) {
    var h = bc[3];
    var mesh = new THREE.Mesh(
      new THREE.BoxGeometry(bc[2], h, bc[4]),
      new THREE.MeshStandardMaterial({ map: makeBuildingTex(bColors[idx % bColors.length]), roughness: 0.7 })
    );
    mesh.position.set(bc[0], h / 2, bc[1]);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
    addSolidBox(bc[0], bc[1], bc[2], bc[4]);
  });

  function makeSignBoard(text, bg, border) {
    var c = document.createElement("canvas");
    c.width = 512;
    c.height = 96;
    var g = c.getContext("2d");
    g.fillStyle = bg;
    g.fillRect(0, 0, 512, 96);
    g.strokeStyle = border;
    g.lineWidth = 6;
    g.strokeRect(4, 4, 504, 88);
    g.fillStyle = "#f8fafc";
    g.font = "bold 34px sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(text, 256, 50);
    return new THREE.Mesh(
      new THREE.PlaneGeometry(8.6, 1.55),
      new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c) })
    );
  }

  var carShopGroup = new THREE.Group();
  var cPad = new THREE.Mesh(new THREE.BoxGeometry(12.5, 0.2, 11.5), new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.75 }));
  cPad.position.y = 0.1;
  cPad.receiveShadow = true;
  carShopGroup.add(cPad);

  var cHall = new THREE.Mesh(new THREE.BoxGeometry(9.6, 4.0, 8.2), new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45 }));
  cHall.position.set(0, 2.1, -0.4);
  cHall.castShadow = true;
  carShopGroup.add(cHall);

  var cWindow = new THREE.Mesh(new THREE.BoxGeometry(6.8, 1.5, 0.14), new THREE.MeshStandardMaterial({ color: 0x7dd3fc, transparent: true, opacity: 0.65, roughness: 0.15 }));
  cWindow.position.set(0, 1.55, 3.74);
  carShopGroup.add(cWindow);

  var cTrim = new THREE.Mesh(new THREE.BoxGeometry(9.9, 0.45, 8.5), new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.35 }));
  cTrim.position.set(0, 4.2, -0.4);
  carShopGroup.add(cTrim);

  var cSign = makeSignBoard("LOJA DE CARROS", "#0f172a", "#facc15");
  cSign.position.set(0, 5.15, 3.65);
  carShopGroup.add(cSign);
  carShopGroup.position.set(CAR_SHOP_POS.x, 0, CAR_SHOP_POS.z);
  scene.add(carShopGroup);
  addSolidBox(CAR_SHOP_POS.x, CAR_SHOP_POS.z - 0.4, 9.6, 8.2);

  var clothShopGroup = new THREE.Group();
  var rPad = new THREE.Mesh(new THREE.BoxGeometry(12.5, 0.2, 11.5), new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.75 }));
  rPad.position.y = 0.1;
  rPad.receiveShadow = true;
  clothShopGroup.add(rPad);

  var rHall = new THREE.Mesh(new THREE.BoxGeometry(9.6, 4.0, 8.2), new THREE.MeshStandardMaterial({ color: 0x2e1065, roughness: 0.45 }));
  rHall.position.set(0, 2.1, -0.4);
  rHall.castShadow = true;
  clothShopGroup.add(rHall);

  var rWindow = new THREE.Mesh(new THREE.BoxGeometry(6.8, 1.5, 0.14), new THREE.MeshStandardMaterial({ color: 0xe9d5ff, transparent: true, opacity: 0.6, roughness: 0.15 }));
  rWindow.position.set(0, 1.55, 3.74);
  clothShopGroup.add(rWindow);

  var rTrim = new THREE.Mesh(new THREE.BoxGeometry(9.9, 0.45, 8.5), new THREE.MeshStandardMaterial({ color: 0xa855f7, roughness: 0.35 }));
  rTrim.position.set(0, 4.2, -0.4);
  clothShopGroup.add(rTrim);

  var rSign = makeSignBoard("LOJA DE ROUPAS", "#1e1b4b", "#c084fc");
  rSign.position.set(0, 5.15, 3.65);
  clothShopGroup.add(rSign);
  clothShopGroup.position.set(CLOTH_SHOP_POS.x, 0, CLOTH_SHOP_POS.z);
  scene.add(clothShopGroup);
  addSolidBox(CLOTH_SHOP_POS.x, CLOTH_SHOP_POS.z - 0.4, 9.6, 8.2);

  var trunkMat = new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.9 });
  var crownMatA = new THREE.MeshStandardMaterial({ color: 0x1b5e20, roughness: 0.85 });
  var crownMatB = new THREE.MeshStandardMaterial({ color: 0x2e7d32, roughness: 0.85 });
  var treeSpots = [
    [-55, -55], [-75, -40], [-60, -20], [-85, -10],
    [-65, 25], [-85, 45], [-55, 65], [-38, -68],
    [-95, -75], [-105, 15], [-45, 85], [45, -75]
  ];
  treeSpots.forEach(function (spot, idx) {
    var tg = new THREE.Group();
    var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.48, 2.0, 8), trunkMat);
    trunk.position.y = 1.0;
    trunk.castShadow = true;
    tg.add(trunk);
    var crown = new THREE.Mesh(new THREE.ConeGeometry(2.1, 4.2, 8), idx % 2 === 0 ? crownMatA : crownMatB);
    crown.position.y = 3.8;
    crown.castShadow = true;
    tg.add(crown);
    tg.position.set(spot[0], 0, spot[1]);
    scene.add(tg);
    addSolidBox(spot[0], spot[1], 1.2, 1.2);
  });

  var coins = [];
  var coinGeo = new THREE.CylinderGeometry(0.6, 0.6, 0.18, 16);
  var coinMat = new THREE.MeshStandardMaterial({ color: 0xffd43b, metalness: 0.55, roughness: 0.25 });
  var coinSpots = [
    [0, -40], [0, 22], [18, -18], [-18, -18],
    [-75, -10], [-85, 30], [50, 112], [132, 0], [70, -112]
  ];
  coinSpots.forEach(function (cs) {
    var cm = new THREE.Mesh(coinGeo, coinMat);
    cm.rotation.z = Math.PI / 2;
    cm.position.set(cs[0], getCircuitHeightAt(cs[0], cs[1]) + 0.75, cs[1]);
    scene.add(cm);
    coins.push(cm);
  });

  var carGroup = new THREE.Group();
  var carBodyMat = new THREE.MeshStandardMaterial({ color: CAR_CATALOG[0].color, roughness: 0.28, metalness: 0.4 });
  scene.add(carGroup);

  function createBotCarMesh(colorHex) {
    var g = new THREE.Group();
    var body = new THREE.Mesh(
      new THREE.BoxGeometry(2.0, 0.68, 4.1),
      new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.3, metalness: 0.35 })
    );
    body.position.y = 0.64;
    body.castShadow = true;
    g.add(body);

    var cabin = new THREE.Mesh(
      new THREE.BoxGeometry(1.65, 0.54, 1.85),
      new THREE.MeshStandardMaterial({ color: 0xbae6fd, roughness: 0.2, metalness: 0.4 })
    );
    cabin.position.set(0, 1.2, 0.08);
    g.add(cabin);

    var wGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.28, 12);
    var wMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 });
    [[-0.98, 0.38, -1.28], [0.98, 0.38, -1.28], [-0.98, 0.38, 1.28], [0.98, 0.38, 1.28]].forEach(function (p) {
      var w = new THREE.Mesh(wGeo, wMat);
      w.rotation.z = Math.PI / 2;
      w.position.set(p[0], p[1], p[2]);
      g.add(w);
    });
    return g;
  }

  var bot1Mesh = createBotCarMesh(0xec4899);
  var bot2Mesh = createBotCarMesh(0x10b981);
  bot1Mesh.visible = false;
  bot2Mesh.visible = false;
  scene.add(bot1Mesh, bot2Mesh);

  function buildCarMesh(carDef, paintHex) {
    while (carGroup.children.length > 0) carGroup.remove(carGroup.children[0]);
    carBodyMat = new THREE.MeshStandardMaterial({ color: paintHex, roughness: 0.28, metalness: 0.4 });

    var body = new THREE.Mesh(new THREE.BoxGeometry(carDef.w, carDef.h, carDef.l), carBodyMat);
    body.position.y = carDef.h / 2 + 0.3;
    body.castShadow = true;
    carGroup.add(body);

    var hoodStripe = new THREE.Mesh(
      new THREE.BoxGeometry(0.24, 0.04, carDef.l * 0.88),
      new THREE.MeshBasicMaterial({ color: 0xf8fafc })
    );
    hoodStripe.position.set(0, carDef.h + 0.31, 0);
    carGroup.add(hoodStripe);

    var cabin = new THREE.Mesh(
      new THREE.BoxGeometry(carDef.w - 0.35, 0.58, carDef.cabinL),
      new THREE.MeshStandardMaterial({ color: 0xbae6fd, roughness: 0.18, metalness: 0.45 })
    );
    cabin.position.set(0, carDef.h + 0.56, 0.1);
    cabin.castShadow = true;
    carGroup.add(cabin);

    var headLightMat = new THREE.MeshBasicMaterial({ color: 0xfef08a });
    var tailLightMat = new THREE.MeshBasicMaterial({ color: 0xef4444 });
    var bumperMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.7 });

    var frontBumper = new THREE.Mesh(new THREE.BoxGeometry(carDef.w + 0.04, 0.22, 0.2), bumperMat);
    frontBumper.position.set(0, 0.42, carDef.l / 2 + 0.04);
    var rearBumper = frontBumper.clone();
    rearBumper.position.z = -carDef.l / 2 - 0.04;

    var hlL = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.16, 0.08), headLightMat);
    hlL.position.set(-carDef.w * 0.32, carDef.h * 0.5 + 0.3, carDef.l / 2 + 0.02);
    var hlR = hlL.clone();
    hlR.position.x = carDef.w * 0.32;

    var tlL = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.16, 0.08), tailLightMat);
    tlL.position.set(-carDef.w * 0.32, carDef.h * 0.5 + 0.3, -carDef.l / 2 - 0.02);
    var tlR = tlL.clone();
    tlR.position.x = carDef.w * 0.32;

    carGroup.add(frontBumper, rearBumper, hlL, hlR, tlL, tlR);

    if (carDef.style === "super" || carDef.style === "sport") {
      var wingTop = new THREE.Mesh(new THREE.BoxGeometry(carDef.w + 0.12, 0.1, 0.44), bumperMat);
      wingTop.position.set(0, carDef.h + 0.72, -carDef.l / 2 + 0.25);
      var strutL = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.35, 0.18), bumperMat);
      strutL.position.set(-0.56, carDef.h + 0.52, -carDef.l / 2 + 0.25);
      var strutR = strutL.clone();
      strutR.position.x = 0.56;
      carGroup.add(wingTop, strutL, strutR);
    }

    var wheelGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.28, 14);
    var wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 });
    var rimGeo = new THREE.CylinderGeometry(0.2, 0.2, 0.3, 10);
    var rimMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.6, roughness: 0.25 });

    var wx = carDef.w / 2 - 0.05;
    var wz = carDef.l / 2 - 0.78;
    [[-wx, 0.38, -wz], [wx, 0.38, -wz], [-wx, 0.38, wz], [wx, 0.38, wz]].forEach(function (pos) {
      var w = new THREE.Mesh(wheelGeo, wheelMat);
      w.rotation.z = Math.PI / 2;
      w.position.set(pos[0], pos[1], pos[2]);
      var rim = new THREE.Mesh(rimGeo, rimMat);
      rim.rotation.z = Math.PI / 2;
      rim.position.set(pos[0], pos[1], pos[2]);
      carGroup.add(w, rim);
    });
  }

  var playerGroup = new THREE.Group();
  var skinMat = new THREE.MeshStandardMaterial({ color: OUTFIT_CATALOG[0].skin, roughness: 0.5 });
  var hairMat = new THREE.MeshStandardMaterial({ color: OUTFIT_CATALOG[0].hair, roughness: 0.75 });
  var topMat = new THREE.MeshStandardMaterial({ color: OUTFIT_CATALOG[0].top, roughness: 0.6 });
  var accentMat = new THREE.MeshStandardMaterial({ color: OUTFIT_CATALOG[0].accent, roughness: 0.45 });
  var bottomMat = new THREE.MeshStandardMaterial({ color: OUTFIT_CATALOG[0].bottom, roughness: 0.7 });
  var capMat = new THREE.MeshStandardMaterial({ color: OUTFIT_CATALOG[0].cap, roughness: 0.45 });

  var torsoMesh = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.78, 0.4), topMat);
  torsoMesh.position.y = 1.12;
  torsoMesh.castShadow = true;
  playerGroup.add(torsoMesh);

  var beltMesh = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.1, 0.42), accentMat);
  beltMesh.position.set(0, 0.76, 0);
  playerGroup.add(beltMesh);

  var tieMesh = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.44, 0.05), accentMat);
  tieMesh.position.set(0, 1.12, 0.21);
  tieMesh.visible = false;
  playerGroup.add(tieMesh);

  var pocketSquareMesh = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.09, 0.05), accentMat);
  pocketSquareMesh.position.set(-0.2, 1.32, 0.21);
  pocketSquareMesh.visible = false;
  playerGroup.add(pocketSquareMesh);

  var headGroup = new THREE.Group();
  headGroup.position.set(0, 1.82, 0);
  var headMesh = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.56, 0.56), skinMat);
  headMesh.castShadow = true;
  headGroup.add(headMesh);

  var hairMesh = new THREE.Mesh(new THREE.BoxGeometry(0.59, 0.2, 0.59), hairMat);
  hairMesh.position.set(0, 0.24, -0.02);
  headGroup.add(hairMesh);

  var capGroup = new THREE.Group();
  var capTop = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.16, 0.58), capMat);
  capTop.position.set(0, 0.33, -0.02);
  var capBrim = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.06, 0.28), capMat);
  capBrim.position.set(0, 0.27, 0.34);
  capGroup.add(capTop, capBrim);
  headGroup.add(capGroup);

  var eyeWhiteMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  var pupilMat = new THREE.MeshBasicMaterial({ color: 0x0f172a });
  var browMat = new THREE.MeshBasicMaterial({ color: 0x1f2937 });
  var mouthMat = new THREE.MeshBasicMaterial({ color: 0x991b1b });

  var leftEyeW = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.03), eyeWhiteMat);
  leftEyeW.position.set(-0.13, 0.05, 0.285);
  var rightEyeW = leftEyeW.clone();
  rightEyeW.position.x = 0.13;

  var leftPupil = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.07, 0.035), pupilMat);
  leftPupil.position.set(-0.12, 0.04, 0.29);
  var rightPupil = leftPupil.clone();
  rightPupil.position.x = 0.12;

  var leftBrow = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.04, 0.035), browMat);
  leftBrow.position.set(-0.13, 0.13, 0.288);
  var rightBrow = leftBrow.clone();
  rightBrow.position.x = 0.13;

  var noseMesh = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.09, 0.07), skinMat);
  noseMesh.position.set(0, -0.02, 0.31);

  var mouthMesh = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.05, 0.035), mouthMat);
  mouthMesh.position.set(0, -0.14, 0.288);

  headGroup.add(leftEyeW, rightEyeW, leftPupil, rightPupil, leftBrow, rightBrow, noseMesh, mouthMesh);
  playerGroup.add(headGroup);

  var leftArm = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.68, 0.24), topMat);
  leftArm.position.set(-0.47, 1.12, 0);
  leftArm.castShadow = true;
  var rightArm = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.68, 0.24), topMat);
  rightArm.position.set(0.47, 1.12, 0);
  rightArm.castShadow = true;

  var leftLegGroup = new THREE.Group();
  leftLegGroup.position.set(-0.18, 0.74, 0);
  var leftUpper = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.38, 0.28), bottomMat);
  leftUpper.position.y = -0.19;
  leftUpper.castShadow = true;
  var leftLower = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.36, 0.26), bottomMat);
  leftLower.position.y = -0.55;
  leftLower.castShadow = true;
  leftLegGroup.add(leftUpper, leftLower);

  var rightLegGroup = new THREE.Group();
  rightLegGroup.position.set(0.18, 0.74, 0);
  var rightUpper = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.38, 0.28), bottomMat);
  rightUpper.position.y = -0.19;
  rightUpper.castShadow = true;
  var rightLower = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.36, 0.26), bottomMat);
  rightLower.position.y = -0.55;
  rightLower.castShadow = true;
  rightLegGroup.add(rightUpper, rightLower);

  playerGroup.add(leftArm, rightArm, leftLegGroup, rightLegGroup);
  playerGroup.visible = false;
  scene.add(playerGroup);

  function resolveSolidCollisions(pos, radius) {
    for (var i = 0; i < solidBoxes.length; i++) {
      var b = solidBoxes[i];
      var closestX = Math.max(b.minX, Math.min(pos.x, b.maxX));
      var closestZ = Math.max(b.minZ, Math.min(pos.z, b.maxZ));
      var dx = pos.x - closestX;
      var dz = pos.z - closestZ;
      var distSq = dx * dx + dz * dz;

      if (distSq < radius * radius) {
        var dist = Math.sqrt(distSq);
        if (dist > 0.0001) {
          var overlap = radius - dist;
          pos.x += (dx / dist) * overlap;
          pos.z += (dz / dist) * overlap;
        } else {
          var penLeft = Math.abs(pos.x - b.minX);
          var penRight = Math.abs(b.maxX - pos.x);
          var penTop = Math.abs(pos.z - b.minZ);
          var penBottom = Math.abs(b.maxZ - pos.z);
          var minPen = Math.min(penLeft, penRight, penTop, penBottom);
          if (minPen === penLeft) pos.x = b.minX - radius;
          else if (minPen === penRight) pos.x = b.maxX + radius;
          else if (minPen === penTop) pos.z = b.minZ - radius;
          else pos.z = b.maxZ + radius;
        }
      }
    }
  }

  var keys = {};
  var inCar = true;
  var activeModal = null;
  var money = 500;
  var distance = 0;
  var cashAcc = 0;
  var motorLevel = 1;
  var ownedCars = { hatch: true, sport: false, super: false };
  var currentCarId = "hatch";
  var currentPaint = CAR_CATALOG[0].color;

  var ownedOutfits = { calca: true, shorts: false, praia: false, terno: false };
  var currentOutfitId = "calca";
  var capEnabled = true;

  var carX = 0;
  var carZ = 8;
  var carY = 0;
  var carYaw = Math.PI;
  var carSpeed = 0;

  var playerX = 0;
  var playerZ = 8;
  var playerYaw = Math.PI;
  var walkCycle = 0;
  var lastTime = 0;
  var simTime = 0;
  var wasInWater = false;

  var countdownTimer = 0;
  var countdownActive = false;
  var raceActive = false;
  var raceProgress = 0;
  var lastNearestIdx = 0;
  var totalSamples = sampledPoints.length;

  var bots = [
    { name: "Bot Alpha", idxFloat: 0, speedSamplesPerSec: 6.5, mesh: bot1Mesh, offset: -1.6 },
    { name: "Bot Beta", idxFloat: 0, speedSamplesPerSec: 6.0, mesh: bot2Mesh, offset: 1.6 }
  ];

  var camYaw = 0;
  var camPitch = 0.34;
  var camDist = 11.5;
  var isDragging = false;
  var lastMouseX = 0;
  var lastMouseY = 0;

  function getCurrentCar() {
    for (var i = 0; i < CAR_CATALOG.length; i++) {
      if (CAR_CATALOG[i].id === currentCarId) return CAR_CATALOG[i];
    }
    return CAR_CATALOG[0];
  }

  function getPlayerLevel() {
    return getCurrentCar().level + (motorLevel - 1) * 0.45;
  }

  function getCurrentOutfit() {
    for (var i = 0; i < OUTFIT_CATALOG.length; i++) {
      if (OUTFIT_CATALOG[i].id === currentOutfitId) return OUTFIT_CATALOG[i];
    }
    return OUTFIT_CATALOG[0];
  }

  function applyOutfitVisuals() {
    var of = getCurrentOutfit();
    skinMat.color.setHex(of.skin);
    hairMat.color.setHex(of.hair);
    topMat.color.setHex(of.top);
    accentMat.color.setHex(of.accent);
    bottomMat.color.setHex(of.bottom);
    capMat.color.setHex(of.cap);
    capGroup.visible = capEnabled;
    tieMesh.visible = of.id === "terno";
    pocketSquareMesh.visible = of.id === "terno";
    capLabel.textContent = capEnabled ? "Boné Ativado" : "Sem Boné";
    toggleCapBtn.textContent = capEnabled ? "Tirar Boné" : "Colocar Boné";

    var lowerHex = of.bottomType === "shorts" ? of.skin : of.bottom;
    leftLower.material = new THREE.MeshStandardMaterial({ color: lowerHex, roughness: 0.7 });
    rightLower.material = leftLower.material;
  }

  function formatBRL(v) {
    return "R$ " + Math.floor(v).toLocaleString("pt-BR");
  }

  function getMotorCost() {
    return 450 * motorLevel;
  }

  function getActivePos() {
    return inCar ? { x: carX, z: carZ } : { x: playerX, z: playerZ };
  }

  function getRegionName(x, z) {
    if (x >= 120 && x <= 144 && z >= -42 && z <= 32 && getCircuitHeightAt(x, z) > 0.35) {
      return "Ponte do Circuito";
    }
    if (x >= WATER_MIN_X) return "Na Água";
    if (x < -45) return "Floresta";
    if (x > 90) return "Praia";
    return "Cidade";
  }

  function nearCar() {
    return Math.hypot(playerX - carX, playerZ - carZ) <= 4.0;
  }

  function isNearCarShop() {
    var p = getActivePos();
    return Math.hypot(p.x - CAR_SHOP_POS.x, p.z - CAR_SHOP_POS.z) <= SHOP_INTERACT_DIST;
  }

  function isNearClothShop() {
    var p = getActivePos();
    return Math.hypot(p.x - CLOTH_SHOP_POS.x, p.z - CLOTH_SHOP_POS.z) <= SHOP_INTERACT_DIST;
  }

  function isNearCircuit() {
    var p = getActivePos();
    for (var i = 0; i < sampledPoints.length; i += 4) {
      if (Math.hypot(p.x - sampledPoints[i].x, p.z - sampledPoints[i].z) <= 15) {
        return true;
      }
    }
    return false;
  }

  function findNearestCircuitIndex(x, z) {
    var bestIdx = 0;
    var bestD = Infinity;
    for (var i = 0; i < sampledPoints.length; i++) {
      var d = Math.hypot(x - sampledPoints[i].x, z - sampledPoints[i].z);
      if (d < bestD) {
        bestD = d;
        bestIdx = i;
      }
    }
    return bestIdx;
  }

  function startRaceCountdown() {
    if (!isNearCircuit() || raceActive || countdownActive) return;
    if (!inCar) {
      inCar = true;
      playerGroup.visible = false;
    }

    var p0 = sampledPoints[0];
    var p1 = sampledPoints[1];
    carX = p0.x;
    carZ = p0.z;
    carY = p0.y;
    carYaw = Math.atan2(p1.x - p0.x, p1.z - p0.z);
    carSpeed = 0;

    raceProgress = 0;
    lastNearestIdx = 0;

    bots[0].idxFloat = 0;
    bots[0].mesh.position.set(p0.x, p0.y, p0.z);
    bots[0].mesh.rotation.y = carYaw;
    bots[0].mesh.visible = true;

    bots[1].idxFloat = 0;
    bots[1].mesh.position.set(p0.x, p0.y, p0.z);
    bots[1].mesh.rotation.y = carYaw;
    bots[1].mesh.visible = true;

    countdownActive = true;
    countdownTimer = 3.0;
    countdownNum.textContent = "3";
    countdownBox.className = "countdown-box open";
    playTone(440, "sine", 0.16, 0.12);
    promptBanner.innerHTML = "<strong>PREPARE-SE:</strong> Contagem regressiva antes da largada...";
    updateHUD();
  }

  function finishRace() {
    raceActive = false;
    bots[0].mesh.visible = false;
    bots[1].mesh.visible = false;

    var playerScore = raceProgress;
    var b1Score = bots[0].idxFloat / totalSamples;
    var b2Score = bots[1].idxFloat / totalSamples;

    var rank = 1;
    if (b1Score > playerScore) rank++;
    if (b2Score > playerScore) rank++;

    var lvl = getPlayerLevel();
    var prize = rank === 1 ? Math.round(450 * lvl) : (rank === 2 ? Math.round(250 * lvl) : Math.round(130 * lvl));
    money += prize;

    playTone(523.25, "triangle", 0.18, 0.12, 783.99);
    resultPosEl.textContent = rank + "º LUGAR";
    resultPrizeEl.textContent = "+ " + formatBRL(prize);
    resultDetailEl.textContent =
      rank === 1
        ? "Excelente! Você cruzou o arco de chegada em 1º lugar!"
        : "Você cruzou o arco de chegada em " + rank + "º lugar!";

    activeModal = "result";
    raceResultOverlay.className = "modal-overlay open";
    updateHUD();
  }

  function closeResultModal() {
    activeModal = null;
    raceResultOverlay.className = "modal-overlay";
    promptBanner.innerHTML = "<strong>Setas (↑↓←→):</strong> mover/virar • <strong>Mouse:</strong> câmera • <strong>E:</strong> sair/entrar";
    stage.focus();
  }

  function toggleVehicle() {
    if (activeModal || raceActive || countdownActive) return;
    if (inCar) {
      inCar = false;
      carSpeed = 0;
      var exitPos = { x: carX - 2.4, z: carZ };
      resolveSolidCollisions(exitPos, 0.65);
      playerX = exitPos.x;
      playerZ = exitPos.z;
      playerGroup.visible = true;
      playerGroup.position.set(playerX, getCircuitHeightAt(playerX, playerZ), playerZ);
    } else if (nearCar()) {
      inCar = true;
      playerGroup.visible = false;
    }
    updateHUD();
  }

  function renderCarShop() {
    carShopMoney.textContent = formatBRL(money);
    motorLabel.textContent = "Motor Nv. " + motorLevel;
    var mCost = getMotorCost();
    buyMotorBtn.textContent = formatBRL(mCost);
    buyMotorBtn.disabled = money < mCost;

    carsListEl.innerHTML = "";
    CAR_CATALOG.forEach(function (car) {
      var owned = !!ownedCars[car.id];
      var equipped = currentCarId === car.id;
      var row = document.createElement("div");
      row.className = "preview-card";
      row.innerHTML =
        '<div class="car-thumb">' + createCarSVG(car, equipped ? currentPaint : car.color) + '</div>' +
        '<div class="card-body">' +
          '<div class="item-name">' + car.name + '</div>' +
          '<div class="item-sub">Vel. ' + car.baseSpeed + ' • Ganho ' + car.moneyMult + 'x</div>' +
        '</div>' +
        '<button class="btn ' + (owned ? (equipped ? '' : 'btn-green') : 'btn-amber') + '" type="button" ' +
          (equipped ? 'disabled' : (!owned && money < car.price ? 'disabled' : '')) + '>' +
          (equipped ? 'Em uso' : (owned ? 'Equipar' : formatBRL(car.price))) +
        '</button>';
      row.querySelector("button").addEventListener("click", function () {
        if (owned) {
          currentCarId = car.id;
          buildCarMesh(car, currentPaint);
        } else if (money >= car.price) {
          money -= car.price;
          ownedCars[car.id] = true;
          currentCarId = car.id;
          currentPaint = car.color;
          buildCarMesh(car, currentPaint);
        }
        renderCarShop();
        updateHUD();
      });
      carsListEl.appendChild(row);
    });

    carColorSwatchesEl.innerHTML = "";
    PAINTS.forEach(function (p) {
      var sw = document.createElement("div");
      sw.className = "swatch";
      sw.title = p.name;
      sw.style.background = p.css;
      sw.addEventListener("click", function () {
        currentPaint = p.hex;
        carBodyMat.color.setHex(p.hex);
        renderCarShop();
      });
      carColorSwatchesEl.appendChild(sw);
    });
  }

  function renderClothShop() {
    clothShopMoney.textContent = formatBRL(money);
    applyOutfitVisuals();

    outfitsListEl.innerHTML = "";
    OUTFIT_CATALOG.forEach(function (of) {
      var owned = !!ownedOutfits[of.id];
      var equipped = currentOutfitId === of.id;
      var card = document.createElement("div");
      card.className = "preview-card";
      card.innerHTML =
        '<div class="outfit-thumb">' + createOutfitSVG(of) + '</div>' +
        '<div class="card-body">' +
          '<div class="item-name">' + of.name + '</div>' +
          '<div class="item-sub">' + of.tag + '</div>' +
          '<button class="btn ' + (owned ? (equipped ? '' : 'btn-green') : 'btn-purple') + '" type="button" ' +
            (equipped ? 'disabled' : (!owned && money < of.price ? 'disabled' : '')) + '>' +
            (equipped ? 'Vestindo' : (owned ? 'Vestir' : 'Comprar ' + formatBRL(of.price))) +
          '</button>' +
        '</div>';
      card.querySelector("button").addEventListener("click", function () {
        if (owned) {
          currentOutfitId = of.id;
          applyOutfitVisuals();
        } else if (money >= of.price) {
          money -= of.price;
          ownedOutfits[of.id] = true;
          currentOutfitId = of.id;
          applyOutfitVisuals();
        }
        renderClothShop();
        updateHUD();
      });
      outfitsListEl.appendChild(card);
    });
  }

  function openModal(type) {
    if (raceActive || countdownActive) return;
    if (type === "car" && !isNearCarShop()) return;
    if (type === "cloth" && !isNearClothShop()) return;
    activeModal = type;
    carSpeed = 0;
    isDragging = false;
    carShopOverlay.className = type === "car" ? "modal-overlay open" : "modal-overlay";
    clothShopOverlay.className = type === "cloth" ? "modal-overlay open" : "modal-overlay";
    if (type === "car") renderCarShop();
    if (type === "cloth") renderClothShop();
  }

  function closeModal() {
    activeModal = null;
    carShopOverlay.className = "modal-overlay";
    clothShopOverlay.className = "modal-overlay";
    raceResultOverlay.className = "modal-overlay";
    stage.focus();
  }

  function updateHUD() {
    var pos = getActivePos();
    var reg = getRegionName(pos.x, pos.z);
    var nearC = isNearCarShop();
    var nearR = isNearClothShop();
    var nearT = isNearCircuit();

    moneyEl.textContent = formatBRL(money);
    distEl.textContent = Math.floor(distance) + " m";
    regionEl.textContent = reg;
    modeMini.textContent = inCar ? "CARRO" : "A PÉ";
    spdEl.textContent = inCar ? Math.round(Math.abs(carSpeed) * 4.2) + " km/h" : "8 km/h";

    if (countdownActive) {
      raceEl.textContent = "Largada...";
    } else if (raceActive) {
      var posRank = 1;
      var pProg = raceProgress;
      var b1P = bots[0].idxFloat / totalSamples;
      var b2P = bots[1].idxFloat / totalSamples;
      if (b1P > pProg) posRank++;
      if (b2P > pProg) posRank++;
      raceEl.textContent = posRank + "º (" + Math.min(100, Math.floor(raceProgress * 100)) + "%)";
    } else {
      raceEl.textContent = nearT ? "Pronta" : "Livre";
    }

    startRaceBtn.disabled = !nearT || raceActive || countdownActive;
    startRaceBtn.textContent = countdownActive
      ? "Contagem..."
      : (raceActive ? "Corrida em Andamento" : (nearT ? "Iniciar Corrida" : "Vá até o Circuito"));

    if (inCar) {
      toggleBtn.disabled = raceActive || countdownActive;
      toggleBtn.textContent = "Sair do Carro (E)";
    } else {
      toggleBtn.disabled = !nearCar() || raceActive || countdownActive;
      toggleBtn.textContent = nearCar() ? "Entrar no Carro (E)" : "Perto do Carro para entrar";
    }

    openCarShopBtn.disabled = !nearC || raceActive || countdownActive;
    openCarShopBtn.textContent = nearC ? "Entrar na Loja de Carros" : "Loja de Carros (Longe)";

    openClothShopBtn.disabled = !nearR || raceActive || countdownActive;
    openClothShopBtn.textContent = nearR ? "Entrar na Loja de Roupas" : "Loja de Roupas (Longe)";

    if (countdownActive) {
      statusHint.textContent = "Aguarde a contagem regressiva de 3 segundos para acelerar!";
    } else if (raceActive) {
      statusHint.textContent = "Retas longas liberadas! Acelere até o arco de chegada!";
    } else if (nearT) {
      statusHint.textContent = "Você está no Circuito! Clique em Iniciar Corrida sob o arco.";
    } else if (nearC) {
      statusHint.textContent = "Você está perto da Loja de Carros! Clique no botão para abrir.";
    } else if (nearR) {
      statusHint.textContent = "Você está perto da Loja de Roupas! Clique no botão para abrir.";
    } else {
      statusHint.textContent = "Região: " + reg + " • Mapa gigante com retas longas e água a leste.";
    }
  }

  function drawMinimap() {
    var mw = minimapCanvas.width;
    var mh = minimapCanvas.height;
    mctx.clearRect(0, 0, mw, mh);

    mctx.fillStyle = "#2b6e34";
    mctx.fillRect(0, 0, mw, mh);
    mctx.fillStyle = "#1b5e20";
    mctx.fillRect(0, 0, mw * 0.34, mh);
    mctx.fillStyle = "#e6c280";
    mctx.fillRect(mw * 0.65, 0, mw * 0.14, mh);
    mctx.fillStyle = "#0284c7";
    mctx.fillRect(mw * 0.79, 0, mw * 0.21, mh);
    mctx.fillStyle = "#475569";
    mctx.fillRect(mw * 0.34, mh * 0.25, mw * 0.31, mh * 0.42);

    mctx.fillStyle = "#1e293b";
    mctx.fillRect(mw * 0.47, 0, mw * 0.06, mh);
    mctx.fillRect(0, mh * 0.47, mw * 0.79, mh * 0.06);

    function toMap(wx, wz) {
      return { x: ((wx + HALF_W) / WORLD_SIZE) * mw, y: ((wz + HALF_W) / WORLD_SIZE) * mh };
    }

    // Pista destacada em vermelho no minimapa
    mctx.strokeStyle = "#ef4444";
    mctx.lineWidth = 3.2;
    mctx.beginPath();
    CIRCUIT_WAYPOINTS.forEach(function (wp, i) {
      var mp = toMap(wp.x, wp.z);
      if (i === 0) mctx.moveTo(mp.x, mp.y);
      else mctx.lineTo(mp.x, mp.y);
    });
    mctx.closePath();
    mctx.stroke();

    var sp = toMap(startPt.x, startPt.z);
    mctx.fillStyle = "#facc15";
    mctx.fillRect(sp.x - 4, sp.y - 3, 8, 6);

    var csm = toMap(CAR_SHOP_POS.x, CAR_SHOP_POS.z);
    mctx.fillStyle = "#facc15";
    mctx.fillRect(csm.x - 4, csm.y - 4, 8, 8);

    var rsm = toMap(CLOTH_SHOP_POS.x, CLOTH_SHOP_POS.z);
    mctx.fillStyle = "#c084fc";
    mctx.fillRect(rsm.x - 4, rsm.y - 4, 8, 8);

    if (raceActive || countdownActive) {
      bots.forEach(function (b) {
        var bm = toMap(b.mesh.position.x, b.mesh.position.z);
        mctx.fillStyle = "#10b981";
        mctx.beginPath();
        mctx.arc(bm.x, bm.y, 3.5, 0, Math.PI * 2);
        mctx.fill();
      });
    }

    var cm = toMap(carX, carZ);
    mctx.fillStyle = "#f97316";
    mctx.beginPath();
    mctx.arc(cm.x, cm.y, 4, 0, Math.PI * 2);
    mctx.fill();

    var pm = inCar ? cm : toMap(playerX, playerZ);
    mctx.fillStyle = "#38bdf8";
    mctx.beginPath();
    mctx.arc(pm.x, pm.y, 5, 0, Math.PI * 2);
    mctx.fill();
    mctx.strokeStyle = "#ffffff";
    mctx.lineWidth = 1.5;
    mctx.stroke();
  }

  stage.addEventListener("mousedown", function (e) {
    if (activeModal) return;
    isDragging = true;
    lastMouseX = e.clientX;
    lastMouseY = e.clientY;
    stage.focus();
  });

  window.addEventListener("mousemove", function (e) {
    if (!isDragging || activeModal) return;
    var dx = e.clientX - lastMouseX;
    var dy = e.clientY - lastMouseY;
    lastMouseX = e.clientX;
    lastMouseY = e.clientY;
    camYaw -= dx * 0.008;
    camPitch = Math.max(0.12, Math.min(1.15, camPitch + dy * 0.006));
  });

  window.addEventListener("mouseup", function () { isDragging = false; });

  window.addEventListener("keydown", function (e) {
    var k = e.key;
    if (k === "ArrowUp" || k === "ArrowDown" || k === "ArrowLeft" || k === "ArrowRight" || k === " ") {
      e.preventDefault();
    }
    keys[k] = true;
    if (k === "e" || k === "E") toggleVehicle();
    if (k === "Escape" && activeModal) {
      if (activeModal === "result") closeResultModal();
      else closeModal();
    }
  });

  window.addEventListener("keyup", function (e) { keys[e.key] = false; });

  buyMotorBtn.addEventListener("click", function () {
    var cost = getMotorCost();
    if (money >= cost) {
      money -= cost;
      motorLevel += 1;
      renderCarShop();
      updateHUD();
    }
  });

  toggleCapBtn.addEventListener("click", function () {
    capEnabled = !capEnabled;
    applyOutfitVisuals();
  });

  document.getElementById("beatBtn").addEventListener("click", toggleBeat);
  startRaceBtn.addEventListener("click", startRaceCountdown);
  closeResultBtn.addEventListener("click", closeResultModal);
  toggleBtn.addEventListener("click", toggleVehicle);
  openCarShopBtn.addEventListener("click", function () { openModal("car"); });
  closeCarShopBtn.addEventListener("click", closeModal);
  openClothShopBtn.addEventListener("click", function () { openModal("cloth"); });
  closeClothShopBtn.addEventListener("click", closeModal);

  function updateWaterWaves(sec) {
    simTime += sec;
    var arr = waterGeo.attributes.position.array;
    for (var i = 0; i < arr.length; i += 3) {
      var lx = waterBasePos[i];
      var ly = waterBasePos[i + 1];
      arr[i + 2] = Math.sin(lx * 0.35 + simTime * 2.6) * 0.08 + Math.cos(ly * 0.25 + simTime * 2.1) * 0.08;
    }
    waterGeo.attributes.position.needsUpdate = true;

    for (var s = splashes.length - 1; s >= 0; s--) {
      var sp = splashes[s];
      sp.life -= sec;
      sp.vy -= 9.8 * sec;
      sp.mesh.position.x += sp.vx * sec;
      sp.mesh.position.y += sp.vy * sec;
      sp.mesh.position.z += sp.vz * sec;
      if (sp.life <= 0) {
        scene.remove(sp.mesh);
        splashes.splice(s, 1);
      }
    }
  }

  function update(dt) {
    if (activeModal) return;
    var sec = dt / 1000;
    updateWaterWaves(sec);

    if (countdownActive) {
      var prevShown = Math.ceil(countdownTimer);
      countdownTimer -= sec;
      var shown = Math.ceil(countdownTimer);
      if (shown > 0) {
        countdownNum.textContent = String(shown);
        if (shown !== prevShown) playTone(440, "sine", 0.14, 0.1);
      } else {
        countdownActive = false;
        countdownBox.className = "countdown-box";
        raceActive = true;
        playTone(660, "triangle", 0.24, 0.14, 880);
        promptBanner.innerHTML = "<strong>VAI!</strong> Acelere nas retas longas e cruze o arco de chegada!";
      }
      carGroup.position.set(carX, carY, carZ);
      carGroup.rotation.y = carYaw;
      updateHUD();
      drawMinimap();
      return;
    }

    var up = !!keys["ArrowUp"];
    var down = !!keys["ArrowDown"];
    var left = !!keys["ArrowLeft"];
    var right = !!keys["ArrowRight"];
    var cur = getCurrentCar();

    if (inCar) {
      var maxSpd = cur.baseSpeed + (motorLevel - 1) * 7;
      var accel = 28 + (motorLevel - 1) * 5;

      if (up) carSpeed = Math.min(maxSpd, carSpeed + accel * sec);
      else if (down) carSpeed = Math.max(-12, carSpeed - accel * 1.15 * sec);
      else carSpeed *= Math.pow(0.35, sec);

      if (Math.abs(carSpeed) > 0.3) {
        var dirSign = carSpeed >= 0 ? 1 : -1;
        if (left) carYaw += 1.95 * dirSign * sec;
        if (right) carYaw -= 1.95 * dirSign * sec;
      }

      if (Math.abs(carSpeed) > 1.2) {
        playEngineTick(Math.abs(carSpeed));
      }

      var prevX = carX;
      var prevZ = carZ;
      var nextCar = {
        x: carX + Math.sin(carYaw) * carSpeed * sec,
        z: carZ + Math.cos(carYaw) * carSpeed * sec
      };
      nextCar.x = Math.max(-HALF_W + 5, Math.min(HALF_W - 4, nextCar.x));
      nextCar.z = Math.max(-HALF_W + 5, Math.min(HALF_W - 5, nextCar.z));

      resolveSolidCollisions(nextCar, 1.6);
      carX = nextCar.x;
      carZ = nextCar.z;
      carY = getCircuitHeightAt(carX, carZ);

      var carWaterNow = isInWater(carX, carZ, carY);
      if (carWaterNow) {
        carY = -0.12 + getWaterSurfaceY(carX, carZ, simTime) * 0.4;
        carSpeed *= Math.pow(0.45, sec);
        if (!wasInWater || (Math.abs(carSpeed) > 1.5 && Math.random() < 0.35)) {
          spawnSplashes(carX, carZ, wasInWater ? 4 : 10);
          if (!wasInWater) playTone(190, "sine", 0.16, 0.08, 95);
        }
      }
      wasInWater = carWaterNow;

      var moved = Math.hypot(carX - prevX, carZ - prevZ);
      if (moved > 0.02) {
        distance += moved;
        cashAcc += moved;
        while (cashAcc >= 12) {
          cashAcc -= 12;
          money += 12 * motorLevel * cur.moneyMult;
        }
      }

      if (raceActive) {
        var nearestIdx = findNearestCircuitIndex(carX, carZ);
        var deltaIdx = nearestIdx - lastNearestIdx;
        if (deltaIdx < -totalSamples / 2) deltaIdx += totalSamples;
        if (deltaIdx > totalSamples / 2) deltaIdx -= totalSamples;
        if (deltaIdx > 0) {
          raceProgress += deltaIdx / totalSamples;
        }
        lastNearestIdx = nearestIdx;

        var playerPaceSamples = Math.max(5.2, (Math.abs(carSpeed) / Math.max(1, maxSpd)) * 12.0 + 3.0);
        var levelAnchorSamples = 5.8 + getPlayerLevel() * 1.1;
        var targetBotPace = playerPaceSamples * 0.65 + levelAnchorSamples * 0.35;

        bots[0].speedSamplesPerSec += ((targetBotPace * 1.02) - bots[0].speedSamplesPerSec) * Math.min(1, sec * 3);
        bots[1].speedSamplesPerSec += ((targetBotPace * 0.93) - bots[1].speedSamplesPerSec) * Math.min(1, sec * 3);

        bots.forEach(function (b) {
          b.idxFloat += b.speedSamplesPerSec * sec;
          var idx0 = Math.floor(b.idxFloat) % totalSamples;
          var idx1 = (idx0 + 1) % totalSamples;
          var frac = b.idxFloat - Math.floor(b.idxFloat);

          var ptA = sampledPoints[idx0];
          var ptB = sampledPoints[idx1];
          var bx = ptA.x + (ptB.x - ptA.x) * frac;
          var bz = ptA.z + (ptB.z - ptA.z) * frac;
          var by = ptA.y + (ptB.y - ptA.y) * frac;

          var yawB = Math.atan2(ptB.x - ptA.x, ptB.z - ptA.z);
          b.mesh.position.set(bx + Math.cos(yawB) * b.offset, by, bz - Math.sin(yawB) * b.offset);
          b.mesh.rotation.y = yawB;
        });

        if (raceProgress >= 1.0) {
          finishRace();
        }
      }
    } else {
      var forwardInput = (up ? 1 : 0) - (down ? 1 : 0);
      var turnInput = (left ? 1 : 0) - (right ? 1 : 0);

      if (turnInput !== 0) {
        playerYaw += turnInput * 2.8 * sec;
      }

      var nextPlayer = { x: playerX, z: playerZ };
      var pWater = isInWater(playerX, playerZ, getCircuitHeightAt(playerX, playerZ));
      var walkSpd = pWater ? 4.8 : 8.2;

      if (forwardInput !== 0) {
        nextPlayer.x += Math.sin(playerYaw) * forwardInput * walkSpd * sec;
        nextPlayer.z += Math.cos(playerYaw) * forwardInput * walkSpd * sec;
        nextPlayer.x = Math.max(-HALF_W + 4, Math.min(HALF_W - 4, nextPlayer.x));
        nextPlayer.z = Math.max(-HALF_W + 4, Math.min(HALF_W - 4, nextPlayer.z));
        resolveSolidCollisions(nextPlayer, 0.65);

        distance += Math.hypot(nextPlayer.x - playerX, nextPlayer.z - playerZ) * 0.5;
        playerX = nextPlayer.x;
        playerZ = nextPlayer.z;
        walkCycle += sec * (pWater ? 7.5 : 11) * forwardInput;

        if (isInWater(playerX, playerZ, getCircuitHeightAt(playerX, playerZ)) && Math.random() < 0.25) {
          spawnSplashes(playerX, playerZ, 3);
        }
      } else {
        walkCycle = 0;
      }

      var nowInWater = isInWater(playerX, playerZ, getCircuitHeightAt(playerX, playerZ));
      if (nowInWater && !wasInWater) {
        spawnSplashes(playerX, playerZ, 8);
        playTone(220, "sine", 0.14, 0.08, 110);
      }
      wasInWater = nowInWater;

      var swing = Math.sin(walkCycle) * 0.55;
      leftLegGroup.rotation.x = swing;
      rightLegGroup.rotation.x = -swing;
      leftArm.rotation.x = -swing * 0.7;
      rightArm.rotation.x = swing * 0.7;

      var py = nowInWater ? -0.18 : getCircuitHeightAt(playerX, playerZ);
      playerGroup.position.set(playerX, py, playerZ);
      playerGroup.rotation.y = playerYaw;
    }

    carGroup.position.set(carX, carY, carZ);
    carGroup.rotation.y = carYaw;

    var active = getActivePos();
    for (var c = 0; c < coins.length; c++) {
      var coin = coins[c];
      coin.rotation.y += sec * 2.6;
      if (Math.hypot(active.x - coin.position.x, active.z - coin.position.z) < 2.8) {
        money += 45 * cur.moneyMult;
        playTone(587.33, "sine", 0.14, 0.1, 880);
        var nx = (Math.random() - 0.5) * 210;
        var nz = (Math.random() - 0.5) * 210;
        coin.position.set(nx, getCircuitHeightAt(nx, nz) + 0.75, nz);
      }
    }

    var focusX = inCar ? carX : playerX;
    var focusY = inCar ? carY : (wasInWater ? -0.18 : getCircuitHeightAt(playerX, playerZ));
    var focusZ = inCar ? carZ : playerZ;
    var targetYaw = inCar ? (carYaw + camYaw) : (playerYaw + camYaw);
    var distNow = inCar ? camDist : 7.2;
    var horizDist = Math.cos(camPitch) * distNow;
    var vertDist = focusY + Math.sin(camPitch) * distNow + (inCar ? 1.3 : 1.5);

    var desiredX = focusX - Math.sin(targetYaw) * horizDist;
    var desiredZ = focusZ - Math.cos(targetYaw) * horizDist;

    camera.position.x += (desiredX - camera.position.x) * Math.min(1, sec * 10);
    camera.position.y += (Math.max(1.2, vertDist) - camera.position.y) * Math.min(1, sec * 10);
    camera.position.z += (desiredZ - camera.position.z) * Math.min(1, sec * 10);
    camera.lookAt(focusX, focusY + (inCar ? 1.2 : 1.45), focusZ);

    updateHUD();
    drawMinimap();
  }

  function loop(now) {
    requestAnimationFrame(loop);
    if (!lastTime) lastTime = now;
    var dt = Math.min(50, now - lastTime);
    lastTime = now;
    update(dt);
    renderer.render(scene, camera);
  }

  buildCarMesh(CAR_CATALOG[0], currentPaint);
  applyOutfitVisuals();
  updateHUD();
  drawMinimap();
  stage.focus();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=675, scrolling=False)
