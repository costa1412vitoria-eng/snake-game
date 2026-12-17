import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Cidade 3D • Carros & Tuning",
    page_icon="🏙️",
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
<title>Cidade 3D • Carros & Tuning</title>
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
    max-width: 840px;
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
  .mode { color: #ffd43b; }
  .spd { color: #a5d6ff; }

  .stage-box {
    position: relative;
    width: 100%;
    height: 440px;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #30363d;
    background: #1e293b;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
    outline: none;
  }
  canvas { display: block; width: 100%; height: 100%; }

  .shop-badge {
    position: absolute;
    top: 10px;
    left: 12px;
    background: rgba(15, 23, 42, 0.82);
    border: 1px solid #38bdf8;
    color: #e0f2fe;
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 0.8rem;
    font-weight: 600;
    pointer-events: none;
  }

  /* Painel da Loja de Carros */
  .shop-overlay {
    position: absolute;
    inset: 0;
    background: rgba(9, 13, 22, 0.88);
    backdrop-filter: blur(5px);
    display: none;
    flex-direction: column;
    justify-content: space-between;
    padding: 16px;
    z-index: 10;
  }
  .shop-overlay.open { display: flex; }
  .shop-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #30363d;
    padding-bottom: 8px;
  }
  .shop-header h3 { margin: 0; font-size: 1.2rem; color: #38bdf8; }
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
  .shop-card h4 { margin: 0; font-size: 0.95rem; color: #f0f6fc; }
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
  .car-name { font-weight: 700; font-size: 0.88rem; }
  .car-stats { font-size: 0.74rem; color: #8b949e; }
  .color-row { display: flex; gap: 8px; flex-wrap: wrap; }
  .swatch {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 2px solid #fff;
    cursor: pointer;
    transition: transform 0.1s ease;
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
  .hint { font-size: 0.82rem; color: #8b949e; }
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
    .stage-box { height: 360px; }
  }
</style>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
</head>
<body>
<div class="shell">
  <div class="hud">
    <div class="stat">
      <span class="label">Dinheiro</span>
      <span id="moneyEl" class="val money">R$ 0</span>
    </div>
    <div class="stat">
      <span class="label">Distância</span>
      <span id="distEl" class="val dist">0 m</span>
    </div>
    <div class="stat">
      <span class="label">Modo / Carro</span>
      <span id="modeEl" class="val mode">Hatch Urbano</span>
    </div>
    <div class="stat">
      <span class="label">Velocidade</span>
      <span id="spdEl" class="val spd">0 km/h</span>
    </div>
  </div>

  <div class="stage-box" id="stage" tabindex="0">
    <div class="shop-badge">🏪 Loja de Carros & Tuning na calçada direita</div>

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
              <span class="car-stats">+Velocidade e +Dinheiro por km</span>
            </div>
            <button id="buyMotorBtn" class="btn btn-green" type="button">R$ 80</button>
          </div>
          <div style="margin-top:4px;">
            <div class="car-stats" style="margin-bottom:6px;">🎨 Pintura (grátis para seu carro):</div>
            <div class="color-row" id="colorSwatches"></div>
          </div>
        </div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.84rem; color:#8b949e;">
        <span>Seu saldo: <strong id="shopMoney" style="color:#3fb950;">R$ 0</strong></span>
        <span>Dirija ou ande a pé até a avenida para ganhar mais!</span>
      </div>
    </div>
  </div>

  <div class="bar">
    <div class="hint">
      <strong>WASD / Setas:</strong> mover • <strong>E:</strong> sair / entrar no carro • <strong>L:</strong> abrir loja
    </div>
    <div style="display:flex; gap:8px;">
      <button id="toggleBtn" class="btn" type="button">Sair do Carro (E)</button>
      <button id="openShopBtn" class="btn btn-amber" type="button">Loja & Tuning (L)</button>
    </div>
  </div>
</div>

<script>
(function () {
  var stage = document.getElementById("stage");
  var moneyEl = document.getElementById("moneyEl");
  var distEl = document.getElementById("distEl");
  var modeEl = document.getElementById("modeEl");
  var spdEl = document.getElementById("spdEl");
  var toggleBtn = document.getElementById("toggleBtn");
  var openShopBtn = document.getElementById("openShopBtn");
  var closeShopBtn = document.getElementById("closeShopBtn");
  var shopOverlay = document.getElementById("shopOverlay");
  var carsListEl = document.getElementById("carsList");
  var colorSwatchesEl = document.getElementById("colorSwatches");
  var buyMotorBtn = document.getElementById("buyMotorBtn");
  var motorLabel = document.getElementById("motorLabel");
  var shopMoney = document.getElementById("shopMoney");

  // Catálogo de carros
  var CAR_CATALOG = [
    { id: "hatch", name: "Hatch Urbano", price: 0, baseSpeed: 24, moneyMult: 1, w: 1.95, h: 0.72, l: 3.8, cabinL: 1.95, color: 0xe63946 },
    { id: "sport", name: "Esportivo GT", price: 320, baseSpeed: 33, moneyMult: 2, w: 2.1, h: 0.58, l: 4.3, cabinL: 1.85, color: 0x0ea5e9 },
    { id: "super", name: "Supercarro V12", price: 750, baseSpeed: 42, moneyMult: 3, w: 2.2, h: 0.5, l: 4.6, cabinL: 1.65, color: 0xfacc15 }
  ];
  var PAINTS = [
    { name: "Vermelho", hex: 0xe63946, css: "#e63946" },
    { name: "Azul", hex: 0x0ea5e9, css: "#0ea5e9" },
    { name: "Amarelo", hex: 0xfacc15, css: "#facc15" },
    { name: "Verde", hex: 0x22c55e, css: "#22c55e" },
    { name: "Roxo", hex: 0xa855f7, css: "#a855f7" },
    { name: "Branco", hex: 0xf8fafc, css: "#f8fafc" }
  ];

  // Cena 3D: fim de tarde bonito na cidade
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x1f3a5f);
  scene.fog = new THREE.Fog(0x284366, 36, 130);

  var width = stage.clientWidth || 820;
  var height = stage.clientHeight || 440;
  var camera = new THREE.PerspectiveCamera(56, width / height, 0.1, 200);
  camera.position.set(0, 6.2, 11.5);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.appendChild(renderer.domElement);

  // Iluminação urbana suave
  scene.add(new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 0.85));
  var sun = new THREE.DirectionalLight(0xffe8c2, 1.0);
  sun.position.set(22, 36, 18);
  sun.castShadow = true;
  sun.shadow.mapSize.width = 1024;
  sun.shadow.mapSize.height = 1024;
  scene.add(sun);

  // Solo urbano e calçadas
  var ground = new THREE.Mesh(
    new THREE.PlaneGeometry(240, 260),
    new THREE.MeshStandardMaterial({ color: 0x273244, roughness: 0.92 })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.06;
  ground.receiveShadow = true;
  scene.add(ground);

  var roadW = 11.0;
  var road = new THREE.Mesh(
    new THREE.PlaneGeometry(roadW, 260),
    new THREE.MeshStandardMaterial({ color: 0x1f242d, roughness: 0.88 })
  );
  road.rotation.x = -Math.PI / 2;
  road.position.y = 0.01;
  road.receiveShadow = true;
  scene.add(road);

  var sidewalkMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.8 });
  var swLeft = new THREE.Mesh(new THREE.BoxGeometry(5.5, 0.16, 260), sidewalkMat);
  swLeft.position.set(-roadW / 2 - 2.75, 0.05, 0);
  swLeft.receiveShadow = true;
  scene.add(swLeft);

  var swRight = swLeft.clone();
  swRight.position.x = roadW / 2 + 2.75;
  scene.add(swRight);

  // Faixas amarelas tracejadas da avenida
  var dashes = [];
  var dashGeo = new THREE.PlaneGeometry(0.24, 3.2);
  var dashMat = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
  for (var i = 0; i < 24; i++) {
    var d = new THREE.Mesh(dashGeo, dashMat);
    d.rotation.x = -Math.PI / 2;
    d.position.set(0, 0.025, -100 + i * 7.5);
    scene.add(d);
    dashes.push(d);
  }

  // Textura de janelas iluminadas para os prédios
  function makeBuildingTexture(baseHex) {
    var c = document.createElement("canvas");
    c.width = 128;
    c.height = 256;
    var g = c.getContext("2d");
    g.fillStyle = baseHex;
    g.fillRect(0, 0, 128, 256);
    for (var y = 14; y < 242; y += 26) {
      for (var x = 14; x < 114; x += 28) {
        g.fillStyle = Math.random() > 0.28 ? "#fef08a" : "#334155";
        g.fillRect(x, y, 16, 16);
      }
    }
    return new THREE.CanvasTexture(c);
  }

  // Prédios e postes da cidade
  var cityProps = [];
  var bColors = ["#334155", "#475569", "#1e3a5f", "#3b2f5c", "#2d4a4e", "#4b3832"];
  for (var b = 0; b < 24; b++) {
    var side = b % 2 === 0 ? -1 : 1;
    var h = 9 + Math.random() * 14;
    var bw = 6 + Math.random() * 3.5;
    var bd = 7 + Math.random() * 3.5;
    var tex = makeBuildingTexture(bColors[Math.floor(Math.random() * bColors.length)]);
    var bldg = new THREE.Mesh(
      new THREE.BoxGeometry(bw, h, bd),
      new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 })
    );
    var bx = side * (roadW / 2 + 10.5 + Math.random() * 3);
    var bz = -115 + (b * 10);
    // Evita colocar prédio em cima da Loja de Carros
    if (side === 1 && Math.abs(bz + 4) < 12) bz -= 18;
    bldg.position.set(bx, h / 2, bz);
    bldg.castShadow = true;
    scene.add(bldg);
    cityProps.push(bldg);
  }

  // Postes de iluminação na calçada
  var poleMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.6 });
  var lampMat = new THREE.MeshBasicMaterial({ color: 0xfff3b0 });
  for (var p = 0; p < 16; p++) {
    var pSide = p % 2 === 0 ? -1 : 1;
    var pg = new THREE.Group();
    var pole = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 4.4, 8), poleMat);
    pole.position.y = 2.2;
    pg.add(pole);
    var bulb = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 10), lampMat);
    bulb.position.y = 4.45;
    pg.add(bulb);
    pg.position.set(pSide * (roadW / 2 + 1.0), 0.1, -96 + p * 12);
    scene.add(pg);
    cityProps.push(pg);
  }

  // Loja de Carros fixa na calçada direita
  var shopGroup = new THREE.Group();
  var showroom = new THREE.Mesh(
    new THREE.BoxGeometry(7.2, 4.0, 9.5),
    new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45 })
  );
  showroom.position.y = 2.0;
  showroom.castShadow = true;
  shopGroup.add(showroom);

  var glassFront = new THREE.Mesh(
    new THREE.PlaneGeometry(0.1, 2.8),
    new THREE.MeshBasicMaterial({ color: 0x38bdf8 })
  );
  glassFront.rotation.y = Math.PI / 2;
  glassFront.position.set(-3.62, 1.5, 0);
  shopGroup.add(glassFront);

  // Letreiro da Loja de Carros
  var signCanvas = document.createElement("canvas");
  signCanvas.width = 256;
  signCanvas.height = 64;
  var sg = signCanvas.getContext("2d");
  sg.fillStyle = "#0284c7";
  sg.fillRect(0, 0, 256, 64);
  sg.fillStyle = "#ffffff";
  sg.font = "bold 24px sans-serif";
  sg.textAlign = "center";
  sg.textBaseline = "middle";
  sg.fillText("LOJA DE CARROS", 128, 33);
  var signMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(6.8, 1.4),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(signCanvas) })
  );
  signMesh.rotation.y = -Math.PI / 2;
  signMesh.position.set(-3.66, 3.4, 0);
  shopGroup.add(signMesh);

  shopGroup.position.set(roadW / 2 + 6.2, 0.1, -6);
  scene.add(shopGroup);

  // Moedas douradas na avenida
  var coins = [];
  var coinGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.16, 16);
  var coinMat = new THREE.MeshStandardMaterial({ color: 0xffd43b, metalness: 0.6, roughness: 0.2 });
  for (var ci = 0; ci < 8; ci++) {
    var cMesh = new THREE.Mesh(coinGeo, coinMat);
    cMesh.rotation.z = Math.PI / 2;
    cMesh.position.set((Math.random() - 0.5) * (roadW - 2.6), 0.75, -18 - ci * 16);
    scene.add(cMesh);
    coins.push(cMesh);
  }

  // Grupo do carro do jogador (reconstruído ao trocar de modelo/cor)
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

  // Personagem 3D (quando sai do carro)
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
  var money = 120;
  var distance = 0;
  var distCashAcc = 0;
  var motorLevel = 1;
  var ownedCars = { hatch: true, sport: false, super: false };
  var currentCarId = "hatch";
  var currentPaint = CAR_CATALOG[0].color;

  var carX = 0;
  var carSpeed = 0;
  var playerX = 0;
  var playerZ = 0;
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

  function nearCar() {
    return Math.hypot(playerX - carX, playerZ) <= 3.8;
  }

  function toggleVehicle() {
    if (shopOpen) return;
    if (inCar) {
      inCar = false;
      carSpeed = 0;
      playerX = carX - 2.1;
      playerZ = 0;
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
      var isEquipped = currentCarId === car.id;
      var row = document.createElement("div");
      row.className = "car-item";
      row.innerHTML =
        '<div class="car-info">' +
          '<span class="car-name">' + car.name + '</span>' +
          '<span class="car-stats">Vel. base ' + car.baseSpeed + ' • Ganho ' + car.moneyMult + 'x</span>' +
        '</div>' +
        '<button class="btn ' + (owned ? (isEquipped ? '' : 'btn-green') : 'btn-amber') + '" type="button" ' +
          (isEquipped ? 'disabled' : (!owned && money < car.price ? 'disabled' : '')) + '>' +
          (isEquipped ? 'Em uso' : (owned ? 'Equipar' : formatBRL(car.price))) +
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
    var cur = getCurrentCar();
    moneyEl.textContent = formatBRL(money);
    distEl.textContent = Math.floor(distance) + " m";
    modeEl.textContent = inCar ? cur.name : "A Pé";
    spdEl.textContent = inCar ? Math.round(Math.abs(carSpeed) * 4.5) + " km/h" : "0 km/h";

    if (inCar) {
      toggleBtn.disabled = false;
      toggleBtn.textContent = "Sair do Carro (E)";
    } else {
      toggleBtn.disabled = !nearCar();
      toggleBtn.textContent = nearCar() ? "Entrar no Carro (E)" : "Chegue perto do Carro";
    }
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
      var accel = 24 + (motorLevel - 1) * 4;
      if (up) carSpeed = Math.min(maxSpd, carSpeed + accel * sec);
      else if (down) carSpeed = Math.max(-9, carSpeed - accel * 1.15 * sec);
      else carSpeed *= Math.pow(0.4, sec);

      var steer = (right ? 1 : 0) - (left ? 1 : 0);
      if (steer !== 0 && Math.abs(carSpeed) > 0.4) {
        carX += steer * 9.0 * sec;
        carX = Math.max(-roadW / 2 + 1.25, Math.min(roadW / 2 - 1.25, carX));
      }
      carGroup.position.set(carX, 0, 0);
      carGroup.rotation.y = -steer * 0.14;

      var moveZ = carSpeed * sec;
      if (moveZ > 0) {
        distance += moveZ;
        distCashAcc += moveZ;
        while (distCashAcc >= 10) {
          distCashAcc -= 10;
          money += 5 * motorLevel * cur.moneyMult;
        }
      }

      for (var d = 0; d < dashes.length; d++) {
        dashes[d].position.z += moveZ;
        if (dashes[d].position.z > 40) dashes[d].position.z -= 180;
        if (dashes[d].position.z < -140) dashes[d].position.z += 180;
      }
      for (var s = 0; s < cityProps.length; s++) {
        cityProps[s].position.z += moveZ;
        if (cityProps[s].position.z > 32) cityProps[s].position.z -= 190;
        if (cityProps[s].position.z < -160) cityProps[s].position.z += 190;
      }
      for (var c = 0; c < coins.length; c++) {
        var coin = coins[c];
        coin.rotation.y += sec * 2.8;
        coin.position.z += moveZ;
        if (Math.hypot(carX - coin.position.x, coin.position.z) < 2.3) {
          money += 15 * cur.moneyMult;
          coin.position.z = -110 - Math.random() * 40;
          coin.position.x = (Math.random() - 0.5) * (roadW - 2.6);
        } else if (coin.position.z > 24) {
          coin.position.z = -110 - Math.random() * 40;
          coin.position.x = (Math.random() - 0.5) * (roadW - 2.6);
        }
      }

      camera.position.x += (carX * 0.55 - camera.position.x) * Math.min(1, sec * 5);
      camera.position.y = 5.6;
      camera.position.z = 10.6;
      camera.lookAt(carX * 0.4, 1.2, -10);
    } else {
      var vx = (right ? 1 : 0) - (left ? 1 : 0);
      var vz = (down ? 1 : 0) - (up ? 1 : 0);
      if (vx !== 0 || vz !== 0) {
        var len = Math.hypot(vx, vz);
        vx /= len;
        vz /= len;
        playerX += vx * 6.5 * sec;
        playerZ += vz * 6.5 * sec;
        playerX = Math.max(-10, Math.min(10, playerX));
        playerZ = Math.max(-14, Math.min(12, playerZ));
        playerGroup.rotation.y = Math.atan2(vx, vz);
      }
      playerGroup.position.set(playerX, 0, playerZ);
      camera.position.x += (playerX * 0.65 - camera.position.x) * Math.min(1, sec * 5);
      camera.position.y = 5.8;
      camera.position.z += ((playerZ + 9.5) - camera.position.z) * Math.min(1, sec * 5);
      camera.lookAt(playerX, 1.0, playerZ - 2);
    }

    updateHUD();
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
  stage.focus();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)
