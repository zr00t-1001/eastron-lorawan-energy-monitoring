# -*- coding: utf-8 -*-
"""Genera images/architecture-diagram.png.

Uso:
    pip install pillow
    python tools/generar-diagrama.py

El diagrama se dibuja a doble resolución y se reduce con LANCZOS, así que los
bordes y el texto quedan suavizados. Toda la geometría está en coordenadas
lógicas de un lienzo de 1440x840: para mover un bloque basta con tocar CX, R1,
R2, BW o BH. El script avisa por consola si algún texto se sale de su caja o si
los chips inferiores desbordan el ancho.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os, sys

S = 2                      # supersampling
W, H = 1440, 840           # lienzo lógico

BG        = "#0D1117"
DOT       = "#151A22"
EDGE      = "#20262E"
BOX_BG    = "#151B23"
BOX_BR    = "#2A3340"
TITLE     = "#E6EDF3"
SUB       = "#8B949E"
FAINT     = "#6E7681"
AMBER     = "#E8B339"
BLUE      = "#58A6FF"
VIOLET    = "#C89BFF"
CHIP_BG   = "#12171F"

# Consolas (Windows) primero; si no está, cualquier monoespaciada equivalente.
FUENTES = {
    "regular": ["C:/Windows/Fonts/consola.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                "/System/Library/Fonts/Menlo.ttc"],
    "bold":    ["C:/Windows/Fonts/consolab.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
                "/System/Library/Fonts/Menlo.ttc"],
}

def f(peso, size):
    for ruta in FUENTES[peso]:
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, size * S)
    sys.exit("No se ha encontrado ninguna fuente monoespaciada; añade una ruta a FUENTES.")

F_H1    = f("bold", 29)
F_SUBT  = f("regular", 15)
F_TAG   = f("bold", 11)
F_BOXT  = f("bold", 23)
F_BOXS  = f("regular", 14)
F_ARROW = f("regular", 12)
F_LANE  = f("regular", 14)
F_CHIP  = f("regular", 13)
F_LEG   = f("regular", 13)
F_SECT  = f("bold", 12)

img = Image.new("RGB", (W * S, H * S), BG)
d = ImageDraw.Draw(img)

def sc(v):
    return v * S

def tw(text, font):
    return d.textlength(text, font=font) / S

def text(x, y, s, font, fill, anchor="la"):
    d.text((sc(x), sc(y)), s, font=font, fill=fill, anchor=anchor)

def rrect(x, y, w, h, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([sc(x), sc(y), sc(x + w), sc(y + h)], radius=sc(r),
                        fill=fill, outline=outline, width=max(1, int(sc(width))))

def line(pts, fill, width=2, dash=None):
    p = [(sc(a), sc(b)) for a, b in pts]
    if dash is None:
        d.line(p, fill=fill, width=max(1, int(sc(width))), joint="curve")
        return
    on, off = sc(dash[0]), sc(dash[1])
    for i in range(len(p) - 1):
        (x0, y0), (x1, y1) = p[i], p[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg == 0:
            continue
        ux, uy = (x1 - x0) / seg, (y1 - y0) / seg
        t = 0.0
        while t < seg:
            t2 = min(t + on, seg)
            d.line([(x0 + ux * t, y0 + uy * t), (x0 + ux * t2, y0 + uy * t2)],
                   fill=fill, width=max(1, int(sc(width))))
            t += on + off

def head(x, y, direction, fill, size=10):
    s = sc(size)
    x, y = sc(x), sc(y)
    dx, dy = {"r": (1, 0), "l": (-1, 0), "d": (0, 1), "u": (0, -1)}[direction]
    px, py = -dy, dx
    d.polygon([(x, y),
               (x - dx * s * 1.7 + px * s * 0.8, y - dy * s * 1.7 + py * s * 0.8),
               (x - dx * s * 1.7 - px * s * 0.8, y - dy * s * 1.7 - py * s * 0.8)],
              fill=fill)

# ---- fondo: retícula de puntos + marco + barra de acento ------------------
for gx in range(0, W, 40):
    for gy in range(0, H, 40):
        d.ellipse([sc(gx) - S, sc(gy) - S, sc(gx) + S, sc(gy) + S], fill=DOT)
d.rectangle([0, 0, sc(W) - 1, sc(H) - 1], outline=EDGE, width=S)
d.rectangle([0, 0, sc(5), sc(H)], fill=AMBER)

# ---- cabecera --------------------------------------------------------------
text(60, 40, "Arquitectura del sistema", F_H1, TITLE)
text(60, 82, "Telemetría eléctrica de extremo a extremo · Eastron SDM630MCT-LoRaWAN",
     F_SUBT, SUB)
text(W - 60, 46, "monitorización energética · LoRaWAN", F_SUBT, FAINT, anchor="ra")
text(W - 60, 70, "EU868 · TTN v3 · Modbus RTU", F_SUBT, FAINT, anchor="ra")

# ---- geometría -------------------------------------------------------------
BW, BH = 380, 150
CX = [60, 530, 1000]              # x de columna
CC = [x + BW / 2 for x in CX]     # centro de columna
R1, R2 = 230, 470                 # y de fila

boxes = [
    # (columna, fila, etiqueta, color de acento, título, línea 1, línea 2)
    (0, R1, "CAMPO",          AMBER,  "Eastron SDM630MCT",
     "Contador trifásico · medida en cuadro", "Módulo LoRaWAN integrado (Modbus)"),
    (1, R1, "CAMPO",          AMBER,  "Gateway LoRaWAN",
     "Banda EU868 · 868 MHz", "Reenvío de paquetes hacia TTN"),
    (2, R1, "RED",            AMBER,  "The Things Network",
     "Servidor de red LoRaWAN (v3)", "Payload formatter: IEEE-754 BE"),
    (2, R2, "PROCESADO",      BLUE,   "Node-RED",
     "Recibe el webhook HTTP de TTN", "Valida tipos y convierte a float"),
    (1, R2, "ALMACENAMIENTO", BLUE,   "InfluxDB",
     "Base de datos de series temporales", "Un campo numérico por parámetro"),
    (0, R2, "VISUALIZACIÓN",  BLUE,   "Grafana",
     "Cuadros de mando en tiempo real", "Consultas sobre InfluxDB"),
]

for col, y, tag, accent, title, s1, s2 in boxes:
    x = CX[col]
    rrect(x, y, BW, BH, 12, fill=BOX_BG, outline=BOX_BR, width=1.5)
    rrect(x, y, 4, BH, 2, fill=accent)                      # barra de acento
    tagw = tw(tag, F_TAG) + 18
    rrect(x + 22, y + 20, tagw, 21, 5, fill=CHIP_BG, outline=BOX_BR, width=1)
    text(x + 22 + tagw / 2, y + 30, tag, F_TAG, accent, anchor="mm")
    text(x + 22, y + 56, title, F_BOXT, TITLE)
    text(x + 22, y + 94, s1, F_BOXS, SUB)
    text(x + 22, y + 116, s2, F_BOXS, SUB)
    if tw(title, F_BOXT) > BW - 44 or max(tw(s1, F_BOXS), tw(s2, F_BOXS)) > BW - 44:
        print("AVISO: texto desbordado en", title)

# ---- flechas de flujo (uplink / datos) -------------------------------------
def gap_label(cx, y, l1, l2):
    text(cx, y, l1, F_ARROW, FAINT, anchor="ma")
    text(cx, y + 15, l2, F_ARROW, FAINT, anchor="ma")

# fila 1: izquierda -> derecha
for a, b, l1, l2 in ((0, 1, "uplink", "LoRaWAN"), (1, 2, "paquetes", "IP")):
    x0, x1 = CX[a] + BW, CX[b]
    ymid = R1 + BH / 2
    line([(x0 + 6, ymid), (x1 - 12, ymid)], AMBER, 2)
    head(x1 - 4, ymid, "r", AMBER)
    gap_label((x0 + x1) / 2, ymid + 14, l1, l2)

# TTN -> Node-RED (bajada por la derecha)
line([(CC[2], R1 + BH + 6), (CC[2], R2 - 12)], AMBER, 2)
head(CC[2], R2 - 4, "d", AMBER)
text(CC[2] - 30, R1 + BH + 18, "webhook HTTP · JSON", F_LANE, SUB, anchor="ra")
text(CC[2] - 30, R1 + BH + 40, "túnel ngrok en desarrollo", F_LANE, FAINT, anchor="ra")

# fila 2: derecha -> izquierda
for a, b, l1, l2 in ((2, 1, "escritura", "de puntos"), (1, 0, "series", "temporales")):
    x0, x1 = CX[a], CX[b] + BW
    ymid = R2 + BH / 2
    line([(x0 - 6, ymid), (x1 + 12, ymid)], AMBER, 2)
    head(x1 + 4, ymid, "l", AMBER)
    gap_label((x0 + x1) / 2, ymid + 14, l1, l2)

# ---- downlink de configuración (por encima de la fila 1) -------------------
LANE = 170
line([(CC[2], R1 - 6), (CC[2], LANE), (CC[0], LANE), (CC[0], R1 - 14)], VIOLET, 2, dash=(9, 7))
head(CC[0], R1 - 6, "d", VIOLET)
lbl = "downlinks de configuración (vía gateway) · Modbus RTU + CRC16 little-endian"
lw = tw(lbl, F_LANE)
mid = (CC[0] + CC[2]) / 2
d.rectangle([sc(mid - lw / 2 - 10), sc(LANE - 9), sc(mid + lw / 2 + 10), sc(LANE + 9)], fill=BG)
text(mid, LANE, lbl, F_LANE, VIOLET, anchor="mm")

# ---- banda inferior: parámetros --------------------------------------------
text(60, 676, "PARÁMETROS PUBLICADOS", F_SECT, FAINT)
text(W - 60, 676, "lote de 8 medidas · 1 envío cada 5 min", F_SECT, FAINT, anchor="ra")
chips = ["I L1", "I L2", "I L3", "I total", "U L1-L2", "U L3-L1",
         "Energía activa (kWh)", "Energía reactiva (kvarh)"]
cx = 60
for c in chips:
    w = tw(c, F_CHIP) + 26
    rrect(cx, 702, w, 32, 8, fill=CHIP_BG, outline=BOX_BR, width=1)
    text(cx + w / 2, 718, c, F_CHIP, "#C9D1D9", anchor="mm")
    cx += w + 10
if cx > W - 60:
    print("AVISO: los chips desbordan", cx)

# ---- leyenda ----------------------------------------------------------------
LY = 780
line([(60, LY), (108, LY)], AMBER, 2)
head(112, LY, "r", AMBER, 8)
text(126, LY, "flujo de telemetría (uplink)", F_LEG, SUB, anchor="lm")
x2 = 126 + tw("flujo de telemetría (uplink)", F_LEG) + 40
line([(x2, LY), (x2 + 48, LY)], VIOLET, 2, dash=(9, 7))
head(x2 + 52, LY, "r", VIOLET, 8)
text(x2 + 66, LY, "configuración del contador (downlink)", F_LEG, SUB, anchor="lm")
text(W - 60, LY, "Zoel Arias Manchón · 2025", F_LEG, FAINT, anchor="rm")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(RAIZ, "images", "architecture-diagram.png")
img.resize((W, H), Image.LANCZOS).save(out, optimize=True)
print("escrito", out, os.path.getsize(out), "bytes")
