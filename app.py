import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Carro & Personagem",
    page_icon="🚗",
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

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<title>Carro & Personagem</title>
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
    max-width: 780px;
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
    padding: 10px 14px;
  }
  .stat { display: flex; flex-direction: column; gap: 2px; }
  .label { font-size: 0.74rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.4px; }
  .val { font-size: 1.1rem; font-weight: 700; }
  .money { color: #3fb950; }
  .dist { color: #58a6ff; }
  .mode { color: #ffd43b; }
  .spd { color: #a5d6ff; }

  .stage-box {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 10;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #30363d;
    background: #1b2a1e;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
  }
  canvas { display: block; width: 100%; height: 100%; outline: none; }

  .action-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 10px 14px;
    flex-wrap: wrap;
  }
  .hint { font-size: 0.84rem; color: #8b949e; }
  .btn {
    border: none;
    border-radius: 8px;
    padding: 9px 14px;
    font-weight: 600;
    font-size: 0.88rem;
    cursor: pointer;
    color: #fff;
    background: #1f6feb;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #30363d; }
  .btn-green { background: #238636; }

  @media (max-width: 640px) {
    .hud { grid-template-columns: repeat(2, 1fr); }
  }
</style>
</head>
<body>
<div class="shell">
  <div class="hud">
    <div class="stat">
      <span class="label">Dinheiro</span>
      <span id="moneyVal" class="val money">R$ 0</span>
    </div>
    <div class="stat">
      <span class="label">Distância</span>
      <span id="distVal" class="val dist">0 m</span>
    </div>
    <div class="stat">
      <span class="label">Modo</span>
      <span id="modeVal" class="val mode">No Carro</span>
    </div>
    <div class="stat">
      <span class="label">Velocidade</span>
      <span id="spdVal" class="val spd">0 km/h</span>
    </div>
  </div>

  <div class="stage-box">
    <canvas id="gameCanvas" width="760" height="475" tabindex="0"></canvas>
  </div>

  <div class="action-bar">
    <div class="hint">
      <strong>WASD / Setas:</strong> mover • <strong>E:</strong> sair ou entrar no carro
    </div>
    <div style="display: flex; gap: 8px;">
      <button id="toggleEnterBtn" class="btn" type="button">Sair do Carro (E)</button>
      <button id="upgradeBtn" class="btn btn-green" type="button">Motor +1 (R$ 50)</button>
    </div>
  </div>
</div>

<script>
(function () {
  var canvas = document.getElementById("gameCanvas");
  var ctx = canvas.getContext("2d");
  var W = canvas.width;
  var H = canvas.height;

  var moneyVal = document.getElementById("moneyVal");
  var distVal = document.getElementById("distVal");
  var modeVal = document.getElementById("modeVal");
  var spdVal = document.getElementById("spdVal");
  var toggleEnterBtn = document.getElementById("toggleEnterBtn");
  var upgradeBtn = document.getElementById("upgradeBtn");

  var keys = {};
  var money = 0;
  var distanceMeters = 0;
  var metersForNextCash = 0;
  var motorLevel = 1;
  var inCar = true;

  var car = {
    x: 160,
    y: 235,
    angle: 0,
    speed: 0,
    w: 44,
    h: 24
  };

  var player = {
    x: car.x,
    y: car.y,
    angle: 0,
    speed: 2.7,
    r: 10
  };

  // Obstáculos / blocos no mapa (o personagem pode passar por espaços estreitos, o carro não atravessa)
  var blocks = [
    { x: 260, y: 95, w: 90, h: 55, label: "Praça" },
    { x: 450, y: 120, w: 120, h: 65, label: "Loja" },
    { x: 310, y: 295, w: 110, h: 60, label: "Oficina" },
    { x: 520, y: 280, w: 95, h: 70, label: "Quiosque" }
  ];

  var coins = [];
  function spawnCoin() {
    var margin = 45;
    var x = margin + Math.random() * (W - margin * 2);
    var y = margin + Math.random() * (H - margin * 2);
    coins.push({ x: x, y: y, value: 15 + (motorLevel - 1) * 5, pulse: Math.random() * 6.28 });
  }
  for (var c = 0; c < 6; c++) spawnCoin();

  function formatBRL(v) {
    return "R$ " + Math.floor(v).toLocaleString("pt-BR");
  }

  function getUpgradeCost() {
    return 50 * motorLevel;
  }

  function canEnterCar() {
    var d = Math.hypot(player.x - car.x, player.y - car.y);
    return d <= 42;
  }

  function toggleVehicle() {
    if (inCar) {
      // Sai ao lado esquerdo ou superior do carro
      var exitX = car.x - Math.sin(car.angle) * 28;
      var exitY = car.y + Math.cos(car.angle) * 28;
      player.x = Math.max(16, Math.min(W - 16, exitX));
      player.y = Math.max(16, Math.min(H - 16, exitY));
      inCar = false;
    } else if (canEnterCar()) {
      inCar = true;
      player.x = car.x;
      player.y = car.y;
    }
    updateUI();
  }

  function updateUI() {
    moneyVal.textContent = formatBRL(money);
    distVal.textContent = Math.floor(distanceMeters) + " m";
    modeVal.textContent = inCar ? "No Carro" : "A Pé";

    var displaySpeed = inCar ? Math.abs(car.speed) * 26 : ((keys["ArrowUp"] || keys["w"] || keys["W"] || keys["ArrowDown"] || keys["s"] || keys["S"] || keys["ArrowLeft"] || keys["a"] || keys["A"] || keys["ArrowRight"] || keys["d"] || keys["D"]) ? 6 : 0);
    spdVal.textContent = Math.round(displaySpeed) + " km/h";

    if (inCar) {
      toggleEnterBtn.disabled = false;
      toggleEnterBtn.textContent = "Sair do Carro (E)";
    } else {
      toggleEnterBtn.disabled = !canEnterCar();
      toggleEnterBtn.textContent = canEnterCar() ? "Entrar no Carro (E)" : "Aproxime-se do Carro";
    }

    var cost = getUpgradeCost();
    upgradeBtn.textContent = "Motor +" + motorLevel + " (" + formatBRL(cost) + ")";
    upgradeBtn.disabled = money < cost;
  }

  upgradeBtn.addEventListener("click", function () {
    var cost = getUpgradeCost();
    if (money >= cost) {
      money -= cost;
      motorLevel += 1;
      updateUI();
    }
  });

  toggleEnterBtn.addEventListener("click", toggleVehicle);
  canvas.addEventListener("click", function () { canvas.focus(); });

  window.addEventListener("keydown", function (e) {
    var k = e.key;
    if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " "].indexOf(k) !== -1) {
      e.preventDefault();
    }
    keys[k] = true;
    if (k === "e" || k === "E") {
      toggleVehicle();
    }
  });

  window.addEventListener("keyup", function (e) {
    keys[e.key] = false;
  });

  function hitRect(cx, cy, r, rect) {
    var closestX = Math.max(rect.x, Math.min(cx, rect.x + rect.w));
    var closestY = Math.max(rect.y, Math.min(cy, rect.y + rect.h));
    var dx = cx - closestX;
    var dy = cy - closestY;
    return (dx * dx + dy * dy) < (r * r);
  }

  function addDistanceAndCash(pxMoved) {
    var meters = pxMoved * 0.12;
    if (meters <= 0) return;
    distanceMeters += meters;
    metersForNextCash += meters;

    // A cada 10 metros percorridos, ganha dinheiro proporcional ao nível do motor
    while (metersForNextCash >= 10) {
      metersForNextCash -= 10;
      money += 5 * motorLevel;
    }
  }

  function update() {
    var up = keys["ArrowUp"] || keys["w"] || keys["W"];
    var down = keys["ArrowDown"] || keys["s"] || keys["S"];
    var left = keys["ArrowLeft"] || keys["a"] || keys["A"];
    var right = keys["ArrowRight"] || keys["d"] || keys["D"];

    if (inCar) {
      var accel = 0.22 + (motorLevel - 1) * 0.04;
      var maxSpd = 5.2 + (motorLevel - 1) * 0.7;

      if (up) car.speed = Math.min(maxSpd, car.speed + accel);
      else if (down) car.speed = Math.max(-maxSpd * 0.55, car.speed - accel * 0.9);
      else car.speed *= 0.96;

      if (Math.abs(car.speed) > 0.15) {
        var turnRate = 0.045 * (car.speed >= 0 ? 1 : -1);
        if (left) car.angle -= turnRate;
        if (right) car.angle += turnRate;
      }

      var prevX = car.x;
      var prevY = car.y;
      var nextX = car.x + Math.cos(car.angle) * car.speed;
      var nextY = car.y + Math.sin(car.angle) * car.speed;

      nextX = Math.max(28, Math.min(W - 28, nextX));
      nextY = Math.max(24, Math.min(H - 24, nextY));

      var blocked = false;
      for (var i = 0; i < blocks.length; i++) {
        if (hitRect(nextX, nextY, 18, blocks[i])) {
          blocked = true;
          break;
        }
      }

      if (!blocked) {
        car.x = nextX;
        car.y = nextY;
        addDistanceAndCash(Math.hypot(car.x - prevX, car.y - prevY));
      } else {
        car.speed *= -0.25;
      }

      player.x = car.x;
      player.y = car.y;
      player.angle = car.angle;
    } else {
      var vx = (right ? 1 : 0) - (left ? 1 : 0);
      var vy = (down ? 1 : 0) - (up ? 1 : 0);
      if (vx !== 0 || vy !== 0) {
        var len = Math.hypot(vx, vy);
        vx /= len;
        vy /= len;
        var pPrevX = player.x;
        var pPrevY = player.y;
        var pNextX = Math.max(14, Math.min(W - 14, player.x + vx * player.speed));
        var pNextY = Math.max(14, Math.min(H - 14, player.y + vy * player.speed));

        var pBlocked = false;
        for (var j = 0; j < blocks.length; j++) {
          if (hitRect(pNextX, pNextY, player.r, blocks[j])) {
            pBlocked = true;
            break;
          }
        }
        if (!pBlocked) {
          player.x = pNextX;
          player.y = pNextY;
          player.angle = Math.atan2(vy, vx);
          addDistanceAndCash(Math.hypot(player.x - pPrevX, player.y - pPrevY) * 0.45);
        }
      }
    }

    // Coleta de moedas
    var actorX = inCar ? car.x : player.x;
    var actorY = inCar ? car.y : player.y;
    for (var m = coins.length - 1; m >= 0; m--) {
      coins[m].pulse += 0.08;
      if (Math.hypot(actorX - coins[m].x, actorY - coins[m].y) <= 24) {
        money += coins[m].value;
        coins.splice(m, 1);
        spawnCoin();
      }
    }

    updateUI();
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);

    // Piso e pista circular
    ctx.fillStyle = "#1d2b22";
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = "#334155";
    ctx.lineWidth = 46;
    ctx.beginPath();
    ctx.roundRect(45, 45, W - 90, H - 90, 75);
    ctx.stroke();

    ctx.strokeStyle = "#94a3b8";
    ctx.lineWidth = 2;
    ctx.setLineDash([12, 12]);
    ctx.beginPath();
    ctx.roundRect(45, 45, W - 90, H - 90, 75);
    ctx.stroke();
    ctx.setLineDash([]);

    // Blocos / áreas
    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i];
      ctx.fillStyle = "#161b22";
      ctx.fillRect(b.x, b.y, b.w, b.h);
      ctx.strokeStyle = "#475569";
      ctx.lineWidth = 2;
      ctx.strokeRect(b.x, b.y, b.w, b.h);

      ctx.fillStyle = "#cbd5e1";
      ctx.font = "bold 12px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(b.label, b.x + b.w / 2, b.y + b.h / 2 + 4);
    }

    // Moedas
    for (var m = 0; m < coins.length; m++) {
      var cn = coins[m];
      var r = 8 + Math.sin(cn.pulse) * 1.4;
      ctx.fillStyle = "#ffd43b";
      ctx.beginPath();
      ctx.arc(cn.x, cn.y, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#b45309";
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // Carro
    ctx.save();
    ctx.translate(car.x, car.y);
    ctx.rotate(car.angle);
    ctx.fillStyle = "#ef4444";
    ctx.beginPath();
    ctx.roundRect(-car.w / 2, -car.h / 2, car.w, car.h, 6);
    ctx.fill();

    // Para-brisa
    ctx.fillStyle = "#bae6fd";
    ctx.fillRect(2, -car.h / 2 + 4, 11, car.h - 8);
    ctx.restore();

    // Personagem (quando está fora do carro)
    if (!inCar) {
      ctx.save();
      ctx.translate(player.x, player.y);
      ctx.rotate(player.angle);
      ctx.fillStyle = "#38bdf8";
      ctx.beginPath();
      ctx.arc(0, 0, player.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#0f172a";
      ctx.lineWidth = 2;
      ctx.stroke();

      // Direção do rosto
      ctx.fillStyle = "#fef08a";
      ctx.beginPath();
      ctx.arc(6, 0, 3.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  function loop() {
    update();
    draw();
    requestAnimationFrame(loop);
  }

  canvas.focus();
  updateUI();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=670, scrolling=False)
