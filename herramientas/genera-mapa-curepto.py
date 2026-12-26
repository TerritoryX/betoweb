# -*- coding: utf-8 -*-
"""
Dibuja el mapa de la comuna de Curepto que va en la sección "Dónde queda" de
index.html.

Los datos se bajan de OpenStreetMap con la API de Overpass y están bajo licencia
ODbL: por eso la página lleva la atribución visible bajo el mapa. El resultado es
un SVG sin colores propios: todo se pinta con las variables CSS del tema, así que
el mismo dibujo sirve en claro y en oscuro.

Uso:

    uv run python herramientas/genera-mapa-curepto.py salida.svg

Luego se pega el contenido de salida.svg dentro de <figure> en la sección
#donde de index.html, reemplazando el <svg> que ya está. No se edita a mano.

Con --cache CARPETA guarda y reutiliza las respuestas de Overpass, para no
repetir consultas mientras se ajusta el dibujo.
"""
import argparse
import io
import json
import math
import os
import sys
import urllib.parse
import urllib.request

OVERPASS = "https://overpass-api.de/api/interpreter"
COMUNA = 252836          # relación de la comuna de Curepto en OpenStreetMap
AREA = 3600000000 + COMUNA
COCI_LON, COCI_LAT = -72.0187, -35.0980   # Lisandro Gajardo 35

CONSULTAS = {
    "contorno": "[out:json][timeout:180];rel(%d);out geom;" % COMUNA,
    "agua": (
        "[out:json][timeout:240];area(%d)->.a;("
        'way["waterway"="river"](area.a);rel["waterway"="river"](area.a);'
        'way["natural"="water"](area.a);rel["natural"="water"](area.a);'
        ");out geom;" % AREA
    ),
    "detalle": (
        "[out:json][timeout:240];area(%d)->.a;("
        'way["waterway"="stream"]["name"](area.a);'
        'node["natural"="peak"](area.a);'
        'node["place"~"^(city|town|village|hamlet)$"](area.a);'
        ");out geom;" % AREA
    ),
    "region": (
        '[out:json][timeout:240];rel["boundary"="administrative"]'
        '["admin_level"="4"]["name"="Región del Maule"];out geom;'
    ),
    "costa": (
        '[out:json][timeout:240];way["natural"="coastline"]'
        "(-35.45,-72.40,-34.90,-71.90);out geom;"
    ),
    "ciudades": (
        "[out:json][timeout:120];"
        'node["place"="city"](-36.5,-72.8,-34.6,-70.3);out tags center;'
    ),
}

ARGS = argparse.ArgumentParser(description="Dibuja el mapa de la comuna de Curepto.")
ARGS.add_argument("salida", help="archivo SVG que se escribe")
ARGS.add_argument("--cache", help="carpeta donde guardar las respuestas de Overpass")
OPCIONES = ARGS.parse_args()


def consulta(nombre):
    """Trae una consulta de Overpass, usando la copia en caché si existe."""
    ruta = os.path.join(OPCIONES.cache, nombre + ".json") if OPCIONES.cache else None
    if ruta and os.path.exists(ruta):
        with io.open(ruta, encoding="utf-8") as f:
            return json.load(f)
    cuerpo = urllib.parse.urlencode({"data": CONSULTAS[nombre]}).encode("utf-8")
    peticion = urllib.request.Request(
        OVERPASS, data=cuerpo, headers={"User-Agent": "mapa-comuna/1.0"}
    )
    print("bajando", nombre, "...", file=sys.stderr)
    with urllib.request.urlopen(peticion, timeout=300) as r:
        datos = json.loads(r.read().decode("utf-8"))
    if ruta:
        os.makedirs(OPCIONES.cache, exist_ok=True)
        with io.open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f)
    return datos


def carga(nombre):
    return consulta(nombre.replace(".json", ""))


SALIDA = OPCIONES.salida

# ---------------------------------------------------------------- utilidades
def anillos(miembros, rol="outer"):
    """Une los tramos de una relación en anillos cerrados."""
    tramos = []
    for m in miembros:
        if m.get("role") not in (rol, "", None):
            continue
        g = m.get("geometry")
        if not g:
            continue
        tramos.append([(p["lon"], p["lat"]) for p in g if p])
    res = []
    clave = lambda p: (round(p[0], 7), round(p[1], 7))
    while tramos:
        actual = tramos.pop(0)
        cambio = True
        while cambio:
            cambio = False
            for i, t in enumerate(tramos):
                if clave(actual[-1]) == clave(t[0]):
                    actual += t[1:]; tramos.pop(i); cambio = True; break
                if clave(actual[-1]) == clave(t[-1]):
                    actual += t[::-1][1:]; tramos.pop(i); cambio = True; break
                if clave(actual[0]) == clave(t[-1]):
                    actual = t[:-1] + actual; tramos.pop(i); cambio = True; break
                if clave(actual[0]) == clave(t[0]):
                    actual = t[::-1][:-1] + actual; tramos.pop(i); cambio = True; break
        res.append(actual)
    res.sort(key=len, reverse=True)
    return res

def simplifica(pts, tol):
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    ini, fin = pts[0], pts[-1]
    dx, dy = fin[0] - ini[0], fin[1] - ini[1]
    norma = math.hypot(dx, dy)
    peor, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        if norma == 0:
            d = math.hypot(px - ini[0], py - ini[1])
        else:
            d = abs(dy * px - dx * py + fin[0] * ini[1] - fin[1] * ini[0]) / norma
        if d > peor:
            peor, idx = d, i
    if peor > tol:
        return simplifica(pts[:idx + 1], tol)[:-1] + simplifica(pts[idx:], tol)
    return [ini, fin]

def dentro(pt, anillo):
    """Punto en polígono, por conteo de cruces."""
    x, y = pt; d = False; n = len(anillo)
    for i in range(n):
        x1, y1 = anillo[i]; x2, y2 = anillo[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            d = not d
    return d

# ---------------------------------------------------------------- datos
contorno = carga("contorno.json")["elements"][0]
comuna = anillos(contorno["members"])
print("anillos comuna:", [len(a) for a in comuna[:3]])
borde = comuna[0]

lons = [p[0] for p in borde]; lats = [p[1] for p in borde]
lon0, lon1 = min(lons), max(lons)
lat0, lat1 = min(lats), max(lats)
latc = (lat0 + lat1) / 2
K = math.cos(math.radians(latc))

# ---------------------------------------------------------------- proyección
ANCHO, ALTO = 1000.0, 700.0
MARGEN_O, MARGEN_E, MARGEN_N, MARGEN_S = 92.0, 36.0, 40.0, 54.0
ux = (ANCHO - MARGEN_O - MARGEN_E) / ((lon1 - lon0) * K)
uy = (ALTO - MARGEN_N - MARGEN_S) / (lat1 - lat0)
U = min(ux, uy)
despx = MARGEN_O + ((ANCHO - MARGEN_O - MARGEN_E) - (lon1 - lon0) * K * U) / 2
despy = MARGEN_N + ((ALTO - MARGEN_N - MARGEN_S) - (lat1 - lat0) * U) / 2

def proy(lon, lat):
    return (despx + (lon - lon0) * K * U, despy + (lat1 - lat) * U)

def camino(pts, cerrado=True, dec=1):
    d = []
    for i, (lon, lat) in enumerate(pts):
        x, y = proy(lon, lat)
        d.append(("M" if i == 0 else "L") + f"{x:.{dec}f} {y:.{dec}f}")
    return "".join(d) + ("Z" if cerrado else "")

TOL = 0.00055  # grados; ~50 m
d_comuna = camino(simplifica(borde, TOL))
print("puntos borde:", len(borde), "->", len(simplifica(borde, TOL)))

# ---------------------------------------------------------------- océano
costa = carga("costa.json")["elements"]
tramos_costa = []
for e in costa:
    g = e.get("geometry") or []
    pts = [(p["lon"], p["lat"]) for p in g if p]
    if len(pts) > 1:
        tramos_costa.append(pts)

def encadena(tramos):
    """Pega tramos sueltos que comparten un extremo."""
    tramos = [list(t) for t in tramos]
    clave = lambda p: (round(p[0], 7), round(p[1], 7))
    cadenas = []
    while tramos:
        actual = tramos.pop(0)
        cambio = True
        while cambio:
            cambio = False
            for i, t in enumerate(tramos):
                if clave(actual[-1]) == clave(t[0]):
                    actual += t[1:]; tramos.pop(i); cambio = True; break
                if clave(actual[-1]) == clave(t[-1]):
                    actual += t[::-1][1:]; tramos.pop(i); cambio = True; break
                if clave(actual[0]) == clave(t[-1]):
                    actual = t[:-1] + actual; tramos.pop(i); cambio = True; break
                if clave(actual[0]) == clave(t[0]):
                    actual = t[::-1][:-1] + actual; tramos.pop(i); cambio = True; break
        cadenas.append(actual)
    cadenas.sort(key=len, reverse=True)
    return cadenas

cadenas = encadena(tramos_costa)
costa_pr = cadenas[0]
print("costa: tramos", len(tramos_costa), "cadenas", len(cadenas), "puntos de la mayor", len(costa_pr))
costa_pr = [p for p in costa_pr if lat0 - 0.15 <= p[1] <= lat1 + 0.15]
if costa_pr[0][1] < costa_pr[-1][1]:
    costa_pr.reverse()
costa_s = simplifica(costa_pr, TOL)
print("costa recortada:", len(costa_pr), "->", len(costa_s),
      "lat", round(costa_s[0][1], 3), round(costa_s[-1][1], 3))
xi, yi = proy(costa_s[0][0], costa_s[0][1])
xf, yf = proy(costa_s[-1][0], costa_s[-1][1])
d_oceano = camino(costa_s, cerrado=False) + f"L-300 {yf:.1f}L-300 {ALTO+300:.0f}L-300 -300Z"

# ---------------------------------------------------------------- agua
agua = carga("agua.json")["elements"]
rios, cuerpos = [], []
for e in agua:
    t = e.get("tags", {})
    if e["type"] == "way" and e.get("geometry"):
        pts = [(p["lon"], p["lat"]) for p in e["geometry"] if p]
        if t.get("waterway") == "river":
            rios.append(pts)
        elif t.get("natural") == "water" and len(pts) > 6:
            cuerpos.append((t.get("name"), pts))
    elif e["type"] == "relation":
        for a in anillos(e.get("members", [])):
            if t.get("waterway") == "river":
                rios.append(a)
            elif len(a) > 6:
                cuerpos.append((t.get("name"), a))

detalle = carga("detalle.json")["elements"]
esteros, cerros, lugares = [], [], []
for e in detalle:
    t = e.get("tags", {})
    if t.get("waterway") == "stream" and e.get("geometry"):
        esteros.append([(p["lon"], p["lat"]) for p in e["geometry"] if p])
    elif t.get("natural") == "peak" and t.get("name"):
        cerros.append((t["name"], t.get("ele"), e["lon"], e["lat"]))
    elif t.get("place"):
        lugares.append((t["place"], t.get("name"), e["lon"], e["lat"]))

d_rios = " ".join(camino(simplifica(p, TOL / 2), cerrado=False) for p in rios if len(p) > 1)
d_esteros = " ".join(camino(simplifica(p, TOL), cerrado=False) for p in esteros if len(p) > 1)
def area_grados(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

MIN_AREA = 2.0e-7  # ~2 ha; menos que eso no se distingue a esta escala
cuerpos = [c for c in cuerpos if area_grados(c[1]) >= MIN_AREA]
d_cuerpos = " ".join(camino(simplifica(p, TOL / 3)) for _, p in cuerpos)
print("rios:", len(rios), "esteros:", len(esteros), "cuerpos:", len(cuerpos))

# ---------------------------------------------------------------- selección
cerros_n = [c for c in cerros if c[1] and c[1].isdigit()]
cerros_n.sort(key=lambda c: -int(c[1]))
cerros_sel = cerros_n[:3] + [c for c in cerros if not (c[1] and c[1].isdigit())][:2]

villas = [l for l in lugares if l[0] in ("town", "village")]
aldeas = [l for l in lugares if l[0] == "hamlet"]
# reparto espacial: las más alejadas entre sí
sel = []
if aldeas:
    cand = list(aldeas)
    ref = [(l[2], l[3]) for l in villas]
    while cand and len(sel) < 8:
        mejor, dmax = None, -1
        for c in cand:
            d = min((math.hypot((c[2] - rx) * K, c[3] - ry) for rx, ry in ref), default=9)
            if d > dmax:
                dmax, mejor = d, c
        sel.append(mejor); cand.remove(mejor); ref.append((mejor[2], mejor[3]))

# ---------------------------------------------------------------- recuadro región
reg = carga("region.json")["elements"][0]
reg_anillos = anillos(reg["members"])
reg_borde = reg_anillos[0]
rlons = [p[0] for p in reg_borde]; rlats = [p[1] for p in reg_borde]
rlon0, rlon1 = min(rlons), max(rlons)
rlat0, rlat1 = min(rlats), max(rlats)
RK = math.cos(math.radians((rlat0 + rlat1) / 2))
RW, RH = 176.0, 196.0
RX, RY = ANCHO - RW - 22, 22
rux = (RW - 16) / ((rlon1 - rlon0) * RK)
ruy = (RH - 16) / (rlat1 - rlat0)
RU = min(rux, ruy)
rdx = RX + (RW - (rlon1 - rlon0) * RK * RU) / 2
rdy = RY + (RH - (rlat1 - rlat0) * RU) / 2

def rproy(lon, lat):
    return (rdx + (lon - rlon0) * RK * RU, rdy + (rlat1 - lat) * RU)

def rcamino(pts, cerrado=True):
    d = []
    for i, (lon, lat) in enumerate(pts):
        x, y = rproy(lon, lat)
        d.append(("M" if i == 0 else "L") + f"{x:.1f} {y:.1f}")
    return "".join(d) + ("Z" if cerrado else "")

d_region = rcamino(simplifica(reg_borde, 0.006))
d_comuna_mini = rcamino(simplifica(borde, 0.004))
print("region:", len(reg_borde), "->", len(simplifica(reg_borde, 0.006)))

ciudades = carga("ciudades")["elements"]
refs = [(c["tags"]["name"], c["lon"], c["lat"]) for c in ciudades
        if c["tags"]["name"] in ("Talca", "Curicó", "Constitución")]

# centro de la comuna en el recuadro, para la lupa
cx_mini, cy_mini = rproy((lon0 + lon1) / 2, (lat0 + lat1) / 2)

# ---------------------------------------------------------------- escala
KM = 10.0
largo_escala = (KM / 110.574) * U

# ---------------------------------------------------------------- armado
COCI_LON, COCI_LAT = -72.0187, -35.0980
cx, cy = proy(COCI_LON, COCI_LAT)

O = []
w = O.append
w(f'<svg class="mapa-comuna" viewBox="0 0 {ANCHO:.0f} {ALTO:.0f}" role="img" xmlns="http://www.w3.org/2000/svg" aria-labelledby="mapa-titulo mapa-desc">')
w('<title id="mapa-titulo">Mapa de la comuna de Curepto, Región del Maule</title>')
w('<desc id="mapa-desc">Contorno de la comuna de Curepto con la costa del océano Pacífico al poniente, '
  'el río Mataquito, sus esteros y quebradas, los cerros de la cordillera de la costa y las localidades '
  'rurales. La Cocinería Don Beto está en el pueblo de Curepto, en el centro de la comuna. '
  'Un recuadro muestra la ubicación de la comuna dentro de la Región del Maule.</desc>')
w(f'<path class="m-oceano" d="{d_oceano}"/>')
w(f'<path class="m-tierra" d="{d_comuna}"/>')
if d_cuerpos:
    w(f'<path class="m-cuerpo" d="{d_cuerpos}"/>')
if d_esteros:
    w(f'<path class="m-estero" d="{d_esteros}"/>')
if d_rios:
    w(f'<path class="m-rio" d="{d_rios}"/>')
w(f'<path class="m-borde" d="{d_comuna}"/>')

# --- rótulos sin choques --------------------------------------------------
ocupado = [(RX - 6, RY - 6, RX + RW + 6, RY + RH + 6)]  # el recuadro de ubicación

def libre(x, y, ancho, alto, anclaje="start"):
    if anclaje == "middle":
        x0 = x - ancho / 2
    elif anclaje == "end":
        x0 = x - ancho
    else:
        x0 = x
    caja = (x0, y - alto, x0 + ancho, y + 3)
    if caja[0] < 4 or caja[2] > ANCHO - 4 or caja[1] < 4 or caja[3] > ALTO - 4:
        return None
    for o in ocupado:
        if not (caja[2] < o[0] or caja[0] > o[2] or caja[3] < o[1] or caja[1] > o[3]):
            return None
    ocupado.append(caja)
    return caja

# el punto de la cocinería se reserva primero, para que nada lo tape
ocupado.append((cx - 118, cy - 40, cx + 118, cy + 42))

# localidades
w('<g class="m-lugares">')
for tipo, nombre, lon, lat in villas:
    if nombre == "Curepto":
        continue
    x, y = proy(lon, lat)
    if libre(x + 8, y + 4, len(nombre) * 8.2 + 8, 15) is None:
        continue
    w(f'<circle class="m-punto" cx="{x:.1f}" cy="{y:.1f}" r="4"/>')
    w(f'<text class="m-rotulo" x="{x+8:.1f}" y="{y+4:.1f}">{nombre}</text>')
w('</g>')

# cerros
w('<g class="m-cerros">')
for nombre, ele, lon, lat in cerros_sel:
    x, y = proy(lon, lat)
    etiqueta = nombre.replace("Cerro ", "")
    if ele and ele.isdigit():
        etiqueta += f" {ele} m"
    if libre(x, y + 17, len(etiqueta) * 6.4, 12, "middle") is None:
        continue
    ocupado.append((x - 8, y - 7, x + 8, y + 6))
    w(f'<path class="m-cerro" d="M{x-7:.1f} {y+5:.1f}L{x:.1f} {y-6:.1f}L{x+7:.1f} {y+5:.1f}Z"/>')
    w(f'<text class="m-rotulo m-rotulo-menor" x="{x:.1f}" y="{y+17:.1f}">{etiqueta}</text>')
w('</g>')

w('<g class="m-lugares">')
puestas = 0
for tipo, nombre, lon, lat in sel:
    x, y = proy(lon, lat)
    if libre(x + 7, y + 3.5, len(nombre) * 6.4 + 7, 12) is None:
        continue
    w(f'<circle class="m-punto m-punto-menor" cx="{x:.1f}" cy="{y:.1f}" r="2.6"/>')
    w(f'<text class="m-rotulo m-rotulo-menor" x="{x+7:.1f}" y="{y+3.5:.1f}">{nombre}</text>')
    puestas += 1
w('</g>')
print("aldeas rotuladas:", puestas, "de", len(sel))

# nombre del río Mataquito, girado según el tramo bajo el que cae
mata = max((p for p in rios), key=len)
mata = sorted(mata, key=lambda p: -p[0])
i = len(mata) // 2
(x1, y1), (x2, y2) = proy(*mata[max(i - 6, 0)]), proy(*mata[min(i + 6, len(mata) - 1)])
ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
if ang > 90: ang -= 180
if ang < -90: ang += 180
mx, my = proy(*mata[i])
w(f'<text class="m-rio-rotulo" x="{mx:.1f}" y="{my-10:.1f}" transform="rotate({ang:.1f} {mx:.1f} {my-10:.1f})">Río Mataquito</text>')

# la cordillera de la costa, donde están los cerros altos
if cerros_n:
    px = sum(proy(c[2], c[3])[0] for c in cerros_n[:3]) / 3
    py = sum(proy(c[2], c[3])[1] for c in cerros_n[:3]) / 3
    for salto in (34, 52, 70, 88, 16):
        if libre(px, py - salto, 190, 14, "middle"):
            w(f'<text class="m-relieve" x="{px:.1f}" y="{py-salto:.1f}">Cordillera de la Costa</text>')
            break

# océano
xo, yo = proy(lon0, (lat0 + lat1) / 2)
w(f'<text class="m-mar" x="{xo-52:.1f}" y="{yo:.1f}" transform="rotate(-90 {xo-52:.1f} {yo:.1f})">Océano Pacífico</text>')

# la cocinería
w('<g class="m-aqui">')
w(f'<circle class="m-halo" cx="{cx:.1f}" cy="{cy:.1f}" r="19"/>')
w(f'<circle class="m-pin" cx="{cx:.1f}" cy="{cy:.1f}" r="7.5"/>')
w(f'<text class="m-aqui-rotulo" x="{cx:.1f}" y="{cy-27:.1f}">Cocinería Don Beto</text>')
w(f'<text class="m-aqui-sub" x="{cx:.1f}" y="{cy+34:.1f}">pueblo de Curepto</text>')
w('</g>')

# escala y norte
ex, ey = 28, ALTO - 26
w(f'<g class="m-escala"><path d="M{ex} {ey}h{largo_escala:.1f}M{ex} {ey-5}v10M{ex+largo_escala:.1f} {ey-5}v10"/>'
  f'<text class="m-rotulo m-rotulo-menor" x="{ex+largo_escala/2:.1f}" y="{ey-10:.1f}">{KM:.0f} km</text></g>')
nx, ny = 46, 56
w(f'<g class="m-norte"><path d="M{nx} {ny}L{nx-7} {ny+18}L{nx} {ny+12}L{nx+7} {ny+18}Z"/>'
  f'<text class="m-rotulo m-rotulo-menor" x="{nx}" y="{ny+32}">N</text></g>')

# recuadro de ubicación
w('<g class="m-recuadro">')
w(f'<rect class="m-recuadro-caja" x="{RX:.1f}" y="{RY:.1f}" width="{RW:.1f}" height="{RH:.1f}" rx="10"/>')
w(f'<path class="m-region" d="{d_region}"/>')
w(f'<path class="m-region-comuna" d="{d_comuna_mini}"/>')
for nombre, lon, lat in refs:
    x, y = rproy(lon, lat)
    w(f'<circle class="m-punto m-punto-menor" cx="{x:.1f}" cy="{y:.1f}" r="2.2"/>')
    if lon < (lon0 + lon1) / 2:
        w(f'<text class="m-rotulo m-rotulo-mini m-der" x="{x-5:.1f}" y="{y+8:.1f}">{nombre}</text>')
    else:
        w(f'<text class="m-rotulo m-rotulo-mini" x="{x+5:.1f}" y="{y+3:.1f}">{nombre}</text>')
w(f'<circle class="m-lupa" cx="{cx_mini:.1f}" cy="{cy_mini:.1f}" r="21"/>')
w(f'<text class="m-rotulo m-rotulo-mini m-recuadro-titulo" x="{RX+RW/2:.1f}" y="{RY+RH-7:.1f}">Región del Maule</text>')
w('</g>')

# la atribución de OpenStreetMap va en el pie de la figura, en el HTML,
# para que se vea también en pantallas chicas
w('</svg>')

svg = "\n".join(O)
io.open(SALIDA, "w", encoding="utf-8", newline="").write(svg)
print("\nSVG escrito:", SALIDA, len(svg), "bytes")
print("cerros rotulados:", [c[0] for c in cerros_sel])
print("localidades:", [l[1] for l in villas] + [l[1] for l in sel])
