import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Shopping Tycoon",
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
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Shopping Tycoon</title>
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
  .app-shell {
    width: 100%;
    max-width: 780px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .top-hud {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 10px 12px;
  }
  .stat {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .stat-label {
    font-size: 0.75rem;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }
  .stat-val {
    font-size: 1.1rem;
    font-weight: 700;
  }
  .cash { color: #3fb950; }
  .clients { color: #58a6ff; }
  .income { color: #ffd43b; }
  .ticket { color: #a5d6ff; }

  .canvas-box {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 9;
    border-radius: 12px;
    overflow: hidden;
    border: 2px solid #30363d;
    background: #111827;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45);
  }
  canvas {
    display: block;
    width: 100%;
    height: 100%;
  }

  .controls-grid {
    display: grid;
    grid-template-columns: 1fr 1.6fr;
    gap: 10px;
  }
  @media (max-width: 680px) {
    .top-hud { grid-template-columns: repeat(2, 1fr); }
    .controls-grid { grid-template-columns: 1fr; }
  }

  .panel {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 12px;
  }
  .panel-title {
    margin: 0 0 10px 0;
    font-size: 0.95rem;
    font-weight: 700;
    color: #e6edf3;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .ticket-box {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .ticket-actions {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .btn {
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
    font-size: 0.88rem;
    cursor: pointer;
    color: #fff;
    background: #238636;
    transition: filter 0.15s ease, transform 0.1s ease;
  }
  .btn:hover:not(:disabled) { filter: brightness(1.12); }
  .btn:active:not(:disabled) { transform: scale(0.97); }
  .btn:disabled {
    opacity: 0.45;
    cursor: not-allowed;
    background: #30363d;
  }
  .btn-secondary {
    background: #1f6feb;
  }
  .btn-reset {
    background: #da3633;
    padding: 6px 12px;
    font-size: 0.8rem;
  }
  .subnote {
    font-size: 0.8rem;
    color: #8b949e;
    line-height: 1.35;
  }

  .upgrades-list {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  @media (max-width: 520px) {
    .upgrades-list { grid-template-columns: 1fr; }
  }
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
  .upg-head {
    display: flex;
    justify-content: space-between;
    font-size: 0.85rem;
    font-weight: 700;
  }
  .upg-lvl {
    color: #58a6ff;
    font-size: 0.78rem;
  }
  .upg-desc {
    font-size: 0.76rem;
    color: #8b949e;
  }
  .upg-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 2px;
  }
  .upg-cost {
    font-size: 0.84rem;
    font-weight: 700;
    color: #3fb950;
  }
</style>
</head>
<body>
<div class="app-shell">
  <div class="top-hud">
    <div class="stat">
      <span class="stat-label">Caixa</span>
      <span id="cash" class="stat-val cash">R$ 250</span>
    </div>
    <div class="stat">
      <span class="stat-label">Clientes no Shopping</span>
      <span id="clientsCount" class="stat-val clients">0 / 25</span>
    </div>
    <div class="stat">
      <span class="stat-label">Entrada Atual</span>
      <span id="ticketDisplay" class="stat-val ticket">R$ 15</span>
    </div>
    <div class="stat">
      <span class="stat-label">Fluxo / Receita</span>
      <span id="demandDisplay" class="stat-val income">Alta</span>
    </div>
  </div>

  <div class="canvas-box">
    <canvas id="mallCanvas" width="760" height="428"></canvas>
  </div>

  <div class="controls-grid">
    <div class="panel ticket-box">
      <div class="panel-title">
        <span>🎟️ Valor da Entrada</span>
        <button id="resetBtn" class="btn btn-reset" type="button">Reiniciar</button>
      </div>
      <div class="ticket-actions">
        <button id="decTicket" class="btn btn-secondary" type="button">- R$ 5</button>
        <strong id="ticketBig" style="font-size: 1.2rem;">R$ 15</strong>
        <button id="incTicket" class="btn btn-secondary" type="button">+ R$ 5</button>
      </div>
      <div id="ticketFeedback" class="subnote">
        Preço equilibrado: clientes entram com facilidade e pagam boa entrada.
      </div>
    </div>

    <div class="panel">
      <div class="panel-title">
        <span>🏗️ Melhorias do Shopping</span>
      </div>
      <div class="upgrades-list" id="upgradesContainer"></div>
    </div>
  </div>
</div>

<script>
(function () {
  var canvas = document.getElementById("mallCanvas");
  var ctx = canvas.getContext("2d");
  var W = canvas.width;
  var H = canvas.height;

  var cashEl = document.getElementById("cash");
  var clientsCountEl = document.getElementById("clientsCount");
  var ticketDisplayEl = document.getElementById("ticketDisplay");
  var ticketBigEl = document.getElementById("ticketBig");
  var demandDisplayEl = document.getElementById("demandDisplay");
  var ticketFeedbackEl = document.getElementById("ticketFeedback");
  var upgradesContainer = document.getElementById("upgradesContainer");
  var resetBtn = document.getElementById("resetBtn");
  var decTicketBtn = document.getElementById("decTicket");
  var incTicketBtn = document.getElementById("incTicket");

  var UPGRADE_DEFS = [
    {
      id: "marketing",
      name: "Marketing",
      desc: "Aumenta a chegada de novos clientes.",
      baseCost: 80,
      mult: 1.55
    },
    {
      id: "capacity",
      name: "Portaria & Espaço",
      desc: "+10 vagas de clientes no shopping.",
      baseCost: 110,
      mult: 1.65
    },
    {
      id: "stores",
      name: "Lojas & Praça",
      desc: "Clientes geram mais renda extra por visita.",
      baseCost: 130,
      mult: 1.6
    },
    {
      id: "comfort",
      name: "Conforto VIP",
      desc: "Público aceita pagar entradas maiores.",
      baseCost: 150,
      mult: 1.7
    }
  ];

  var state = {};
  var visitors = [];
  var floatTexts = [];
  var spawnTimer = 0;
  var lastTime = 0;

  function formatBRL(val) {
    return "R$ " + Math.floor(val).toLocaleString("pt-BR");
  }

  function getMaxCapacity() {
    return 25 + (state.levels.capacity - 1) * 10;
  }

  function getMaxComfortableTicket() {
    return 25 + (state.levels.comfort - 1) * 15;
  }

  function getStoreBonusPerClient() {
    return (state.levels.stores - 1) * 3;
  }

  function getSpawnIntervalMs() {
    var baseInterval = Math.max(380, 1450 - (state.levels.marketing - 1) * 160);
    var maxTicket = getMaxComfortableTicket();
    var ratio = state.ticket / maxTicket;

    if (ratio > 1.35) return 999999; // Caro demais para o nível atual
    if (ratio > 1.0) return baseInterval * 2.2;
    if (ratio < 0.5) return baseInterval * 0.72;
    return baseInterval;
  }

  function getDemandLabel() {
    var maxTicket = getMaxComfortableTicket();
    var ratio = state.ticket / maxTicket;
    if (ratio > 1.35) return "Muito Alto";
    if (ratio > 1.0) return "Baixo";
    if (ratio <= 0.65) return "Explosivo";
    return "Bom";
  }

  function getUpgradeCost(def) {
    var lvl = state.levels[def.id];
    return Math.round(def.baseCost * Math.pow(def.mult, lvl - 1));
  }

  function resetState() {
    state = {
      cash: 250,
      ticket: 15,
      levels: {
        marketing: 1,
        capacity: 1,
        stores: 1,
        comfort: 1
      }
    };
    visitors = [];
    floatTexts = [];
    spawnTimer = 300;
    lastTime = 0;
    renderUpgrades();
    updateHUD();
  }

  function updateHUD() {
    cashEl.textContent = formatBRL(state.cash);
    clientsCountEl.textContent = visitors.length + " / " + getMaxCapacity();
    ticketDisplayEl.textContent = formatBRL(state.ticket);
    ticketBigEl.textContent = formatBRL(state.ticket);
    demandDisplayEl.textContent = getDemandLabel();

    var maxTicket = getMaxComfortableTicket();
    if (state.ticket > maxTicket * 1.35) {
      ticketFeedbackEl.textContent = "Entrada alta demais para o nível atual: poucos clientes entram. Melhore Conforto VIP ou reduza o preço.";
    } else if (state.ticket > maxTicket) {
      ticketFeedbackEl.textContent = "Entrada acima do ideal: cada cliente paga mais, mas o fluxo diminui.";
    } else if (state.ticket <= maxTicket * 0.65) {
      ticketFeedbackEl.textContent = "Entrada promocional: atrai muitos clientes! Ideal para encher o shopping e girar lojas.";
    } else {
      ticketFeedbackEl.textContent = "Preço equilibrado: bom fluxo de clientes e boa receita na entrada.";
    }

    decTicketBtn.disabled = state.ticket <= 5;
    incTicketBtn.disabled = state.ticket >= 200;

    for (var i = 0; i < UPGRADE_DEFS.length; i++) {
      var def = UPGRADE_DEFS[i];
      var cost = getUpgradeCost(def);
      var btn = document.getElementById("btn_" + def.id);
      var lvlEl = document.getElementById("lvl_" + def.id);
      var costEl = document.getElementById("cost_" + def.id);
      if (btn && lvlEl && costEl) {
        lvlEl.textContent = "Nv. " + state.levels[def.id];
        costEl.textContent = formatBRL(cost);
        btn.disabled = state.cash < cost;
      }
    }
  }

  function renderUpgrades() {
    upgradesContainer.innerHTML = "";
    for (var i = 0; i < UPGRADE_DEFS.length; i++) {
      var def = UPGRADE_DEFS[i];
      var cost = getUpgradeCost(def);
      var card = document.createElement("div");
      card.className = "upg-card";
      card.innerHTML =
        '<div>' +
          '<div class="upg-head"><span>' + def.name + '</span><span id="lvl_' + def.id + '" class="upg-lvl">Nv. ' + state.levels[def.id] + '</span></div>' +
          '<div class="upg-desc">' + def.desc + '</div>' +
        '</div>' +
        '<div class="upg-footer">' +
          '<span id="cost_' + def.id + '" class="upg-cost">' + formatBRL(cost) + '</span>' +
          '<button id="btn_' + def.id + '" class="btn" type="button">Melhorar</button>' +
        '</div>';
      upgradesContainer.appendChild(card);

      (function (upgradeDef) {
        document.getElementById("btn_" + upgradeDef.id).addEventListener("click", function () {
          var currentCost = getUpgradeCost(upgradeDef);
          if (state.cash >= currentCost) {
            state.cash -= currentCost;
            state.levels[upgradeDef.id] += 1;
            updateHUD();
          }
        });
      })(def);
    }
  }

  decTicketBtn.addEventListener("click", function () {
    state.ticket = Math.max(5, state.ticket - 5);
    updateHUD();
  });

  incTicketBtn.addEventListener("click", function () {
    state.ticket = Math.min(200, state.ticket + 5);
    updateHUD();
  });

  resetBtn.addEventListener("click", resetState);

  function spawnVisitor() {
    var cap = getMaxCapacity();
    if (visitors.length >= cap) return;

    // Cobra a entrada no momento em que o cliente entra
    state.cash += state.ticket;
    var entranceX = W / 2;
    var entranceY = H - 36;

    floatTexts.push({
      x: entranceX,
      y: entranceY - 12,
      text: "+" + formatBRL(state.ticket),
      life: 950,
      color: "#3fb950"
    });

    var targetX = 95 + Math.random() * (W - 190);
    var targetY = 125 + Math.random() * (H - 190);
    var colors = ["#ff7b72", "#79c0ff", "#ffa657", "#d2a8ff", "#7ee787", "#f778ba"];

    visitors.push({
      x: entranceX,
      y: entranceY,
      tx: targetX,
      ty: targetY,
      color: colors[Math.floor(Math.random() * colors.length)],
      stayTimer: 3200 + Math.random() * 3500,
      shopTimer: 1200,
      leaving: false
    });

    updateHUD();
  }

  function update(dt) {
    spawnTimer += dt;
    var interval = getSpawnIntervalMs();
    if (spawnTimer >= interval) {
      spawnTimer = 0;
      spawnVisitor();
    }

    for (var i = visitors.length - 1; i >= 0; i--) {
      var v = visitors[i];
      var dx = v.tx - v.x;
      var dy = v.ty - v.y;
      var dist = Math.hypot(dx, dy);
      var speed = 0.085 * dt;

      if (dist > 2) {
        v.x += (dx / dist) * Math.min(dist, speed);
        v.y += (dy / dist) * Math.min(dist, speed);
      } else if (!v.leaving) {
        v.stayTimer -= dt;
        var storeBonus = getStoreBonusPerClient();
        if (storeBonus > 0) {
          v.shopTimer -= dt;
          if (v.shopTimer <= 0) {
            v.shopTimer = 1800;
            state.cash += storeBonus;
            floatTexts.push({
              x: v.x,
              y: v.y - 10,
              text: "+" + formatBRL(storeBonus),
              life: 800,
              color: "#ffd43b"
            });
            updateHUD();
          }
        }
        if (v.stayTimer <= 0) {
          v.leaving = true;
          v.tx = W / 2;
          v.ty = H + 16;
        }
      } else if (v.y >= H + 10) {
        visitors.splice(i, 1);
        updateHUD();
      }
    }

    for (var f = floatTexts.length - 1; f >= 0; f--) {
      floatTexts[f].y -= 0.025 * dt;
      floatTexts[f].life -= dt;
      if (floatTexts[f].life <= 0) {
        floatTexts.splice(f, 1);
      }
    }
  }

  function drawMall() {
    ctx.clearRect(0, 0, W, H);

    // Piso do shopping
    ctx.fillStyle = "#1c2536";
    ctx.fillRect(0, 0, W, H);

    // Corredor central
    ctx.fillStyle = "#253147";
    ctx.fillRect(60, 95, W - 120, H - 140);

    // Lojas no topo
    var shopCount = 4;
    var shopW = (W - 140) / shopCount;
    var shopColors = ["#238636", "#1f6feb", "#8957e5", "#9e6a03"];
    var shopNames = ["Moda", "Tech", "Jogos", "Café"];

    for (var s = 0; s < shopCount; s++) {
      var sx = 70 + s * shopW;
      var sy = 20;
      var activeShop = s < state.levels.stores + 1;
      ctx.fillStyle = activeShop ? "#161b22" : "#11151c";
      ctx.fillRect(sx + 4, sy, shopW - 8, 66);
      ctx.strokeStyle = activeShop ? shopColors[s % shopColors.length] : "#30363d";
      ctx.lineWidth = 2;
      ctx.strokeRect(sx + 4, sy, shopW - 8, 66);

      ctx.fillStyle = activeShop ? "#f0f6fc" : "#6e7681";
      ctx.font = "bold 13px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(
        activeShop ? shopNames[s] + " (Nv." + state.levels.stores + ")" : shopNames[s] + " (Bloqueada)",
        sx + shopW / 2,
        sy + 36
      );
    }

    // Portaria na parte inferior
    var gateW = 130;
    var gateX = W / 2 - gateW / 2;
    ctx.fillStyle = "#161b22";
    ctx.fillRect(gateX, H - 44, gateW, 44);
    ctx.strokeStyle = "#58a6ff";
    ctx.lineWidth = 2;
    ctx.strokeRect(gateX, H - 44, gateW, 44);

    ctx.fillStyle = "#a5d6ff";
    ctx.font = "bold 12px sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("PORTARIA • " + formatBRL(state.ticket), W / 2, H - 18);

    // Clientes
    for (var i = 0; i < visitors.length; i++) {
      var v = visitors[i];
      ctx.fillStyle = v.color;
      ctx.beginPath();
      ctx.arc(v.x, v.y, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#0d1117";
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // Valores flutuantes (+R$)
    for (var f = 0; f < floatTexts.length; f++) {
      var ft = floatTexts[f];
      ctx.globalAlpha = Math.max(0, Math.min(1, ft.life / 950));
      ctx.fillStyle = ft.color;
      ctx.font = "bold 13px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(ft.text, ft.x, ft.y);
    }
    ctx.globalAlpha = 1;
  }

  function loop(now) {
    if (!lastTime) lastTime = now;
    var dt = Math.min(60, now - lastTime);
    lastTime = now;
    update(dt);
    drawMall();
    requestAnimationFrame(loop);
  }

  resetState();
  requestAnimationFrame(loop);
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=760, scrolling=False)
