import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Estrada 3D",
    page_icon="🛣️",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.0rem;
            padding-bottom: 0.6rem;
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
<title>Estrada 3D</title>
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
    max-width: 820px;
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
  .val { font-size: 1.06rem; font-weight: 700; }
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
    background: #87ceeb;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
    outline: none;
  }
  canvas { display: block; width: 100%; height: 100%; }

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
    padding: 8px 14px;
    font-weight: 600;
    font-size: 0.86rem;
    cursor: pointer;
    color: #fff;
    background: #1f6feb;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #30363d; }
  .btn-green { background: #238636; }

  @media (max-width: 640px) {
    .hud { grid-template-columns: repeat(2, 1fr); }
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
      <span class="label">Modo</span>
      <span id="modeEl" class="val mode">No Carro</span>
    </div>
    <div class="stat">
      <span class="label">Velocidade</span>
      <span id="spdEl" class="val spd">0 km/h</span>
    </div>
  </div>

  <div class="stage-box" id="stage" tabindex="0"></div>

  <div class="bar">
    <div class="hint">
      <strong>WASD / Setas:</strong> dirigir ou andar • <strong>E:</strong> sair / entrar no carro
    </div>
    <div style="display: flex; gap: 8px;">
      <button id="toggleBtn" class="btn" type="button">Sair do Carro (E)</button>
      <button id="upgradeBtn" class="btn btn-green" type="button">Motor Nv.1 (R$ 60)</button>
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
  var upgradeBtn = document.getElementById("upgradeBtn");

  // Cena 3D com céu azul claro e neblina de horizonte
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x87ceeb);
  scene.fog = new THREE.Fog(0x87ceeb, 38, 125);

  var width = stage.clientWidth || 800;
  var height = stage.clientHeight || 440;
  var camera = new THREE.PerspectiveCamera(58, width / height, 0.1, 200);
  camera.position.set(0, 6.2, 11.5);

  var renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  stage.appendChild(renderer.domElement);

  // Iluminação solar suave
  var hemi = new THREE.HemisphereLight(0xffffff, 0x3b6e3c, 0.78);
  scene.add(hemi);

  var sun = new THREE.DirectionalLight(0xfff4d6, 0.95);
  sun.position.set(18, 34, 16);
  sun.castShadow = true;
  sun.shadow.mapSize.width = 1024;
  sun.shadow.mapSize.height = 1024;
  sun.shadow.camera.left = -22;
  sun.shadow.camera.right = 22;
  sun.shadow.camera.top = 22;
  sun.shadow.camera.bottom = -22;
  scene.add(sun);

  // Chão de grama infinito (acompanha o carro/jogador)
  var grass = new THREE.Mesh(
    new THREE.PlaneGeometry(240, 260),
    new THREE.MeshStandardMaterial({ color: 0x3c8d40, roughness: 0.95 })
  );
  grass.rotation.x = -Math.PI / 2;
  grass.position.y = -0.05;
  grass.receiveShadow = true;
  scene.add(grass);

  // Estrada de asfalto
  var roadW = 10.5;
  var road = new THREE.Mesh(
    new THREE.PlaneGeometry(roadW, 260),
    new THREE.MeshStandardMaterial({ color: 0x2f353d, roughness: 0.85 })
  );
  road.rotation.x = -Math.PI / 2;
  road.position.y = 0.01;
  road.receiveShadow = true;
  scene.add(road);

  // Faixas brancas laterais
  var lineMat = new THREE.MeshBasicMaterial({ color: 0xf1f5f9 });
  var leftLine = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 260), lineMat);
  leftLine.rotation.x = -Math.PI / 2;
  leftLine.position.set(-roadW / 2 + 0.4, 0.02, 0);
  scene.add(leftLine);

  var rightLine = leftLine.clone();
  rightLine.position.x = roadW / 2 - 0.4;
  scene.add(rightLine);

  // Faixas amarelas tracejadas centrais
  var dashes = [];
  var dashMat = new THREE.MeshBasicMaterial({ color: 0xfacc15 });
  var dashGeo = new THREE.PlaneGeometry(0.24, 3.2);
  for (var i = 0; i < 24; i++) {
    var d = new THREE.Mesh(dashGeo, dashMat);
    d.rotation.x = -Math.PI / 2;
    d.position.set(0, 0.025, -100 + i * 7.5);
    scene.add(d);
    dashes.push(d);
  }

  // Árvores e montanhas nas laterais da estrada
  var scenery = [];
  var trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4423, roughness: 0.9 });
  var leafMat = new THREE.MeshStandardMaterial({ color: 0x22662a, roughness: 0.8 });
  var mtnMat = new THREE.MeshStandardMaterial({ color: 0x5c7c66, roughness: 0.95 });

  function makeTree(x, z) {
    var g = new THREE.Group();
    var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.3, 1.5, 8), trunkMat);
    trunk.position.y = 0.75;
    trunk.castShadow = true;
    g.add(trunk);

    var crown = new THREE.Mesh(new THREE.ConeGeometry(1.45, 3.4, 8), leafMat);
    crown.position.y = 2.8;
    crown.castShadow = true;
    g.add(crown);

    g.position.set(x, 0, z);
    scene.add(g);
    return g;
  }

  function makeMountain(x, z, scale) {
    var m = new THREE.Mesh(new THREE.ConeGeometry(8 * scale, 16 * scale, 6), mtnMat);
    m.position.set(x, 7.5 * scale, z);
    scene.add(m);
    return m;
  }

  for (var t = 0; t < 28; t++) {
    var side = t % 2 === 0 ? -1 : 1;
    var tx = side * (roadW / 2 + 3.2 + Math.random() * 14);
    var tz = -115 + Math.random() * 165;
    scenery.push({ mesh: makeTree(tx, tz), isMtn: false });
  }
  for (var m = 0; m < 10; m++) {
    var mSide = m % 2 === 0 ? -1 : 1;
    var mx = mSide * (28 + Math.random() * 24);
    var mz = -120 + Math.random() * 150;
    scenery.push({ mesh: makeMountain(mx, mz, 0.75 + Math.random() * 0.9), isMtn: true });
  }

  // Moedas douradas na estrada
  var coins = [];
  var coinGeo = new THREE.CylinderGeometry(0.55, 0.55, 0.16, 16);
  var coinMat = new THREE.MeshStandardMaterial({ color: 0xffd43b, metalness: 0.55, roughness: 0.25 });

  function spawnCoin(zPos) {
    var c = new THREE.Mesh(coinGeo, coinMat);
    c.rotation.z = Math.PI / 2;
    var laneX = (Math.random() - 0.5) * (roadW - 2.6);
    c.position.set(laneX, 0.75, zPos);
    c.castShadow = true;
    scene.add(c);
    coins.push(c);
  }
  for (var ci = 0; ci < 8; ci++) {
    spawnCoin(-18 - ci * 16);
  }

  // Carro 3D
  var carGroup = new THREE.Group();
  var bodyMesh = new THREE.Mesh(
    new THREE.BoxGeometry(2.0, 0.75, 4.0),
    new THREE.MeshStandardMaterial({ color: 0xe63946, roughness: 0.35, metalness: 0.2 })
  );
  bodyMesh.position.y = 0.65;
  bodyMesh.castShadow = true;
  carGroup.add(bodyMesh);

  var cabin = new THREE.Mesh(
    new THREE.BoxGeometry(1.7, 0.62, 2.0),
    new THREE.MeshStandardMaterial({ color: 0xbae6fd, roughness: 0.2, metalness: 0.35 })
  );
  cabin.position.set(0, 1.3, 0.15);
  cabin.castShadow = true;
  carGroup.add(cabin);

  var wheelGeo = new THREE.CylinderGeometry(0.36, 0.36, 0.28, 14);
  var wheelMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.9 });
  [[-0.98, 0.36, -1.25], [0.98, 0.36, -1.25], [-0.98, 0.36, 1.25], [0.98, 0.36, 1.25]].forEach(function (pos) {
    var w = new THREE.Mesh(wheelGeo, wheelMat);
    w.rotation.z = Math.PI / 2;
    w.position.set(pos[0], pos[1], pos[2]);
    carGroup.add(w);
  });
  scene.add(carGroup);

  // Personagem 3D (aparece quando sai do carro)
  var playerGroup = new THREE.Group();
  var torso = new THREE.Mesh(
    new THREE.CylinderGeometry(0.28, 0.32, 0.85, 14),
    new THREE.MeshStandardMaterial({ color: 0x0ea5e9, roughness: 0.4 })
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
  var carX = 0;
  var carSpeed = 0; // unidades/seg
  var distance = 0;
  var distCashAcc = 0;
  var money = 0;
  var motorLevel = 1;

  var playerX = 0;
  var playerZ = 0;
  var lastTime = 0;

  function formatBRL(v) {
    return "R$ " + Math.floor(v).toLocaleString("pt-BR");
  }

  function getUpgradeCost() {
    return 60 * motorLevel;
  }

  function nearCar() {
    return Math.hypot(playerX - carX, playerZ - 0) <= 3.6;
  }

  function toggleVehicle() {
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

  function updateHUD() {
    moneyEl.textContent = formatBRL(money);
    distEl.textContent = Math.floor(distance) + " m";
    modeEl.textContent = inCar ? "No Carro" : "A Pé";
    spdEl.textContent = inCar ? Math.round(Math.abs(carSpeed) * 4.5) + " km/h" : "0 km/h";

    if (inCar) {
      toggleBtn.disabled = false;
      toggleBtn.textContent = "Sair do Carro (E)";
    } else {
      toggleBtn.disabled = !nearCar();
      toggleBtn.textContent = nearCar() ? "Entrar no Carro (E)" : "Chegue perto do Carro";
    }

    var cost = getUpgradeCost();
    upgradeBtn.textContent = "Motor Nv." + motorLevel + " (" + formatBRL(cost) + ")";
    upgradeBtn.disabled = money < cost;
  }

  toggleBtn.addEventListener("click", toggleVehicle);
  upgradeBtn.addEventListener("click", function () {
    var cost = getUpgradeCost();
    if (money >= cost) {
      money -= cost;
      motorLevel += 1;
      updateHUD();
    }
  });
  stage.addEventListener("click", function () { stage.focus(); });

  window.addEventListener("keydown", function (e) {
    var k = e.key;
    if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].indexOf(k) !== -1) e.preventDefault();
    keys[k] = true;
    if (k === "e" || k === "E") toggleVehicle();
  });
  window.addEventListener("keyup", function (e) {
    keys[e.key] = false;
  });

  function update(dt) {
    var sec = dt / 1000;
    var up = keys["ArrowUp"] || keys["w"] || keys["W"];
    var down = keys["ArrowDown"] || keys["s"] || keys["S"];
    var left = keys["ArrowLeft"] || keys["a"] || keys["A"];
    var right = keys["ArrowRight"] || keys["d"] || keys["D"];

    if (inCar) {
      var maxSpd = 24 + (motorLevel - 1) * 5;
      var accel = 22 + (motorLevel - 1) * 4;

      if (up) carSpeed = Math.min(maxSpd, carSpeed + accel * sec);
      else if (down) carSpeed = Math.max(-8, carSpeed - accel * 1.15 * sec);
      else carSpeed *= Math.pow(0.4, sec);

      var steer = (right ? 1 : 0) - (left ? 1 : 0);
      if (steer !== 0 && Math.abs(carSpeed) > 0.4) {
        carX += steer * 8.5 * sec;
        carX = Math.max(-roadW / 2 + 1.25, Math.min(roadW / 2 - 1.25, carX));
      }

      carGroup.position.set(carX, 0, 0);
      carGroup.rotation.y = -steer * 0.14;

      // Move o cenário para criar a sensação de viagem pela estrada
      var moveZ = carSpeed * sec;
      if (moveZ > 0) {
        distance += moveZ;
        distCashAcc += moveZ;
        while (distCashAcc >= 10) {
          distCashAcc -= 10;
          money += 5 * motorLevel;
        }
      }

      for (var d = 0; d < dashes.length; d++) {
        dashes[d].position.z += moveZ;
        if (dashes[d].position.z > 40) dashes[d].position.z -= 180;
        if (dashes[d].position.z < -140) dashes[d].position.z += 180;
      }

      for (var s = 0; s < scenery.length; s++) {
        scenery[s].mesh.position.z += moveZ;
        if (scenery[s].mesh.position.z > 32) {
          scenery[s].mesh.position.z -= 160;
        }
      }

      for (var c = 0; c < coins.length; c++) {
        var coin = coins[c];
        coin.rotation.y += sec * 2.8;
        coin.position.z += moveZ;
        if (Math.hypot(carX - coin.position.x, coin.position.z) < 2.2) {
          money += 15 + (motorLevel - 1) * 5;
          coin.position.z = -110 - Math.random() * 40;
          coin.position.x = (Math.random() - 0.5) * (roadW - 2.6);
        } else if (coin.position.z > 24) {
          coin.position.z = -110 - Math.random() * 40;
          coin.position.x = (Math.random() - 0.5) * (roadW - 2.6);
        }
      }

      // Câmera atrás do carro acompanhando a pista
      camera.position.x += (carX * 0.55 - camera.position.x) * Math.min(1, sec * 5);
      camera.position.y = 5.4;
      camera.position.z = 10.2;
      camera.lookAt(carX * 0.4, 1.1, -10);
    } else {
      // Personagem a pé explorando a estrada e as laterais
      var vx = (right ? 1 : 0) - (left ? 1 : 0);
      var vz = (down ? 1 : 0) - (up ? 1 : 0);
      if (vx !== 0 || vz !== 0) {
        var len = Math.hypot(vx, vz);
        vx /= len;
        vz /= len;
        playerX += vx * 6.5 * sec;
        playerZ += vz * 6.5 * sec;
        playerX = Math.max(-14, Math.min(14, playerX));
        playerZ = Math.max(-18, Math.min(14, playerZ));
        playerGroup.rotation.y = Math.atan2(vx, vz);
      }
      playerGroup.position.set(playerX, 0, playerZ);

      // Câmera suave atrás do personagem
      camera.position.x += (playerX * 0.7 - camera.position.x) * Math.min(1, sec * 5);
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

  updateHUD();
  stage.focus();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=620, scrolling=False)
