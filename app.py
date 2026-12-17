import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Shopping Tycoon 3D",
    page_icon="🏬",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.1rem;
            padding-bottom: 0.8rem;
        }
        #MainMenu, footer {
            visibility: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>Shopping Tycoon 3D</title>
<style>
  * { box-sizing: border-box; user-select: none; }
  body {
    margin: 0;
    padding: 10px;
    background: #0e1117;
    color: #f0f6fc;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .shell {
    width: 100%;
    max-width: 820px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .hud {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 10px 12px;
  }
  .stat { display: flex; flex-direction: column; gap: 2px; }
  .stat-label { font-size: 0.74rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.4px; }
  .stat-val { font-size: 1.08rem; font-weight: 700; }
  .cash { color: #3fb950; }
  .clients { color: #58a6ff; }
  .ticket { color: #a5d6ff; }
  .demand { color: #ffd43b; }

  .stage-box {
    position: relative;
    width: 100%;
    height: 430px;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #30363d;
    background: #101820;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
    outline: none;
  }
  canvas { display: block; width: 100%; height: 100%; }

  .hint-bar {
    position: absolute;
    left: 12px;
    bottom: 10px;
    background: rgba(13, 17, 23, 0.78);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 0.78rem;
    color: #c9d1d9;
    pointer-events: none;
  }

  .dpad {
    position: absolute;
    right: 12px;
    bottom: 10px;
    display: grid;
    grid-template-columns: repeat(3, 36px);
    grid-template-rows: repeat(2, 34px);
    gap: 4px;
    z-index: 5;
  }
  .dpad button {
    border: 1px solid #30363d;
    border-radius: 7px;
    background: rgba(22, 27, 34, 0.88);
    color: #f0f6fc;
    font-weight: 700;
    cursor: pointer;
  }
  .dpad button:active { background: #1f6feb; }

  .controls {
    display: grid;
    grid-template-columns: 1fr 1.65fr;
    gap: 10px;
  }
  @media (max-width: 700px) {
    .hud { grid-template-columns: repeat(2, 1fr); }
    .controls { grid-template-columns: 1fr; }
    .stage-box { height: 360px; }
  }

  .panel {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 12px;
  }
  .panel-title {
    margin: 0 0 10px 0;
    font-size: 0.94rem;
    font-weight: 700;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .ticket-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 8px;
  }
  .btn {
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
    font-size: 0.86rem;
    cursor: pointer;
    color: #fff;
    background: #238636;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #30363d; }
  .btn-blue { background: #1f6feb; }
  .btn-reset { background: #da3633; padding: 6px 11px; font-size: 0.78rem; }
  .note { font-size: 0.8rem; color: #8b949e; line-height: 1.35; }

  .upg-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  @media (max-width: 520px) { .upg-grid { grid-template-columns: 1fr; } }
  .upg-card {
    background: #0d1117;
    border: 1px solid #2b313a;
    border-radius: 10px;
    padding: 9px 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 6px;
  }
  .upg-top { display: flex; justify-content: space-between; font-size: 0.85rem; font-weight: 700; }
  .upg-lvl { color: #58a6ff; font-size: 0.78rem; }
  .upg-desc { font-size: 0.75rem; color: #8b949e; }
  .upg-bottom { display: flex; justify-content: space-between; align-items: center; }
  .upg-cost { font-size: 0.84rem; font-weight: 700; color: #3fb950; }
</style>
<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
</head>
<body>
<div class="shell">
  <div class="hud">
    <div class="stat">
      <span class="stat-label">Caixa</span>
      <span id="cash" class="stat-val cash">R$ 250</span>
    </div>
    <div class="stat">
      <span class="stat-label">Clientes</span>
      <span id="clientsCount" class="stat-val clients">0 / 25</span>
    </div>
    <div class="stat">
      <span class="stat-label">Entrada</span>
      <span id="ticketDisplay" class="stat-val ticket">R$ 15</span>
    </div>
    <div class="stat">
      <span class="stat-label">Fluxo</span>
      <span id="demandDisplay" class="stat-val demand">Bom</span>
    </div>
  </div>

  <div class="stage-box" id="stage" tabindex="0">
    <div class="hint-bar">Use <strong>WASD</strong> ou <strong>Setas</strong> para andar pelo shopping com seu personagem.</div>
    <div class="dpad" aria-label="Controles de movimento">
      <div></div>
      <button id="btnUp" type="button">▲</button>
      <div></div>
      <button id="btnLeft" type="button">◀</button>
      <button id="btnDown" type="button">▼</button>
      <button id="btnRight" type="button">▶</button>
    </div>
  </div>

  <div class="controls">
    <div class="panel">
      <div class="panel-title">
        <span>🎟️ Valor da Entrada</span>
        <button id="resetBtn" class="btn btn-reset" type="button">Reiniciar</button>
      </div>
      <div class="ticket-row">
        <button id="decTicket" class="btn btn-blue" type="button">- R$ 5</button>
        <strong id="ticketBig" style="font-size: 1.18rem;">R$ 15</strong>
        <button id="incTicket" class="btn btn-blue" type="button">+ R$ 5</button>
      </div>
      <div id="ticketNote" class="note">Preço equilibrado: bom fluxo de visitantes e receita na entrada.</div>
    </div>

    <div class="panel">
      <div class="panel-title"><span>🏗️ Melhorias do Shopping</span></div>
      <div class="upg-grid" id="upgradesGrid"></div>
    </div>
  </div>
</div>

<script>
(function () {
  var stage = document.getElementById("stage");
  var cashEl = document.getElementById("cash");
  var clientsCountEl = document.getElementById("clientsCount");
  var ticketDisplayEl = document.getElementById("ticketDisplay");
  var ticketBigEl = document.getElementById("ticketBig");
  var demandDisplayEl = document.getElementById("demandDisplay");
  var ticketNoteEl = document.getElementById("ticketNote");
  var upgradesGrid = document.getElementById("upgradesGrid");
  var resetBtn = document.getElementById("resetBtn");
  var decTicketBtn = document.getElementById("decTicket");
  var incTicketBtn = document.getElementById("incTicket");

  var FLOOR_W = 24;
  var FLOOR_D = 16;
  var HALF_W = FLOOR_W / 2;
  var HALF_D = FLOOR_D / 2;

  var UPGRADES = [
    { id: "marketing", name: "Marketing", desc: "Aumenta a chegada de clientes.", base: 80, mult: 1.55 },
    { id: "capacity", name: "Portaria & Espaço", desc: "+10 vagas de clientes no shopping.", base: 110, mult: 1.65 },
    { id: "stores", name: "Lojas & Praça", desc: "Aumenta a renda extra nas lojas.", base: 130, mult: 1.6 },
    { id: "comfort", name: "Conforto VIP", desc: "Público aceita entradas maiores.", base: 150, mult: 1.7 }
  ];

  // Cena 3D com Three.js
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0f1722);

  var camera = new THREE.PerspectiveCamera(45, (stage.clientWidth || 800) / (stage.clientHeight || 430), 0.1, 120);
  camera.position.set(0, 14, 15);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(stage.clientWidth || 800, stage.clientHeight || 430);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.appendChild(renderer.domElement);

  // Luzes
  scene.add(new THREE.AmbientLight(0xffffff, 0.72));
  var dirLight = new THREE.DirectionalLight(0xfff7e6, 0.95);
  dirLight.position.set(10, 22, 12);
  dirLight.castShadow = true;
  dirLight.shadow.mapSize.width = 1024;
  dirLight.shadow.mapSize.height = 1024;
  dirLight.shadow.camera.left = -16;
  dirLight.shadow.camera.right = 16;
  dirLight.shadow.camera.top = 14;
  dirLight.shadow.camera.bottom = -14;
  scene.add(dirLight);

  // Piso do shopping em placas claras
  var floorGroup = new THREE.Group();
  var tileGeo = new THREE.BoxGeometry(2, 0.2, 2);
  var tileA = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.45, metalness: 0.05 });
  var tileB = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.45, metalness: 0.05 });

  for (var z = 0; z < FLOOR_D / 2; z++) {
    for (var x = 0; x < FLOOR_W / 2; x++) {
      var m = new THREE.Mesh(tileGeo, (x + z) % 2 === 0 ? tileA : tileB);
      m.position.set(x * 2 - HALF_W + 1, -0.1, z * 2 - HALF_D + 1);
      m.receiveShadow = true;
      floorGroup.add(m);
    }
  }
  scene.add(floorGroup);

  // Paredes perimetrais do shopping
  var wallMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.7 });
  var backWall = new THREE.Mesh(new THREE.BoxGeometry(FLOOR_W + 0.8, 2.4, 0.6), wallMat);
  backWall.position.set(0, 1.1, -HALF_D - 0.3);
  backWall.castShadow = true;
  backWall.receiveShadow = true;
  scene.add(backWall);

  var leftWall = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.4, FLOOR_D + 0.8), wallMat);
  leftWall.position.set(-HALF_W - 0.3, 1.1, 0);
  leftWall.castShadow = true;
  scene.add(leftWall);

  var rightWall = leftWall.clone();
  rightWall.position.x = HALF_W + 0.3;
  scene.add(rightWall);

  // Portaria na frente
  var gateArch = new THREE.Mesh(
    new THREE.BoxGeometry(4.4, 1.8, 0.5),
    new THREE.MeshStandardMaterial({ color: 0x1d4ed8, roughness: 0.4 })
  );
  gateArch.position.set(0, 0.9, HALF_D + 0.2);
  gateArch.castShadow = true;
  scene.add(gateArch);

  // Lojas 3D na parte de trás do shopping
  var shopDefs = [
    { name: "MODA", color: 0x16a34a, x: -7.5 },
    { name: "TECH", color: 0x2563eb, x: -2.5 },
    { name: "JOGOS", color: 0x9333ea, x: 2.5 },
    { name: "CAFÉ", color: 0xd97706, x: 7.5 }
  ];
  var shopSigns = [];

  function makeSignTexture(title, active) {
    var c = document.createElement("canvas");
    c.width = 256;
    c.height = 64;
    var g = c.getContext("2d");
    g.fillStyle = active ? "#0f172a" : "#1e293b";
    g.fillRect(0, 0, 256, 64);
    g.strokeStyle = active ? "#38bdf8" : "#64748b";
    g.lineWidth = 4;
    g.strokeRect(2, 2, 252, 60);
    g.fillStyle = active ? "#f8fafc" : "#94a3b8";
    g.font = "bold 24px sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText(active ? title : title + " (FECHADA)", 128, 33);
    return new THREE.CanvasTexture(c);
  }

  for (var s = 0; s < shopDefs.length; s++) {
    var sd = shopDefs[s];
    var shopGroup = new THREE.Group();
    var box = new THREE.Mesh(
      new THREE.BoxGeometry(4.2, 2.2, 2.6),
      new THREE.MeshStandardMaterial({ color: sd.color, roughness: 0.5 })
    );
    box.position.set(0, 1.1, 0);
    box.castShadow = true;
    box.receiveShadow = true;
    shopGroup.add(box);

    var signMat = new THREE.MeshBasicMaterial({ map: makeSignTexture(sd.name, s < 2) });
    var signMesh = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 0.95), signMat);
    signMesh.position.set(0, 2.65, 0.2);
    shopGroup.add(signMesh);
    shopSigns.push({ mesh: signMesh, def: sd, index: s });

    shopGroup.position.set(sd.x, 0, -HALF_D + 1.6);
    scene.add(shopGroup);
  }

  // Personagem controlado pelo jogador (em 3D)
  var playerGroup = new THREE.Group();
  var torso = new THREE.Mesh(
    new THREE.CylinderGeometry(0.34, 0.4, 0.95, 16),
    new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.35 })
  );
  torso.position.y = 0.72;
  torso.castShadow = true;
  playerGroup.add(torso);

  var head = new THREE.Mesh(
    new THREE.SphereGeometry(0.34, 18, 18),
    new THREE.MeshStandardMaterial({ color: 0xfde68a, roughness: 0.4 })
  );
  head.position.y = 1.48;
  head.castShadow = true;
  playerGroup.add(head);

  // Indicador de direção na frente do personagem
  var nose = new THREE.Mesh(
    new THREE.BoxGeometry(0.16, 0.14, 0.24),
    new THREE.MeshStandardMaterial({ color: 0x0284c7 })
  );
  nose.position.set(0, 1.45, 0.36);
  playerGroup.add(nose);

  scene.add(playerGroup);

  // Estado do jogo
  var state = {};
  var playerState = { x: 0, z: 3.5, yaw: 0 };
  var npcs = [];
  var spawnTimer = 0;
  var lastTime = 0;
  var keys = { up: false, down: false, left: false, right: false };

  function formatBRL(v) {
    return "R$ " + Math.floor(v).toLocaleString("pt-BR");
  }

  function getCapacity() {
    return 25 + (state.levels.capacity - 1) * 10;
  }

  function getMaxComfortableTicket() {
    return 25 + (state.levels.comfort - 1) * 15;
  }

  function getStoreBonus() {
    return (state.levels.stores - 1) * 3;
  }

  function getSpawnInterval() {
    var base = Math.max(400, 1450 - (state.levels.marketing - 1) * 160);
    var ratio = state.ticket / getMaxComfortableTicket();
    if (ratio > 1.35) return 999999;
    if (ratio > 1.0) return base * 2.1;
    if (ratio <= 0.65) return base * 0.72;
    return base;
  }

  function getDemandText() {
    var ratio = state.ticket / getMaxComfortableTicket();
    if (ratio > 1.35) return "Muito Alto";
    if (ratio > 1.0) return "Baixo";
    if (ratio <= 0.65) return "Explosivo";
    return "Bom";
  }

  function getUpgradeCost(u) {
    return Math.round(u.base * Math.pow(u.mult, state.levels[u.id] - 1));
  }

  function refreshShopSigns() {
    var activeCount = state.levels.stores + 1;
    for (var i = 0; i < shopSigns.length; i++) {
      var item = shopSigns[i];
      var isOpen = item.index < activeCount;
      item.mesh.material.map = makeSignTexture(item.def.name, isOpen);
      item.mesh.material.needsUpdate = true;
    }
  }

  function updateHUD() {
    cashEl.textContent = formatBRL(state.cash);
    clientsCountEl.textContent = npcs.length + " / " + getCapacity();
    ticketDisplayEl.textContent = formatBRL(state.ticket);
    ticketBigEl.textContent = formatBRL(state.ticket);
    demandDisplayEl.textContent = getDemandText();

    var maxT = getMaxComfortableTicket();
    if (state.ticket > maxT * 1.35) {
      ticketNoteEl.textContent = "Entrada alta demais para o nível atual: poucos clientes entram.";
    } else if (state.ticket > maxT) {
      ticketNoteEl.textContent = "Entrada acima do ideal: renda alta por visita, mas fluxo menor.";
    } else if (state.ticket <= maxT * 0.65) {
      ticketNoteEl.textContent = "Entrada promocional: atrai muitos visitantes para o shopping.";
    } else {
      ticketNoteEl.textContent = "Preço equilibrado: bom fluxo de visitantes e receita na entrada.";
    }

    decTicketBtn.disabled = state.ticket <= 5;
    incTicketBtn.disabled = state.ticket >= 200;

    for (var i = 0; i < UPGRADES.length; i++) {
      var u = UPGRADES[i];
      var cost = getUpgradeCost(u);
      var btn = document.getElementById("upgb_" + u.id);
      var lvl = document.getElementById("upgl_" + u.id);
      var cst = document.getElementById("upgc_" + u.id);
      if (btn && lvl && cst) {
        lvl.textContent = "Nv. " + state.levels[u.id];
        cst.textContent = formatBRL(cost);
        btn.disabled = state.cash < cost;
      }
    }
    refreshShopSigns();
  }

  function renderUpgrades() {
    upgradesGrid.innerHTML = "";
    for (var i = 0; i < UPGRADES.length; i++) {
      var u = UPGRADES[i];
      var cost = getUpgradeCost(u);
      var card = document.createElement("div");
      card.className = "upg-card";
      card.innerHTML =
        '<div>' +
          '<div class="upg-top"><span>' + u.name + '</span><span id="upgl_' + u.id + '" class="upg-lvl">Nv. ' + state.levels[u.id] + '</span></div>' +
          '<div class="upg-desc">' + u.desc + '</div>' +
        '</div>' +
        '<div class="upg-bottom">' +
          '<span id="upgc_' + u.id + '" class="upg-cost">' + formatBRL(cost) + '</span>' +
          '<button id="upgb_' + u.id + '" class="btn" type="button">Melhorar</button>' +
        '</div>';
      upgradesGrid.appendChild(card);

      (function (item) {
        document.getElementById("upgb_" + item.id).addEventListener("click", function () {
          var c = getUpgradeCost(item);
          if (state.cash >= c) {
            state.cash -= c;
            state.levels[item.id] += 1;
            updateHUD();
          }
        });
      })(u);
    }
  }

  function clearNPCs() {
    for (var i = 0; i < npcs.length; i++) {
      scene.remove(npcs[i].mesh);
    }
    npcs = [];
  }

  function resetGame() {
    clearNPCs();
    state = {
      cash: 250,
      ticket: 15,
      levels: { marketing: 1, capacity: 1, stores: 1, comfort: 1 }
    };
    playerState = { x: 0, z: 3.5, yaw: 0 };
    spawnTimer = 300;
    lastTime = 0;
    renderUpgrades();
    updateHUD();
    stage.focus();
  }

  function spawnNPC() {
    if (npcs.length >= getCapacity()) return;
    state.cash += state.ticket;

    var colors = [0xf87171, 0x4ade80, 0xfbbf24, 0xc084fc, 0xf472b6, 0x2dd4bf];
    var mat = new THREE.MeshStandardMaterial({
      color: colors[Math.floor(Math.random() * colors.length)],
      roughness: 0.45
    });
    var mesh = new THREE.Mesh(new THREE.CapsuleGeometry ? new THREE.CapsuleGeometry(0.28, 0.55, 6, 12) : new THREE.CylinderGeometry(0.3, 0.32, 1.05, 14), mat);
    mesh.position.set(0, 0.55, HALF_D - 0.8);
    mesh.castShadow = true;
    scene.add(mesh);

    npcs.push({
      mesh: mesh,
      x: 0,
      z: HALF_D - 0.8,
      tx: (Math.random() - 0.5) * (FLOOR_W - 4),
      tz: -HALF_D + 3.6 + Math.random() * (FLOOR_D - 5.5),
      stay: 3000 + Math.random() * 3500,
      shopTimer: 1500,
      leaving: false
    });
    updateHUD();
  }

  window.addEventListener("keydown", function (e) {
    var k = e.key;
    if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].indexOf(k) !== -1) {
      e.preventDefault();
    }
    if (k === "ArrowUp" || k === "w" || k === "W") keys.up = true;
    if (k === "ArrowDown" || k === "s" || k === "S") keys.down = true;
    if (k === "ArrowLeft" || k === "a" || k === "A") keys.left = true;
    if (k === "ArrowRight" || k === "d" || k === "D") keys.right = true;
  });

  window.addEventListener("keyup", function (e) {
    var k = e.key;
    if (k === "ArrowUp" || k === "w" || k === "W") keys.up = false;
    if (k === "ArrowDown" || k === "s" || k === "S") keys.down = false;
    if (k === "ArrowLeft" || k === "a" || k === "A") keys.left = false;
    if (k === "ArrowRight" || k === "d" || k === "D") keys.right = false;
  });

  function bindHoldButton(btnId, prop) {
    var el = document.getElementById(btnId);
    el.addEventListener("mousedown", function () { keys[prop] = true; });
    el.addEventListener("mouseup", function () { keys[prop] = false; });
    el.addEventListener("mouseleave", function () { keys[prop] = false; });
    el.addEventListener("touchstart", function (e) { e.preventDefault(); keys[prop] = true; }, { passive: false });
    el.addEventListener("touchend", function (e) { e.preventDefault(); keys[prop] = false; }, { passive: false });
  }
  bindHoldButton("btnUp", "up");
  bindHoldButton("btnDown", "down");
  bindHoldButton("btnLeft", "left");
  bindHoldButton("btnRight", "right");

  decTicketBtn.addEventListener("click", function () {
    state.ticket = Math.max(5, state.ticket - 5);
    updateHUD();
  });
  incTicketBtn.addEventListener("click", function () {
    state.ticket = Math.min(200, state.ticket + 5);
    updateHUD();
  });
  resetBtn.addEventListener("click", resetGame);
  stage.addEventListener("click", function () { stage.focus(); });

  function update(dt) {
    var sec = dt / 1000;

    // Movimento do personagem 3D
    var vx = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
    var vz = (keys.down ? 1 : 0) - (keys.up ? 1 : 0);
    var speed = 6.8;

    if (vx !== 0 || vz !== 0) {
      var len = Math.hypot(vx, vz);
      vx /= len;
      vz /= len;
      playerState.x += vx * speed * sec;
      playerState.z += vz * speed * sec;

      // Limites dentro do shopping (evitando colidir com as lojas traseiras)
      playerState.x = Math.max(-HALF_W + 0.8, Math.min(HALF_W - 0.8, playerState.x));
      playerState.z = Math.max(-HALF_D + 3.3, Math.min(HALF_D - 0.8, playerState.z));
      playerState.yaw = Math.atan2(vx, vz);
    }

    playerGroup.position.set(playerState.x, 0, playerState.z);
    playerGroup.rotation.y = playerState.yaw;

    // Câmera segue o personagem suavemente
    var desiredCamX = playerState.x * 0.55;
    var desiredCamZ = playerState.z * 0.55 + 12.5;
    camera.position.x += (desiredCamX - camera.position.x) * Math.min(1, sec * 5);
    camera.position.z += (desiredCamZ - camera.position.z) * Math.min(1, sec * 5);
    camera.position.y = 12.2;
    camera.lookAt(playerState.x * 0.45, 0.6, playerState.z * 0.45 - 1.5);

    // Chegada de visitantes
    spawnTimer += dt;
    if (spawnTimer >= getSpawnInterval()) {
      spawnTimer = 0;
      spawnNPC();
    }

    for (var i = npcs.length - 1; i >= 0; i--) {
      var npc = npcs[i];
      var dx = npc.tx - npc.x;
      var dz = npc.tz - npc.z;
      var dist = Math.hypot(dx, dz);
      var npcSpeed = 3.2 * sec;

      if (dist > 0.12) {
        npc.x += (dx / dist) * Math.min(dist, npcSpeed);
        npc.z += (dz / dist) * Math.min(dist, npcSpeed);
      } else if (!npc.leaving) {
        npc.stay -= dt;
        var bonus = getStoreBonus();
        if (bonus > 0) {
          npc.shopTimer -= dt;
          if (npc.shopTimer <= 0) {
            npc.shopTimer = 2000;
            state.cash += bonus;
            updateHUD();
          }
        }
        if (npc.stay <= 0) {
          npc.leaving = true;
          npc.tx = 0;
          npc.tz = HALF_D + 1.2;
        }
      } else if (npc.z >= HALF_D + 0.8) {
        scene.remove(npc.mesh);
        npcs.splice(i, 1);
        updateHUD();
      }
      npc.mesh.position.set(npc.x, 0.55, npc.z);
    }
  }

  function loop(now) {
    requestAnimationFrame(loop);
    if (!lastTime) lastTime = now;
    var dt = Math.min(50, now - lastTime);
    lastTime = now;
    update(dt);
    renderer.render(scene, camera);
  }

  resetGame();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=760, scrolling=False)
