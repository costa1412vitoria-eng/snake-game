import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Mundo 3D • Cidade, Floresta e Praia",
    page_icon="🗺️",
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
<title>Mundo 3D • Cidade, Floresta e Praia</title>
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
    height: 460px;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #30363d;
    background: #182638;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
    outline: none;
  }
  canvas.main-view { display: block; width: 100%; height: 100%; }

  /* Minimapa no canto superior direito */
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
    font-size: 0.66rem;
    color: #94a3b8;
    display: flex;
    justify-content: space-between;
    gap: 6px;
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

  /* Overlay da Loja de Carros */
  .shop-overlay {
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
  .shop-overlay.open { display: flex; }
  .shop-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #30363d;
    padding-bottom: 8px;
  }
  .shop-header h3 { margin: 0; font-size: 1.18rem; color: #38bdf8; }
  .shop-grid {
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 12px;
    margin: 12px 0;
    overflow-y: auto;
  }
  .shop-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .shop-card h4 { margin: 0; font-size: 0.94rem; }
  .car-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0d1117;
    border: 1px solid #2b313a;
    border-radius: 8px;
    padding: 8px 10px;
    gap: 8px;
  }
  .car-info { display: flex; flex-direction: column; gap: 2px; }
  .car-name { font-weight: 700; font-size: 0.86rem; }
  .car-stats { font-size: 0.73rem; color: #8b949e; }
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
    gap: 10px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 9px 14px;
    flex-wrap: wrap;
  }
  .hint { font-size: 0.8rem; color: #8b949e; }
  .btn {
    border: none;
    border-radius: 8px;
    padding: 8px 13px;
    font-weight: 600;
    font-size: 0.84rem;
    cursor: pointer;
    color: #fff;
    background: #1f6feb;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #30363d; }
  .btn-green { background: #238636; }
  .btn-amber { background: #b45309; }
  .btn-red { background: #da3633; }

  @media (max-width: 680px) {
    .hud { grid-template-columns: repeat(2, 1fr); }
    .shop-grid { grid-template-columns: 1fr; }
    .stage-box { height: 390px; }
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
        <span>🏪 Loja</span>
        <span>🌲 Mata</span>
        <span>🏖️ Praia</span>
      </div>
    </div>

    <div id="promptBanner" class="prompt-banner">
      <strong>WASD / Setas:</strong> mover • <strong>E:</strong> sair/entrar no carro • <strong>L:</strong> Loja de Carros
    </div>

    <div id="shopOverlay" class="shop-overlay">
      <div class="shop-header">
        <h3>🏪 Loja de Carros & Oficina</h3>
        <button id="closeShopBtn" class="btn btn-red" type="button">Fechar (Esc)</button>
      </div>
      <div class="shop-grid">
        <div class="shop-card">
          <h4>🚘 Comprar / Trocar de Carro</h4>
          <div id="carsList" style="display:flex; flex-direction:column; gap:8px;"></div>
        </div>
        <div class="shop-card">
          <h4>🔧 Tuning do Carro Atual</h4>
          <div class="car-item">
            <div class="car-info">
              <span class="car-name" id="motorLabel">Motor Nv. 1</span>
              <span class="car-stats">+Velocidade e +Dinheiro por distância</span>
            </div>
            <button id="buyMotorBtn" class="btn btn-green" type="button">R$ 80</button>
          </div>
          <div>
            <div class="car-stats" style="margin-bottom:6px;">🎨 Pintura do veículo:</div>
            <div class="color-row" id="colorSwatches"></div>
          </div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.82rem; color:#8b949e;">
        <span>Saldo: <strong id="shopMoney" style="color:#3fb950;">R$ 150</strong></span>
        <span>A Loja fica fixa na Cidade — use o minimapa para voltar fácil!</span>
      </div>
    </div>
  </div>

  <div class="bar">
    <div class="hint" id="statusHint">Dirija livremente pela Cidade, Floresta e Praia e ganhe dinheiro.</div>
    <div style="display:flex; gap:8px;">
      <button id="toggleBtn" class="btn" type="button">Sair do Carro (E)</button>
      <button id="openShopBtn" class="btn btn-amber" type="button">Loja & Tuning (L)</button>
    </div>
  </div>
</div>

<script>
(function () {
  var WORLD_SIZE = 160; // de -80 a +80 em X e Z
  var HALF_W = WORLD_SIZE / 2;

  // Posição fixa da Loja de Carros na Cidade (X = 14, Z = -12)
  var SHOP_POS = { x: 14, z: -12 };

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

  var stage = document.getElementById("stage");
  var minimapCanvas = document.getElementById("minimapCanvas");
  var mctx = minimapCanvas.getContext("2d");

  var moneyEl = document.getElementById("moneyEl");
  var distEl = document.getElementById("distEl");
  var regionEl = document.getElementById("regionEl");
  var spdEl = document.getElementById("spdEl");
  var modeMini = document.getElementById("modeMini");
  var promptBanner = document.getElementById("promptBanner");
  var statusHint = document.getElementById("statusHint");
  var toggleBtn = document.getElementById("toggleBtn");
  var openShopBtn = document.getElementById("openShopBtn");
  var closeShopBtn = document.getElementById("closeShopBtn");
  var shopOverlay = document.getElementById("shopOverlay");
  var carsListEl = document.getElementById("carsList");
  var colorSwatchesEl = document.getElementById("colorSwatches");
  var buyMotorBtn = document.getElementById("buyMotorBtn");
  var motorLabel = document.getElementById("motorLabel");
  var shopMoney = document.getElementById("shopMoney");

  // Cena 3D
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x69b5e8);
  scene.fog = new THREE.Fog(0x7cc4f0, 55, 165);

  var width = stage.clientWidth || 840;
  var height = stage.clientHeight || 460;
  var camera = new THREE.PerspectiveCamera(56, width / height, 0.1, 260);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.appendChild(renderer.domElement);

  scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x2d4a32, 0.85));
  var sun = new THREE.DirectionalLight(0xfff5d6, 1.0);
  sun.position.set(35, 55, 28);
  sun.castShadow = true;
  sun.shadow.mapSize.width = 1024;
  sun.shadow.mapSize.height = 1024;
  scene.add(sun);

  // Terreno base: gramado verde
  var ground = new THREE.Mesh(
    new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE),
    new THREE.MeshStandardMaterial({ color: 0x3f8c3e, roughness: 0.92 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.05;
  ground.receiveShadow = true;
  scene.add(ground);

  // Região da Cidade (centro-norte: X de -28 a +28, Z de -45 a +15)
  var cityPlaza = new THREE.Mesh(
    new THREE.PlaneGeometry(56, 60),
    new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.88 })
  );
  cityPlaza.rotation.x = -Math.PI / 2;
  cityPlaza.position.set(0, 0.01, -15);
  cityPlaza.receiveShadow = true;
  scene.add(cityPlaza);

  // Avenida principal norte-sul e transversal
  var roadMat = new THREE.MeshStandardMaterial({ color: 0x1e242b, roughness: 0.85 });
  var mainRoadNS = new THREE.Mesh(new THREE.PlaneGeometry(10, 140), roadMat);
  mainRoadNS.rotation.x = -Math.PI / 2;
  mainRoadNS.position.set(0, 0.02, 0);
  mainRoadNS.receiveShadow = true;
  scene.add(mainRoadNS);

  var mainRoadEW = new THREE.Mesh(new THREE.PlaneGeometry(130, 9), roadMat);
  mainRoadEW.rotation.x = -Math.PI / 2;
  mainRoadEW.position.set(10, 0.02, -12);
  mainRoadEW.receiveShadow = true;
  scene.add(mainRoadEW);

  // Região da Praia (leste / direita: X de +32 a +80)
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

  // Textura de prédios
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

  // Prédios da cidade (evitando a área da Loja de Carros)
  var bColors = ["#334155", "#475569", "#2c4c6e", "#4a3b5c"];
  var buildingCoords = [
    [-16, -28, 8, 12, 8], [-16, -4, 7, 9, 7], [-16, 12, 8, 10, 7],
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

  // Loja de Carros FIXA e mais bonita (com base, fachada de vidro, faixa azul/dourada e letreiro)
  var shopGroup = new THREE.Group();
  var pad = new THREE.Mesh(
    new THREE.BoxGeometry(13.5, 0.22, 12.5),
    new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.75 })
  );
  pad.position.y = 0.11;
  pad.receiveShadow = true;
  shopGroup.add(pad);

  var mainHall = new THREE.Mesh(
    new THREE.BoxGeometry(9.6, 3.8, 8.2),
    new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45, metalness: 0.15 })
  );
  mainHall.position.set(0, 2.0, -0.5);
  mainHall.castShadow = true;
  mainHall.receiveShadow = true;
  shopGroup.add(mainHall);

  // Faixa decorativa no topo da loja
  var trim = new THREE.Mesh(
    new THREE.BoxGeometry(9.8, 0.45, 8.4),
    new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.35 })
  );
  trim.position.set(0, 3.95, -0.5);
  shopGroup.add(trim);

  // Vitrine iluminada na frente da loja (+Z)
  var glass = new THREE.Mesh(
    new THREE.BoxGeometry(7.6, 2.2, 0.25),
    new THREE.MeshStandardMaterial({ color: 0x7dd3fc, emissive: 0x0c4a6e, roughness: 0.15, metalness: 0.4 })
  );
  glass.position.set(0, 1.45, 3.62);
  shopGroup.add(glass);

  // Letreiro LOJA DE CARROS
  var signCanvas = document.createElement("canvas");
  signCanvas.width = 512;
  signCanvas.height = 96;
  var sg = signCanvas.getContext("2d");
  sg.fillStyle = "#0f172a";
  sg.fillRect(0, 0, 512, 96);
  sg.strokeStyle = "#facc15";
  sg.lineWidth = 6;
  sg.strokeRect(4, 4, 504, 88);
  sg.fillStyle = "#f8fafc";
  sg.font = "bold 36px sans-serif";
  sg.textAlign = "center";
  sg.textBaseline = "middle";
  sg.fillText("LOJA DE CARROS & TUNING", 256, 50);

  var signBoard = new THREE.Mesh(
    new THREE.PlaneGeometry(8.6, 1.55),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(signCanvas) })
  );
  signBoard.position.set(0, 4.95, 3.65);
  shopGroup.add(signBoard);

  shopGroup.position.set(SHOP_POS.x, 0, SHOP_POS.z);
  scene.add(shopGroup);

  // Floresta (região oeste / esquerda: X < -26)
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

  // Moedas espalhadas pelas regiões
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

  // Personagem 3D (quando fora do carro)
  var playerGroup = new THREE.Group();
  var torso = new THREE.Mesh(
    new THREE.CylinderGeometry(0.28, 0.32, 0.85, 14),
    new THREE.MeshStandardMaterial({ color: 0x38bdf8, roughness: 0.4 })
  );
  torso.position.y = 0.68;
  torso.castShadow = true;
  playerGroup.add(torso);

  var pHead = new THREE.Mesh(
    new THREE.SphereGeometry(0.28, 16, 16),
    new THREE.MeshStandardMaterial({ color: 0xfde68a, roughness: 0.45 })
  );
  pHead.position.y = 1.35;
  pHead.castShadow = true;
  playerGroup.add(pHead);
  playerGroup.visible = false;
  scene.add(playerGroup);

  // Estado do jogo
  var keys = {};
  var inCar = true;
  var shopOpen = false;
  var money = 150;
  var distance = 0;
  var cashAcc = 0;
  var motorLevel = 1;
  var ownedCars = { hatch: true, sport: false, super: false };
  var currentCarId = "hatch";
  var currentPaint = CAR_CATALOG[0].color;

  // Posição e orientação no mundo aberto (0, 0 é o centro da cidade; -Z é frente inicial)
  var carX = 0;
  var carZ = 4;
  var carYaw = 0;
  var carSpeed = 0;

  var playerX = 0;
  var playerZ = 4;
  var playerYaw = 0;
  var lastTime = 0;

  function getCurrentCar() {
    for (var i = 0; i < CAR_CATALOG.length; i++) {
      if (CAR_CATALOG[i].id === currentCarId) return CAR_CATALOG[i];
    }
    return CAR_CATALOG[0];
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

  function nearShop() {
    var p = getActivePos();
    return Math.hypot(p.x - SHOP_POS.x, p.z - (SHOP_POS.z + 4.5)) <= 7.5;
  }

  function toggleVehicle() {
    if (shopOpen) return;
    if (inCar) {
      inCar = false;
      carSpeed = 0;
      playerX = carX - Math.cos(carYaw) * 2.2;
      playerZ = carZ + Math.sin(carYaw) * 2.2;
      playerGroup.visible = true;
      playerGroup.position.set(playerX, 0, playerZ);
    } else if (nearCar()) {
      inCar = true;
      playerGroup.visible = false;
    }
    updateHUD();
  }

  function renderShop() {
    shopMoney.textContent = formatBRL(money);
    motorLabel.textContent = "Motor Nv. " + motorLevel;
    var mCost = getMotorCost();
    buyMotorBtn.textContent = formatBRL(mCost);
    buyMotorBtn.disabled = money < mCost;

    carsListEl.innerHTML = "";
    CAR_CATALOG.forEach(function (car) {
      var owned = !!ownedCars[car.id];
      var equipped = currentCarId === car.id;
      var row = document.createElement("div");
      row.className = "car-item";
      row.innerHTML =
        '<div class="car-info">' +
          '<span class="car-name">' + car.name + '</span>' +
          '<span class="car-stats">Vel. ' + car.baseSpeed + ' • Ganho ' + car.moneyMult + 'x</span>' +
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
        renderShop();
        updateHUD();
      });
      carsListEl.appendChild(row);
    });

    colorSwatchesEl.innerHTML = "";
    PAINTS.forEach(function (p) {
      var sw = document.createElement("div");
      sw.className = "swatch";
      sw.title = p.name;
      sw.style.background = p.css;
      sw.addEventListener("click", function () {
        currentPaint = p.hex;
        carBodyMat.color.setHex(p.hex);
      });
      colorSwatchesEl.appendChild(sw);
    });
  }

  function setShopOpen(open) {
    shopOpen = open;
    shopOverlay.className = open ? "shop-overlay open" : "shop-overlay";
    if (open) {
      carSpeed = 0;
      renderShop();
    } else {
      stage.focus();
    }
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

    if (nearShop()) {
      statusHint.textContent = "Você está perto da Loja de Carros! Aperte L ou clique em Loja & Tuning.";
    } else {
      statusHint.textContent = "Região: " + reg + " • Use o minimapa no canto para se localizar entre Cidade, Floresta e Praia.";
    }
  }

  function drawMinimap() {
    var mw = minimapCanvas.width;
    var mh = minimapCanvas.height;
    mctx.clearRect(0, 0, mw, mh);

    // Fundo floresta / grama
    mctx.fillStyle = "#2b6e34";
    mctx.fillRect(0, 0, mw, mh);

    // Floresta (oeste)
    mctx.fillStyle = "#1b5e20";
    mctx.fillRect(0, 0, mw * 0.34, mh);

    // Praia (areia + mar no leste)
    mctx.fillStyle = "#e6c280";
    mctx.fillRect(mw * 0.7, 0, mw * 0.16, mh);
    mctx.fillStyle = "#0284c7";
    mctx.fillRect(mw * 0.86, 0, mw * 0.14, mh);

    // Área da Cidade (centro)
    mctx.fillStyle = "#475569";
    mctx.fillRect(mw * 0.34, mh * 0.28, mw * 0.36, mh * 0.38);

    // Ruas principais
    mctx.fillStyle = "#1e293b";
    mctx.fillRect(mw * 0.47, 0, mw * 0.06, mh);
    mctx.fillRect(mw * 0.15, mh * 0.42, mw * 0.72, mh * 0.06);

    function toMap(wx, wz) {
      return {
        x: ((wx + HALF_W) / WORLD_SIZE) * mw,
        y: ((wz + HALF_W) / WORLD_SIZE) * mh
      };
    }

    // Loja de Carros fixa no minimapa
    var sm = toMap(SHOP_POS.x, SHOP_POS.z);
    mctx.fillStyle = "#facc15";
    mctx.fillRect(sm.x - 5, sm.y - 5, 10, 10);
    mctx.strokeStyle = "#0f172a";
    mctx.lineWidth = 1.5;
    mctx.strokeRect(sm.x - 5, sm.y - 5, 10, 10);

    // Carro no minimapa
    var cm = toMap(carX, carZ);
    mctx.fillStyle = "#ef4444";
    mctx.beginPath();
    mctx.arc(cm.x, cm.y, 4, 0, Math.PI * 2);
    mctx.fill();

    // Posição do jogador (carro ou personagem a pé)
    var pm = inCar ? cm : toMap(playerX, playerZ);
    mctx.fillStyle = "#38bdf8";
    mctx.beginPath();
    mctx.arc(pm.x, pm.y, 5, 0, Math.PI * 2);
    mctx.fill();
    mctx.strokeStyle = "#ffffff";
    mctx.lineWidth = 1.5;
    mctx.stroke();
  }

  buyMotorBtn.addEventListener("click", function () {
    var cost = getMotorCost();
    if (money >= cost) {
      money -= cost;
      motorLevel += 1;
      renderShop();
      updateHUD();
    }
  });
  toggleBtn.addEventListener("click", toggleVehicle);
  openShopBtn.addEventListener("click", function () { setShopOpen(true); });
  closeShopBtn.addEventListener("click", function () { setShopOpen(false); });
  stage.addEventListener("click", function () { if (!shopOpen) stage.focus(); });

  window.addEventListener("keydown", function (e) {
    var k = e.key;
    if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].indexOf(k) !== -1) e.preventDefault();
    keys[k] = true;
    if (k === "e" || k === "E") toggleVehicle();
    if (k === "l" || k === "L") setShopOpen(!shopOpen);
    if (k === "Escape" && shopOpen) setShopOpen(false);
  });
  window.addEventListener("keyup", function (e) { keys[e.key] = false; });

  function update(dt) {
    if (shopOpen) return;
    var sec = dt / 1000;
    var up = keys["ArrowUp"] || keys["w"] || keys["W"];
    var down = keys["ArrowDown"] || keys["s"] || keys["S"];
    var left = keys["ArrowLeft"] || keys["a"] || keys["A"];
    var right = keys["ArrowRight"] || keys["d"] || keys["D"];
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

      // Limites do mapa (sem entrar no mar fundo)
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
      var vx = (right ? 1 : 0) - (left ? 1 : 0);
      var vz = (down ? 1 : 0) - (up ? 1 : 0);
      if (vx !== 0 || vz !== 0) {
        var len = Math.hypot(vx, vz);
        vx /= len;
        vz /= len;
        var pPrevX = playerX;
        var pPrevZ = playerZ;
        playerX += vx * 7.5 * sec;
        playerZ += vz * 7.5 * sec;
        playerX = Math.max(-HALF_W + 3, Math.min(58, playerX));
        playerZ = Math.max(-HALF_W + 3, Math.min(HALF_W - 3, playerZ));
        playerYaw = Math.atan2(vx, vz);
        distance += Math.hypot(playerX - pPrevX, playerZ - pPrevZ) * 0.5;
      }
      playerGroup.position.set(playerX, 0, playerZ);
      playerGroup.rotation.y = playerYaw;
    }

    carGroup.position.set(carX, 0, carZ);
    carGroup.rotation.y = carYaw;

    // Coleta de moedas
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

    // Câmera segue atrás do alvo ativo (carro ou personagem)
    var focusX = inCar ? carX : playerX;
    var focusZ = inCar ? carZ : playerZ;
    var yaw = inCar ? carYaw : playerYaw;
    var camDist = inCar ? 10.5 : 8.5;
    var desiredX = focusX - Math.sin(yaw) * camDist;
    var desiredZ = focusZ - Math.cos(yaw) * camDist;

    camera.position.x += (desiredX - camera.position.x) * Math.min(1, sec * 6);
    camera.position.z += (desiredZ - camera.position.z) * Math.min(1, sec * 6);
    camera.position.y = inCar ? 5.6 : 5.2;
    camera.lookAt(focusX, 1.1, focusZ);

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
  updateHUD();
  drawMinimap();
  stage.focus();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=655, scrolling=False)
