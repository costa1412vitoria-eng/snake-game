import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Mundo 3D • Personagem, Roupas & Carros",
    page_icon="👕",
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
<title>Mundo 3D • Personagem, Roupas & Carros</title>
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
    max-width: 860px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .hud {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 9px 14px;
  }
  .stat { display: flex; flex-direction: column; gap: 2px; }
  .label { font-size: 0.72rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.4px; }
  .val { font-size: 1.05rem; font-weight: 700; }
  .money { color: #3fb950; }
  .dist { color: #58a6ff; }
  .region { color: #ffd43b; }
  .spd { color: #a5d6ff; }

  .stage-box {
    position: relative;
    width: 100%;
    height: 465px;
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
    width: 152px;
    height: 152px;
    border-radius: 6px;
    background: #0f172a;
  }
  .minimap-legend {
    margin-top: 4px;
    font-size: 0.65rem;
    color: #94a3b8;
    display: flex;
    justify-content: space-between;
    gap: 4px;
  }

  .prompt-banner {
    position: absolute;
    left: 12px;
    bottom: 10px;
    background: rgba(13, 17, 23, 0.84);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 0.78rem;
    color: #e2e8f0;
    z-index: 6;
  }

  .modal-overlay {
    position: absolute;
    inset: 0;
    background: rgba(9, 13, 22, 0.9);
    backdrop-filter: blur(5px);
    display: none;
    flex-direction: column;
    justify-content: space-between;
    padding: 16px;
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
  .modal-header h3 { margin: 0; font-size: 1.15rem; color: #38bdf8; }
  .modal-grid {
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 12px;
    margin: 10px 0;
    overflow-y: auto;
  }
  .card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .card h4 { margin: 0; font-size: 0.92rem; }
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
  .item-name { font-weight: 700; font-size: 0.86rem; }
  .item-sub { font-size: 0.73rem; color: #8b949e; }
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
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
    font-size: 0.82rem;
    cursor: pointer;
    color: #fff;
    background: #1f6feb;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #30363d; }
  .btn-green { background: #238636; }
  .btn-amber { background: #b45309; }
  .btn-purple { background: #7c3aed; }
  .btn-red { background: #da3633; }

  @media (max-width: 680px) {
    .hud { grid-template-columns: repeat(2, 1fr); }
    .modal-grid { grid-template-columns: 1fr; }
    .stage-box { height: 400px; }
  }
</style>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
</head>
<body>
<div class="shell">
  <div class="hud">
    <div class="stat">
      <span class="label">Dinheiro</span>
      <span id="moneyEl" class="val money">R$ 150</span>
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
  </div>

  <div class="stage-box" id="stage" tabindex="0">
    <div class="minimap-card">
      <div class="minimap-title">
        <span>MAPA</span>
        <span id="modeMini" style="color:#ffd43b;">CARRO</span>
      </div>
      <canvas id="minimapCanvas" class="minimap-canvas" width="152" height="152"></canvas>
      <div class="minimap-legend">
        <span>🏪 Carros</span>
        <span>👕 Roupas</span>
        <span>🏖️ Praia</span>
      </div>
    </div>

    <div id="promptBanner" class="prompt-banner">
      <strong>Setas (↑↓←→):</strong> mover/virar • <strong>Mouse:</strong> girar câmera • <strong>E:</strong> sair/entrar • <strong>R:</strong> Roupas • <strong>L:</strong> Carros
    </div>

    <!-- Loja de Carros e Tuning -->
    <div id="carShopOverlay" class="modal-overlay">
      <div class="modal-header">
        <h3>🏪 Loja de Carros & Tuning</h3>
        <button id="closeCarShopBtn" class="btn btn-red" type="button">Fechar (Esc)</button>
      </div>
      <div class="modal-grid">
        <div class="card">
          <h4>🚘 Comprar / Trocar de Carro</h4>
          <div id="carsList" style="display:flex; flex-direction:column; gap:8px;"></div>
        </div>
        <div class="card">
          <h4>🔧 Tuning do Carro Atual</h4>
          <div class="item-row">
            <div class="item-info">
              <span class="item-name" id="motorLabel">Motor Nv. 1</span>
              <span class="item-sub">+Velocidade e +Dinheiro por distância</span>
            </div>
            <button id="buyMotorBtn" class="btn btn-green" type="button">R$ 80</button>
          </div>
          <div>
            <div class="item-sub" style="margin-bottom:6px;">🎨 Pintura do veículo:</div>
            <div class="color-row" id="carColorSwatches"></div>
          </div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; color:#8b949e;">
        <span>Saldo: <strong id="carShopMoney" style="color:#3fb950;">R$ 150</strong></span>
        <span>Loja de Carros fixa no mapa</span>
      </div>
    </div>

    <!-- Loja de Roupas / Skins do Personagem -->
    <div id="clothShopOverlay" class="modal-overlay">
      <div class="modal-header">
        <h3>👕 Loja de Roupas & Skins</h3>
        <button id="closeClothShopBtn" class="btn btn-red" type="button">Fechar (Esc)</button>
      </div>
      <div class="modal-grid">
        <div class="card">
          <h4>🧥 Skins / Conjuntos do Personagem</h4>
          <div id="skinsList" style="display:flex; flex-direction:column; gap:8px;"></div>
        </div>
        <div class="card">
          <h4>🧢 Boné / Estilo Extra</h4>
          <div class="item-row">
            <div class="item-info">
              <span class="item-name" id="capLabel">Boné Esportivo</span>
              <span class="item-sub">Adiciona boné na cabeça do personagem</span>
            </div>
            <button id="toggleCapBtn" class="btn btn-purple" type="button">Ativado</button>
          </div>
          <div class="item-sub" style="margin-top:4px;">
            Dica: aperte <strong>E</strong> para sair do carro e ver seu personagem de perto andando pela cidade, floresta ou praia!
          </div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; color:#8b949e;">
        <span>Saldo: <strong id="clothShopMoney" style="color:#3fb950;">R$ 150</strong></span>
        <span>As skins mudam roupa, calça e cabelo do personagem</span>
      </div>
    </div>
  </div>

  <div class="bar">
    <div class="hint" id="statusHint">Use as setas para dirigir/andar e arraste o mouse para girar a câmera.</div>
    <div style="display:flex; gap:8px; flex-wrap:wrap;">
      <button id="toggleBtn" class="btn" type="button">Sair do Carro (E)</button>
      <button id="openClothShopBtn" class="btn btn-purple" type="button">Loja de Roupas (R)</button>
      <button id="openCarShopBtn" class="btn btn-amber" type="button">Loja de Carros (L)</button>
    </div>
  </div>
</div>

<script>
(function () {
  var WORLD_SIZE = 160;
  var HALF_W = WORLD_SIZE / 2;
  var CAR_SHOP_POS = { x: 14, z: -12 };
  var CLOTH_SHOP_POS = { x: -16, z: -12 };

  var CAR_CATALOG = [
    { id: "hatch", name: "Hatch Urbano", price: 0, baseSpeed: 22, moneyMult: 1, w: 1.9, h: 0.72, l: 3.7, cabinL: 1.9, color: 0xe63946 },
    { id: "sport", name: "Esportivo GT", price: 320, baseSpeed: 31, moneyMult: 2, w: 2.05, h: 0.58, l: 4.2, cabinL: 1.8, color: 0x0ea5e9 },
    { id: "super", name: "Supercarro V12", price: 750, baseSpeed: 40, moneyMult: 3, w: 2.15, h: 0.5, l: 4.5, cabinL: 1.6, color: 0xfacc15 }
  ];

  var PAINTS = [
    { name: "Vermelho", hex: 0xe63946, css: "#e63946" },
    { name: "Azul", hex: 0x0ea5e9, css: "#0ea5e9" },
    { name: "Amarelo", hex: 0xfacc15, css: "#facc15" },
    { name: "Verde", hex: 0x22c55e, css: "#22c55e" },
    { name: "Roxo", hex: 0xa855f7, css: "#a855f7" },
    { name: "Branco", hex: 0xf8fafc, css: "#f8fafc" }
  ];

  var SKIN_CATALOG = [
    {
      id: "casual",
      name: "Estilo Urbano Azul",
      price: 0,
      skin: 0xf5cfa0,
      hair: 0x2b1b12,
      shirt: 0x0284c7,
      pants: 0x1e293b,
      cap: 0x38bdf8
    },
    {
      id: "runner",
      name: "Esportivo Neon",
      price: 120,
      skin: 0xe0ac69,
      hair: 0x111827,
      shirt: 0x16a34a,
      pants: 0x0f172a,
      cap: 0x4ade80
    },
    {
      id: "vip",
      name: "VIP Dourado & Roxo",
      price: 260,
      skin: 0xfde2c4,
      hair: 0x4a2c18,
      shirt: 0x7c3aed,
      pants: 0x18181b,
      cap: 0xfacc15
    },
    {
      id: "beach",
      name: "Praia & Verão",
      price: 180,
      skin: 0xc68642,
      hair: 0x1f2937,
      shirt: 0xf97316,
      pants: 0x2563eb,
      cap: 0xfef08a
    }
  ];

  var stage = document.getElementById("stage");
  var minimapCanvas = document.getElementById("minimapCanvas");
  var mctx = minimapCanvas.getContext("2d");

  var moneyEl = document.getElementById("moneyEl");
  var distEl = document.getElementById("distEl");
  var regionEl = document.getElementById("regionEl");
  var spdEl = document.getElementById("spdEl");
  var modeMini = document.getElementById("modeMini");
  var statusHint = document.getElementById("statusHint");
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
  var skinsListEl = document.getElementById("skinsList");
  var toggleCapBtn = document.getElementById("toggleCapBtn");
  var capLabel = document.getElementById("capLabel");
  var clothShopMoney = document.getElementById("clothShopMoney");

  // Cena 3D
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x69b5e8);
  scene.fog = new THREE.Fog(0x7cc4f0, 55, 165);

  var width = stage.clientWidth || 840;
  var height = stage.clientHeight || 465;
  var camera = new THREE.PerspectiveCamera(56, width / height, 0.1, 260);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.appendChild(renderer.domElement);

  scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x2d4a32, 0.88));
  var sun = new THREE.DirectionalLight(0xfff5d6, 1.05);
  sun.position.set(35, 55, 28);
  sun.castShadow = true;
  sun.shadow.mapSize.width = 1024;
  sun.shadow.mapSize.height = 1024;
  scene.add(sun);

  // Terreno
  var ground = new THREE.Mesh(
    new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ color: 0x3f8c3e, roughness: 0.92 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.05;
  ground.receiveShadow = true;
  scene.add(ground);

  var cityPlaza = new THREE.Mesh(
    new THREE.PlaneGeometry(58, 60),
    new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.88 })
  );
  cityPlaza.rotation.x = -Math.PI / 2;
  cityPlaza.position.set(0, 0.01, -15);
  cityPlaza.receiveShadow = true;
  scene.add(cityPlaza);

  var roadMat = new THREE.MeshStandardMaterial({ color: 0x1e242b, roughness: 0.85 });
  var mainRoadNS = new THREE.Mesh(new THREE.PlaneGeometry(10, 140), roadMat);
  mainRoadNS.rotation.x = -Math.PI / 2;
  mainRoadNS.position.set(0, 0.02, 0);
  mainRoadNS.receiveShadow = true;
  scene.add(mainRoadNS);

  var mainRoadEW = new THREE.Mesh(new THREE.PlaneGeometry(130, 9), roadMat);
  mainRoadEW.rotation.x = -Math.PI / 2;
  mainRoadEW.position.set(0, 0.02, -12);
  mainRoadEW.receiveShadow = true;
  scene.add(mainRoadEW);

  // Praia
  var sand = new THREE.Mesh(
    new THREE.PlaneGeometry(48, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ color: 0xf3d59b, roughness: 0.9 })
  );
  sand.rotation.x = -Math.PI / 2;
  sand.position.set(56, 0.0, 0);
  sand.receiveShadow = true;
  scene.add(sand);

  var ocean = new THREE.Mesh(
    new THREE.PlaneGeometry(24, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.3, metalness: 0.25 })
  );
  ocean.rotation.x = -Math.PI / 2;
  ocean.position.set(68, 0.03, 0);
  scene.add(ocean);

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
    [-16, -30, 8, 12, 8], [-16, 8, 8, 10, 7],
    [14, -30, 8, 11, 7], [24, -26, 7, 14, 7], [24, 6, 8, 9, 7]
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
    var m = new THREE.Mesh(
      new THREE.PlaneGeometry(8.2, 1.5),
      new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c) })
    );
    return m;
  }

  // Loja de Carros fixa (direita da cidade)
  var carShopGroup = new THREE.Group();
  var cPad = new THREE.Mesh(new THREE.BoxGeometry(12.5, 0.22, 11.5), new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.75 }));
  cPad.position.y = 0.11;
  cPad.receiveShadow = true;
  carShopGroup.add(cPad);

  var cHall = new THREE.Mesh(new THREE.BoxGeometry(9.2, 3.6, 7.8), new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45 }));
  cHall.position.set(0, 1.9, -0.4);
  cHall.castShadow = true;
  carShopGroup.add(cHall);

  var cTrim = new THREE.Mesh(new THREE.BoxGeometry(9.4, 0.4, 8.0), new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.35 }));
  cTrim.position.set(0, 3.8, -0.4);
  carShopGroup.add(cTrim);

  var cSign = makeSignBoard("LOJA DE CARROS", "#0f172a", "#facc15");
  cSign.position.set(0, 4.7, 3.45);
  carShopGroup.add(cSign);
  carShopGroup.position.set(CAR_SHOP_POS.x, 0, CAR_SHOP_POS.z);
  scene.add(carShopGroup);

  // Loja de Roupas fixa (esquerda da cidade)
  var clothShopGroup = new THREE.Group();
  var rPad = new THREE.Mesh(new THREE.BoxGeometry(12.5, 0.22, 11.5), new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.75 }));
  rPad.position.y = 0.11;
  rPad.receiveShadow = true;
  clothShopGroup.add(rPad);

  var rHall = new THREE.Mesh(new THREE.BoxGeometry(9.2, 3.6, 7.8), new THREE.MeshStandardMaterial({ color: 0x2e1065, roughness: 0.45 }));
  rHall.position.set(0, 1.9, -0.4);
  rHall.castShadow = true;
  clothShopGroup.add(rHall);

  var rTrim = new THREE.Mesh(new THREE.BoxGeometry(9.4, 0.4, 8.0), new THREE.MeshStandardMaterial({ color: 0xa855f7, roughness: 0.35 }));
  rTrim.position.set(0, 3.8, -0.4);
  clothShopGroup.add(rTrim);

  var rSign = makeSignBoard("LOJA DE ROUPAS", "#1e1b4b", "#c084fc");
  rSign.position.set(0, 4.7, 3.45);
  clothShopGroup.add(rSign);
  clothShopGroup.position.set(CLOTH_SHOP_POS.x, 0, CLOTH_SHOP_POS.z);
  scene.add(clothShopGroup);

  // Floresta
  var trunkMat = new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.9 });
  var crownMatA = new THREE.MeshStandardMaterial({ color: 0x1b5e20, roughness: 0.85 });
  var crownMatB = new THREE.MeshStandardMaterial({ color: 0x2e7d32, roughness: 0.85 });
  var treeSpots = [
    [-34, -45], [-44, -36], [-56, -48], [-32, -22], [-48, -18], [-62, -26],
    [-36, 4], [-50, 8], [-64, -2], [-34, 24], [-48, 28], [-60, 22],
    [-38, 44], [-54, 46], [-26, -42], [-28, 38]
  ];
  treeSpots.forEach(function (spot, idx) {
    var tg = new THREE.Group();
    var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.38, 1.8, 8), trunkMat);
    trunk.position.y = 0.9;
    trunk.castShadow = true;
    tg.add(trunk);

    var crown = new THREE.Mesh(new THREE.ConeGeometry(1.85, 3.8, 8), idx % 2 === 0 ? crownMatA : crownMatB);
    crown.position.y = 3.4;
    crown.castShadow = true;
    tg.add(crown);

    tg.position.set(spot[0], 0, spot[1]);
    scene.add(tg);
  });

  // Moedas
  var coins = [];
  var coinGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.16, 16);
  var coinMat = new THREE.MeshStandardMaterial({ color: 0xffd43b, metalness: 0.55, roughness: 0.25 });
  var coinSpots = [
    [0, -24], [0, 8], [18, -12], [-8, -12],
    [-42, -10], [-52, 16], [-38, 32],
    [44, -24], [46, 6], [42, 28], [48, -42]
  ];
  coinSpots.forEach(function (cs) {
    var cm = new THREE.Mesh(coinGeo, coinMat);
    cm.rotation.z = Math.PI / 2;
    cm.position.set(cs[0], 0.75, cs[1]);
    scene.add(cm);
    coins.push(cm);
  });

  // Carro 3D
  var carGroup = new THREE.Group();
  var carBodyMat = new THREE.MeshStandardMaterial({ color: CAR_CATALOG[0].color, roughness: 0.3, metalness: 0.35 });
  scene.add(carGroup);

  function buildCarMesh(carDef, paintHex) {
    while (carGroup.children.length > 0) carGroup.remove(carGroup.children[0]);
    carBodyMat = new THREE.MeshStandardMaterial({ color: paintHex, roughness: 0.3, metalness: 0.35 });
    var body = new THREE.Mesh(new THREE.BoxGeometry(carDef.w, carDef.h, carDef.l), carBodyMat);
    body.position.y = carDef.h / 2 + 0.3;
    body.castShadow = true;
    carGroup.add(body);

    var cabin = new THREE.Mesh(
      new THREE.BoxGeometry(carDef.w - 0.35, 0.58, carDef.cabinL),
      new THREE.MeshStandardMaterial({ color: 0xbae6fd, roughness: 0.2, metalness: 0.4 })
    );
    cabin.position.set(0, carDef.h + 0.56, 0.1);
    cabin.castShadow = true;
    carGroup.add(cabin);

    var wheelGeo = new THREE.CylinderGeometry(0.36, 0.36, 0.28, 14);
    var wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 });
    var wx = carDef.w / 2 - 0.05;
    var wz = carDef.l / 2 - 0.75;
    [[-wx, 0.36, -wz], [wx, 0.36, -wz], [-wx, 0.36, wz], [wx, 0.36, wz]].forEach(function (pos) {
      var w = new THREE.Mesh(wheelGeo, wheelMat);
      w.rotation.z = Math.PI / 2;
      w.position.set(pos[0], pos[1], pos[2]);
      carGroup.add(w);
    });
  }

  // Personagem 3D detalhado (com rosto, cabelo/boné, tronco, braços e pernas)
  var playerGroup = new THREE.Group();
  var skinMat = new THREE.MeshStandardMaterial({ color: SKIN_CATALOG[0].skin, roughness: 0.5 });
  var hairMat = new THREE.MeshStandardMaterial({ color: SKIN_CATALOG[0].hair, roughness: 0.75 });
  var shirtMat = new THREE.MeshStandardMaterial({ color: SKIN_CATALOG[0].shirt, roughness: 0.6 });
  var pantsMat = new THREE.MeshStandardMaterial({ color: SKIN_CATALOG[0].pants, roughness: 0.7 });
  var capMat = new THREE.MeshStandardMaterial({ color: SKIN_CATALOG[0].cap, roughness: 0.45 });

  // Tronco (camiseta)
  var torsoMesh = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.76, 0.38), shirtMat);
  torsoMesh.position.y = 1.12;
  torsoMesh.castShadow = true;
  playerGroup.add(torsoMesh);

  // Cabeça
  var headGroup = new THREE.Group();
  headGroup.position.set(0, 1.82, 0);
  var headMesh = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.56, 0.56), skinMat);
  headMesh.castShadow = true;
  headGroup.add(headMesh);

  // Cabelo na parte superior/traseira
  var hairMesh = new THREE.Mesh(new THREE.BoxGeometry(0.59, 0.2, 0.59), hairMat);
  hairMesh.position.set(0, 0.24, -0.02);
  headGroup.add(hairMesh);

  // Boné (opcional na loja de roupas)
  var capGroup = new THREE.Group();
  var capTop = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.16, 0.58), capMat);
  capTop.position.set(0, 0.33, -0.02);
  capGroup.add(capTop);
  var capBrim = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.06, 0.28), capMat);
  capBrim.position.set(0, 0.27, 0.34);
  capGroup.add(capBrim);
  headGroup.add(capGroup);

  // Rosto: olhos, sobrancelhas, nariz e boca (frente em +Z)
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

  // Braços
  var leftArm = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.68, 0.24), skinMat);
  leftArm.position.set(-0.46, 1.12, 0);
  leftArm.castShadow = true;
  var rightArm = leftArm.clone();
  rightArm.position.x = 0.46;

  // Pernas (calça)
  var leftLeg = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.72, 0.28), pantsMat);
  leftLeg.position.set(-0.18, 0.38, 0);
  leftLeg.castShadow = true;
  var rightLeg = leftLeg.clone();
  rightLeg.position.x = 0.18;

  playerGroup.add(leftArm, rightArm, leftLeg, rightLeg);
  playerGroup.visible = false;
  scene.add(playerGroup);

  // Estado
  var keys = {};
  var inCar = true;
  var activeModal = null; // null | "car" | "cloth"
  var money = 150;
  var distance = 0;
  var cashAcc = 0;
  var motorLevel = 1;
  var ownedCars = { hatch: true, sport: false, super: false };
  var currentCarId = "hatch";
  var currentPaint = CAR_CATALOG[0].color;

  var ownedSkins = { casual: true, runner: false, vip: false, beach: false };
  var currentSkinId = "casual";
  var capEnabled = true;

  var carX = 0;
  var carZ = 4;
  var carYaw = Math.PI;
  var carSpeed = 0;

  var playerX = 0;
  var playerZ = 4;
  var playerYaw = Math.PI;
  var walkCycle = 0;
  var lastTime = 0;

  // Câmera no mouse
  var camYaw = 0;
  var camPitch = 0.34;
  var camDist = 10.5;
  var isDragging = false;
  var lastMouseX = 0;
  var lastMouseY = 0;

  function getCurrentCar() {
    for (var i = 0; i < CAR_CATALOG.length; i++) {
      if (CAR_CATALOG[i].id === currentCarId) return CAR_CATALOG[i];
    }
    return CAR_CATALOG[0];
  }

  function getCurrentSkin() {
    for (var i = 0; i < SKIN_CATALOG.length; i++) {
      if (SKIN_CATALOG[i].id === currentSkinId) return SKIN_CATALOG[i];
    }
    return SKIN_CATALOG[0];
  }

  function applySkinVisuals() {
    var sk = getCurrentSkin();
    skinMat.color.setHex(sk.skin);
    hairMat.color.setHex(sk.hair);
    shirtMat.color.setHex(sk.shirt);
    pantsMat.color.setHex(sk.pants);
    capMat.color.setHex(sk.cap);
    capGroup.visible = capEnabled;
    capLabel.textContent = capEnabled ? "Boné Ativado" : "Sem Boné";
    toggleCapBtn.textContent = capEnabled ? "Tirar Boné" : "Colocar Boné";
  }

  function formatBRL(v) {
    return "R$ " + Math.floor(v).toLocaleString("pt-BR");
  }

  function getMotorCost() {
    return 80 * motorLevel;
  }

  function getActivePos() {
    return inCar ? { x: carX, z: carZ } : { x: playerX, z: playerZ };
  }

  function getRegionName(x) {
    if (x < -25) return "Floresta";
    if (x > 34) return "Praia";
    return "Cidade";
  }

  function nearCar() {
    return Math.hypot(playerX - carX, playerZ - carZ) <= 3.8;
  }

  function toggleVehicle() {
    if (activeModal) return;
    if (inCar) {
      inCar = false;
      carSpeed = 0;
      playerX = carX - 2.1;
      playerZ = carZ;
      playerGroup.visible = true;
      playerGroup.position.set(playerX, 0, playerZ);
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
      row.className = "item-row";
      row.innerHTML =
        '<div class="item-info">' +
          '<span class="item-name">' + car.name + '</span>' +
          '<span class="item-sub">Vel. ' + car.baseSpeed + ' • Ganho ' + car.moneyMult + 'x</span>' +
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
      });
      carColorSwatchesEl.appendChild(sw);
    });
  }

  function renderClothShop() {
    clothShopMoney.textContent = formatBRL(money);
    applySkinVisuals();

    skinsListEl.innerHTML = "";
    SKIN_CATALOG.forEach(function (sk) {
      var owned = !!ownedSkins[sk.id];
      var equipped = currentSkinId === sk.id;
      var row = document.createElement("div");
      row.className = "item-row";
      row.innerHTML =
        '<div class="item-info">' +
          '<span class="item-name">' + sk.name + '</span>' +
          '<span class="item-sub">Visual completo do personagem</span>' +
        '</div>' +
        '<button class="btn ' + (owned ? (equipped ? '' : 'btn-green') : 'btn-purple') + '" type="button" ' +
          (equipped ? 'disabled' : (!owned && money < sk.price ? 'disabled' : '')) + '>' +
          (equipped ? 'Vestindo' : (owned ? 'Vestir' : formatBRL(sk.price))) +
        '</button>';
      row.querySelector("button").addEventListener("click", function () {
        if (owned) {
          currentSkinId = sk.id;
          applySkinVisuals();
        } else if (money >= sk.price) {
          money -= sk.price;
          ownedSkins[sk.id] = true;
          currentSkinId = sk.id;
          applySkinVisuals();
        }
        renderClothShop();
        updateHUD();
      });
      skinsListEl.appendChild(row);
    });
  }

  function openModal(type) {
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
    stage.focus();
  }

  function updateHUD() {
    var pos = getActivePos();
    var reg = getRegionName(pos.x);
    moneyEl.textContent = formatBRL(money);
    distEl.textContent = Math.floor(distance) + " m";
    regionEl.textContent = reg;
    modeMini.textContent = inCar ? "CARRO" : "A PÉ";
    spdEl.textContent = inCar ? Math.round(Math.abs(carSpeed) * 4.2) + " km/h" : "7 km/h";

    if (inCar) {
      toggleBtn.disabled = false;
      toggleBtn.textContent = "Sair do Carro (E)";
    } else {
      toggleBtn.disabled = !nearCar();
      toggleBtn.textContent = nearCar() ? "Entrar no Carro (E)" : "Perto do Carro para entrar";
    }
    statusHint.textContent = "Região: " + reg + " • Aperte E para andar a pé e ver o personagem, R para Roupas e L para Carros.";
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
    mctx.fillRect(mw * 0.7, 0, mw * 0.16, mh);
    mctx.fillStyle = "#0284c7";
    mctx.fillRect(mw * 0.86, 0, mw * 0.14, mh);
    mctx.fillStyle = "#475569";
    mctx.fillRect(mw * 0.34, mh * 0.28, mw * 0.36, mh * 0.38);
    mctx.fillStyle = "#1e293b";
    mctx.fillRect(mw * 0.47, 0, mw * 0.06, mh);
    mctx.fillRect(mw * 0.15, mh * 0.42, mw * 0.72, mh * 0.06);

    function toMap(wx, wz) {
      return { x: ((wx + HALF_W) / WORLD_SIZE) * mw, y: ((wz + HALF_W) / WORLD_SIZE) * mh };
    }

    var csm = toMap(CAR_SHOP_POS.x, CAR_SHOP_POS.z);
    mctx.fillStyle = "#facc15";
    mctx.fillRect(csm.x - 4, csm.y - 4, 8, 8);

    var rsm = toMap(CLOTH_SHOP_POS.x, CLOTH_SHOP_POS.z);
    mctx.fillStyle = "#c084fc";
    mctx.fillRect(rsm.x - 4, rsm.y - 4, 8, 8);

    var cm = toMap(carX, carZ);
    mctx.fillStyle = "#ef4444";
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
    if (k === "l" || k === "L") openModal(activeModal === "car" ? null : "car");
    if (k === "r" || k === "R") openModal(activeModal === "cloth" ? null : "cloth");
    if (k === "Escape" && activeModal) closeModal();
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
    applySkinVisuals();
  });

  toggleBtn.addEventListener("click", toggleVehicle);
  openCarShopBtn.addEventListener("click", function () { openModal("car"); });
  closeCarShopBtn.addEventListener("click", closeModal);
  openClothShopBtn.addEventListener("click", function () { openModal("cloth"); });
  closeClothShopBtn.addEventListener("click", closeModal);

  function update(dt) {
    if (activeModal) return;
    var sec = dt / 1000;
    var up = !!keys["ArrowUp"];
    var down = !!keys["ArrowDown"];
    var left = !!keys["ArrowLeft"];
    var right = !!keys["ArrowRight"];
    var cur = getCurrentCar();

    if (inCar) {
      var maxSpd = cur.baseSpeed + (motorLevel - 1) * 5;
      var accel = 22 + (motorLevel - 1) * 4;

      if (up) carSpeed = Math.min(maxSpd, carSpeed + accel * sec);
      else if (down) carSpeed = Math.max(-10, carSpeed - accel * 1.15 * sec);
      else carSpeed *= Math.pow(0.35, sec);

      if (Math.abs(carSpeed) > 0.3) {
        var dirSign = carSpeed >= 0 ? 1 : -1;
        if (left) carYaw += 2.1 * dirSign * sec;
        if (right) carYaw -= 2.1 * dirSign * sec;
      }

      var prevX = carX;
      var prevZ = carZ;
      carX += Math.sin(carYaw) * carSpeed * sec;
      carZ += Math.cos(carYaw) * carSpeed * sec;

      carX = Math.max(-HALF_W + 4, Math.min(58, carX));
      carZ = Math.max(-HALF_W + 4, Math.min(HALF_W - 4, carZ));

      var moved = Math.hypot(carX - prevX, carZ - prevZ);
      if (moved > 0) {
        distance += moved;
        cashAcc += moved;
        while (cashAcc >= 10) {
          cashAcc -= 10;
          money += 5 * motorLevel * cur.moneyMult;
        }
      }
    } else {
      var forwardInput = (up ? 1 : 0) - (down ? 1 : 0);
      var turnInput = (left ? 1 : 0) - (right ? 1 : 0);

      if (turnInput !== 0) {
        playerYaw += turnInput * 2.8 * sec;
      }

      if (forwardInput !== 0) {
        var pPrevX = playerX;
        var pPrevZ = playerZ;
        playerX += Math.sin(playerYaw) * forwardInput * 7.5 * sec;
        playerZ += Math.cos(playerYaw) * forwardInput * 7.5 * sec;
        playerX = Math.max(-HALF_W + 3, Math.min(58, playerX));
        playerZ = Math.max(-HALF_W + 3, Math.min(HALF_W - 3, playerZ));
        distance += Math.hypot(playerX - pPrevX, playerZ - pPrevZ) * 0.5;
        walkCycle += sec * 11 * forwardInput;
      } else {
        walkCycle = 0;
      }

      // Animação suave de braços e pernas ao andar
      var swing = Math.sin(walkCycle) * 0.55;
      leftLeg.rotation.x = swing;
      rightLeg.rotation.x = -swing;
      leftArm.rotation.x = -swing * 0.7;
      rightArm.rotation.x = swing * 0.7;

      playerGroup.position.set(playerX, 0, playerZ);
      playerGroup.rotation.y = playerYaw;
    }

    carGroup.position.set(carX, 0, carZ);
    carGroup.rotation.y = carYaw;

    var active = getActivePos();
    for (var c = 0; c < coins.length; c++) {
      var coin = coins[c];
      coin.rotation.y += sec * 2.6;
      if (Math.hypot(active.x - coin.position.x, active.z - coin.position.z) < 2.5) {
        money += 20 * cur.moneyMult;
        coin.position.x = (Math.random() - 0.5) * 95;
        coin.position.z = (Math.random() - 0.5) * 95;
      }
    }

    var focusX = inCar ? carX : playerX;
    var focusZ = inCar ? carZ : playerZ;
    var targetYaw = inCar ? (carYaw + camYaw) : (playerYaw + camYaw);
    var distNow = inCar ? camDist : 6.8;
    var horizDist = Math.cos(camPitch) * distNow;
    var vertDist = Math.sin(camPitch) * distNow + (inCar ? 1.2 : 1.5);

    var desiredX = focusX - Math.sin(targetYaw) * horizDist;
    var desiredZ = focusZ - Math.cos(targetYaw) * horizDist;

    camera.position.x += (desiredX - camera.position.x) * Math.min(1, sec * 10);
    camera.position.y += (Math.max(1.2, vertDist) - camera.position.y) * Math.min(1, sec * 10);
    camera.position.z += (desiredZ - camera.position.z) * Math.min(1, sec * 10);
    camera.lookAt(focusX, inCar ? 1.15 : 1.45, focusZ);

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
  applySkinVisuals();
  updateHUD();
  drawMinimap();
  stage.focus();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=660, scrolling=False)
