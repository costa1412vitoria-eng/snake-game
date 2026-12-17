import io
import math
import random
import streamlit as st
from PIL import Image

try:
    from direct.showbase.ShowBase import ShowBase
    from panda3d.core import (
        AmbientLight,
        CardMaker,
        DirectionalLight,
        FrameBufferProperties,
        GraphicsOutput,
        GraphicsPipeSelection,
        LineSegs,
        NodePath,
        PNMImage,
        TextNode,
        Vec3,
        Vec4,
        WindowProperties,
        loadPrcFileData,
    )
    PANDA3D_AVAILABLE = True
except ImportError:
    PANDA3D_AVAILABLE = False

st.set_page_config(
    page_title="Jogo da Cobrinha 3D - Panda3D",
    page_icon="🐍",
    layout="centered",
)

GRID_COUNT = 20
INITIAL_SPEED = 4.5       # Células por segundo no início
SPEED_INCREMENT = 0.35    # Aumento de velocidade por fruta
MAX_SPEED = 14.0


def new_fruit(snake):
    occupied = {(x, y) for x, y in snake}
    free_cells = [
        (x, y)
        for x in range(GRID_COUNT)
        for y in range(GRID_COUNT)
        if (x, y) not in occupied
    ]
    return random.choice(free_cells) if free_cells else (0, 0)


def init_state():
    snake = [(6, 10), (5, 10), (4, 10)]
    st.session_state.snake = snake
    st.session_state.direction = (1, 0)
    st.session_state.fruit = new_fruit(snake)
    st.session_state.score = 0
    st.session_state.speed = INITIAL_SPEED
    st.session_state.game_over = False
    st.session_state.reason = ""


def step_game():
    if st.session_state.game_over:
        return

    dx, dy = st.session_state.direction
    hx, hy = st.session_state.snake[0]
    nx, ny = hx + dx, hy + dy

    # Colisão com as bordas marcadas
    if nx < 0 or nx >= GRID_COUNT or ny < 0 or ny >= GRID_COUNT:
        st.session_state.game_over = True
        st.session_state.reason = "Você encostou na borda!"
        return

    # Colisão com o próprio corpo
    if (nx, ny) in st.session_state.snake:
        st.session_state.game_over = True
        st.session_state.reason = "A cobrinha colidiu com o próprio corpo!"
        return

    st.session_state.snake.insert(0, (nx, ny))

    if (nx, ny) == st.session_state.fruit:
        st.session_state.score += 1
        st.session_state.speed = min(MAX_SPEED, st.session_state.speed + SPEED_INCREMENT)
        st.session_state.fruit = new_fruit(st.session_state.snake)
    else:
        st.session_state.snake.pop()


def grid_to_world(gx, gy, z=0.4):
    # Centraliza a grade 20x20 em torno de (0, 0)
    offset = GRID_COUNT / 2.0 - 0.5
    return Vec3(gx - offset, -(gy - offset), z)


def render_panda3d_frame(snake, fruit):
    """Renderiza uma cena 3D com Panda3D e retorna uma imagem PIL."""
    if not PANDA3D_AVAILABLE:
        return None

    loadPrcFileData("", "window-type offscreen")
    loadPrcFileData("", "audio-library-name null")

    base = None
    try:
        base = ShowBase(windowType="offscreen")
        base.setBackgroundColor(0.06, 0.07, 0.09, 1.0)

        # Iluminação 3D
        ambient = AmbientLight("ambient")
        ambient.setColor(Vec4(0.65, 0.65, 0.65, 1))
        base.render.setLight(base.render.attachNewNode(ambient))

        sun = DirectionalLight("sun")
        sun.setColor(Vec4(0.85, 0.85, 0.8, 1))
        sun_np = base.render.attachNewNode(sun)
        sun_np.setHpr(35, -55, 0)
        base.render.setLight(sun_np)

        # Câmera aérea inclinada sobre a arena
        base.cam.setPos(0, -14.5, 22.0)
        base.cam.lookAt(0, -0.8, 0)

        # Fundo em xadrez de verdes usando geometria de cartão
        cm = CardMaker("tile")
        cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        half = GRID_COUNT / 2.0 - 0.5
        for row in range(GRID_COUNT):
            for col in range(GRID_COUNT):
                tile = base.render.attachNewNode(cm.generate())
                tile.setP(-90)
                tile.setPos(col - half, -(row - half), 0)
                if (row + col) % 2 == 0:
                    tile.setColor(0.67, 0.84, 0.32, 1)  # verde claro
                else:
                    tile.setColor(0.63, 0.82, 0.29, 1)  # verde médio

        # Bordas marcadas ao redor da arena
        border_segs = LineSegs()
        border_segs.setThickness(5.0)
        border_segs.setColor(0.34, 0.54, 0.20, 1)
        b = GRID_COUNT / 2.0
        border_segs.moveTo(-b, -b, 0.05)
        border_segs.drawTo(b, -b, 0.05)
        border_segs.drawTo(b, b, 0.05)
        border_segs.drawTo(-b, b, 0.05)
        border_segs.drawTo(-b, -b, 0.05)
        base.render.attachNewNode(border_segs.create())

        # Carrega esfera primitiva do Panda3D para cobrinha azul e fruta destacada
        sphere_model = base.loader.loadModel("models/misc/sphere")

        # Fruta 3D destacada
        fx, fy = fruit
        fruit_np = sphere_model.copyTo(base.render)
        fruit_np.setPos(grid_to_world(fx, fy, 0.45))
        fruit_np.setScale(0.46)
        fruit_np.setColor(0.95, 0.22, 0.25, 1)

        # Cobrinha azul 3D
        for idx, (sx, sy) in enumerate(snake):
            seg_np = sphere_model.copyTo(base.render)
            seg_np.setPos(grid_to_world(sx, sy, 0.42))
            if idx == 0:
                seg_np.setScale(0.48)
                seg_np.setColor(0.08, 0.39, 0.75, 1)  # azul escuro na cabeça
            else:
                seg_np.setScale(0.41)
                seg_np.setColor(0.13, 0.59, 0.95, 1)  # azul vibrante no corpo

        base.graphicsEngine.renderFrame()

        pnm = PNMImage()
        ok = base.win.getScreenshot(pnm)
        if not ok:
            return None

        buf = io.StringIO()
        pnm.write(buf, "png")
        return Image.open(io.BytesIO(buf.getvalue().encode("latin1")))
    except Exception:
        return None
    finally:
        if base is not None:
            try:
                base.destroy()
            except Exception:
                pass


if "snake" not in st.session_state:
    init_state()

st.title("🐍 Jogo da Cobrinha 3D (Panda3D)")

col1, col2, col3 = st.columns(3)
col1.metric("Placar", st.session_state.score)
col2.metric("Velocidade", f"{st.session_state.speed / INITIAL_SPEED:.1f}x")
col3.metric("Segmentos", len(st.session_state.snake))

if st.session_state.game_over:
    st.error(f"**Fim de Jogo** — {st.session_state.reason}")
    st.write(f"**Placar final:** {st.session_state.score}")
    if st.button("Reiniciar", type="primary"):
        init_state()
        st.rerun()
else:
    # Controles direcionais para avançar passo a passo na grade
    _, up_col, _ = st.columns([1, 1, 1])
    with up_col:
        if st.button("⬆️ Cima", use_container_width=True):
            if st.session_state.direction != (0, 1):
                st.session_state.direction = (0, -1)
            step_game()
            st.rerun()

    left_col, step_col, right_col = st.columns([1, 1, 1])
    with left_col:
        if st.button("⬅️ Esquerda", use_container_width=True):
            if st.session_state.direction != (1, 0):
                st.session_state.direction = (-1, 0)
            step_game()
            st.rerun()
    with step_col:
        if st.button("▶️ Avançar", use_container_width=True):
            step_game()
            st.rerun()
    with right_col:
        if st.button("➡️ Direita", use_container_width=True):
            if st.session_state.direction != (-1, 0):
                st.session_state.direction = (1, 0)
            step_game()
            st.rerun()

    _, down_col, _ = st.columns([1, 1, 1])
    with down_col:
        if st.button("⬇️ Baixo", use_container_width=True):
            if st.session_state.direction != (0, -1):
                st.session_state.direction = (0, 1)
            step_game()
            st.rerun()

frame = render_panda3d_frame(st.session_state.snake, st.session_state.fruit)
if frame is not None:
    st.image(frame, caption="Renderizado com Panda3D", use_container_width=True)
else:
    st.warning(
        "O **Panda3D** não conseguiu abrir um contexto gráfico neste ambiente (comum em containers sem GPU/display). "
        "Para rodar o Panda3D localmente, instale `panda3d` e `pillow` e execute `streamlit run app.py`."
    )
