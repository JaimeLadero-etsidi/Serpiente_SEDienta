# SnakeSED: modelo completo del mini arcade Snake (SED Grupo 23).
# Crea un diseno nuevo con: cuerpo y tapa impresos, pantalla (difusor, rejilla, matriz,
# soporte), LCD 1602 + modulo I2C, joystick HW-504, 2 pulsadores tactiles con boton impreso,
# STM32F411E-DISCO, placa perforada con componentes, zumbador, jack, interruptor,
# tornillos y cables. Cotas en mm en el bloque PARAMETROS. Eje Z hacia arriba,
# Y desde el frente hacia atras, X a lo ancho (0 en el centro).
#
# Uso: Utilidades > Complementos > Scripts y complementos > "+" > carpeta SnakeSED > Ejecutar.
# Al cambiar un parametro, volver a ejecutar (crea un diseno nuevo).

import adsk.core, adsk.fusion, traceback, math, os

# =========================== PARAMETROS ===========================
# Medido con regla en la foto del 02-12 = (R). De catalogo, medir al recibir = (C).

# --- carcasa ---
L = 160.0          # lado de la matriz 16x16, paso 10 (C, falta recibirla)
PASO = 10.0        # paso de los LED (C)
T = 3.0            # pared
W = L + 40         # ancho exterior
S = L + 10         # cara de la pantalla
TILT = 25.0        # inclinacion de la pantalla (grados desde la vertical)
H_B = 60.0         # alto del frontal (LCD 1602 de 36 + mandos debajo de la consola)
D_C = 75.0         # fondo de la consola (plana)
VISERA = 14.0      # alto de la visera a 45 grados
D = L + 30         # fondo total
H = H_B + S * math.cos(math.radians(TILT)) + VISERA   # alto total (unos 228)
HOLG = 0.3         # holgura de encaje (tapa, botones)

# --- pantalla (grosores, desde la cara interior de la pared) ---
DIF_T = 2.0        # difusor
REJ_T = 10.0       # rejilla (alto de las celdas)
REJ_PARED = 1.2    # pared de la rejilla
MAT_T = 2.0        # matriz flexible (PCB + cinta)
LED_T = 1.6        # alto del LED 5050
SOP_T = 2.5        # placa soporte de la matriz
SOP_MARGEN = 12.0  # cuanto sobresale el soporte de la matriz por cada lado (hasta las torretas)

# --- LCD 1602 + PCF8574 ---
LCD_PCB = (80.0, 36.0, 1.6)      # (R) 80 x 36
LCD_MARCO = (71.2, 24.2, 7.0)    # marco negro (C)
LCD_VISIBLE = (64.5, 16.0)       # zona visible (C)
LCD_AGUJ = (75.0, 31.0)          # separacion de los 4 agujeros M3 (C)
LCD_Z = H_B / 2                  # centro del LCD en el frontal
I2C_PCB = (41.5, 19.0, 1.6)      # modulo PCF8574 (C)
I2C_SEP = 8.0                    # alto de la tira de pines entre LCD y modulo

# --- joystick HW-504 ---
JOY_XY = (-55.0, 48.0)           # centro en la consola
JOY_PCB = (26.0, 34.0, 1.6)      # (R) 26 de ancho (x) x 34 (y), pines hacia atras
JOY_AGUJ = (20.5, 26.5)          # separacion de agujeros (C, medir)
JOY_AGUJERO = 22.0               # agujero en la consola
JOY_CAP = 28.0                   # capuchon (R): unos 27-28 en la foto
JOY_BAJO = 14.5                  # de la cara inferior de la consola a la cara de arriba del PCB

# --- pulsadores: tactil 6x6 + boton impreso ---
BOTONES = [(30.0, 40.0), (62.0, 52.0)]
BOT_D = 15.0       # diametro visible del boton
BOT_SOBRE = 4.0    # cuanto asoma sobre la consola
BOT_PESTANA = 20.0 # diametro de la pestana bajo la consola
SOP_BOT_BAJO = 12.0  # del techo interior de la consola a la cara de arriba del soporte del tactil
BOT_TORR = 14.0      # torretas del soporte a +-14 en y (fuera de la pestana)

# --- STM32F411E-DISCO ---
DISCO = (66.0, 97.0, 1.6)        # (R) mismo tamano que la F4DISCOVERY
DISCO_X0, DISCO_Y0 = -89.0, 83.0 # esquina delantera izquierda
DISCO_ALTO = 14.0                # postes: cara de abajo del PCB sobre el suelo
DISCO_USB_X = 33.0               # centro del USB ST-LINK desde el borde izquierdo (R aprox.)

# --- placa perforada ---
PERF = (90.0, 70.0, 1.6)         # (R)
PERF_X0, PERF_Y0 = -15.0, 95.0
PERF_ALTO = 13.0                 # torretas
PERF_AGUJ = 3.5                  # agujeros a 3,5 del borde

# --- zumbador KY-006 ---
ZUMB_YZ = (164.0, 55.0)          # centro del zumbador (y, z): por encima del tornillo de la tapa (z 35) y de la Discovery
ZUMB_PCB = (18.5, 15.0, 1.6)     # (C)

# --- tapa trasera ---
TAPA_Z = (35.0, 120.0, 205.0)    # alturas de los 6 tornillos (3 por lado)
JACK = (60.0, 40.0, 8.0)         # x, z, agujero del jack de panel
INTERR = (60.0, 78.0, 13.0, 19.5)  # x, z, ancho, alto del corte (interruptor KCD1)

# --- tornillos (M3 autorroscante en PLA: agujero 2,5; paso libre 3,4) ---
M3_GUIA, M3_PASO = 2.5, 3.4

EXPORTAR = False                 # True: exporta STL de las piezas impresas y un STEP al escritorio
MENSAJE = True                   # ventana final con la tornilleria
# ==================================================================

MM = 0.1
app = None
design = None
tbm = None
log = []


def P(x, y, z):
    return adsk.core.Point3D.create(x * MM, y * MM, z * MM)


def Vc(x, y, z):
    v = adsk.core.Vector3D.create(x, y, z)
    v.normalize()
    return v


def add(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2])


# ---------- solidos temporales ----------
def caja(x0, x1, y0, y1, z0, z1):
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    obb = adsk.core.OrientedBoundingBox3D.create(c, Vc(1, 0, 0), Vc(0, 1, 0), abs(x1 - x0) * MM, abs(y1 - y0) * MM, abs(z1 - z0) * MM)
    return tbm.createBox(obb)


def caja_or(c, u, v, lu, lv, lw):
    """Caja centrada en c, lados lu (eje u), lv (eje v) y lw (u x v)."""
    obb = adsk.core.OrientedBoundingBox3D.create(P(*c), Vc(*u), Vc(*v), lu * MM, lv * MM, lw * MM)
    return tbm.createBox(obb)


def cil(p1, p2, r):
    return tbm.createCylinderOrCone(P(*p1), r * MM, P(*p2), r * MM)


def esfera(c, r):
    return tbm.createSphere(P(*c), r * MM)


def unir(lista):
    b = lista[0]
    for o in lista[1:]:
        if not tbm.booleanOperation(b, o, adsk.fusion.BooleanTypes.UnionBooleanType):
            raise RuntimeError("union fallida")
    return b


def restar(b, lista):
    for o in lista:
        tbm.booleanOperation(b, o, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return b


# ---------- componentes y cuerpos ----------
class Pieza:
    """Un componente con sus cuerpos. Los cuerpos se meten de una vez en una base feature."""
    def __init__(self, padre, nombre):
        occ = padre.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        self.comp = occ.component
        self.comp.name = nombre
        self.cola = []

    def add(self, tb, nombre, ap):
        self.cola.append((tb, nombre, ap))

    def add_sueltos(self, lista, nombre, ap):
        """Varios solidos separados: se intenta un solo cuerpo; si no se puede, uno por solido."""
        try:
            self.add(unir([tbm.copy(x) for x in lista]), nombre, ap)
        except Exception:
            for i, x in enumerate(lista):
                self.add(x, f"{nombre}_{i}", ap)

    def fin(self):
        if not self.cola:
            return []
        bf = self.comp.features.baseFeatures.add()
        bf.startEdit()
        for tb, _, _ in self.cola:
            self.comp.bRepBodies.add(tb, bf)
        bf.finishEdit()
        out = []
        for i in range(bf.bodies.count):
            b = bf.bodies.item(i)
            if i < len(self.cola):
                b.name = self.cola[i][1]
                if self.cola[i][2]:
                    b.appearance = self.cola[i][2]
            out.append(b)
        self.cola = []
        return out


_aps = {}


# Aspectos base por tipo (nombres en ingles y en espanol: Fusion los traduce)
BASES = {
    "plastico": (("Plastic - Matte (White)", "Plástico - Mate (blanco)", "Plastic - Glossy (White)", "Plástico - Brillante (blanco)"), ("Plastic", "Plástico")),
    "brillo": (("Plastic - Glossy (White)", "Plástico - Brillante (blanco)"), ("Plastic", "Plástico")),
    "translucido": (("Plastic - Translucent Matte (White)", "Plástico - Mate translúcido (blanco)", "Plástico - Brillante translúcido (blanco)"), ("Translucent", "translúcido")),
    "metal": (("Steel - Satin", "Acero - Satinado", "Aluminum - Satin", "Aluminio - Satinado"), ("Steel", "Acero")),
    "oro": (("Gold - Polished", "Oro - Pulido", "Brass - Polished", "Latón - Pulido"), ("Gold", "Oro")),
}


def aspecto(nombre, rgb, tipo="plastico", opac=255):
    """Copia un aspecto de la biblioteca y le pone el color. Devuelve None si no hay biblioteca."""
    if nombre in _aps:
        return _aps[nombre]
    ap = design.appearances.itemByName(nombre)
    if ap is None:
        bases, claves = BASES[tipo]
        src = None
        libs = [app.materialLibraries.item(i) for i in range(app.materialLibraries.count)]
        libs = [l for l in libs if l.appearances.count > 0]
        for lib in libs:
            for b in bases:
                try:
                    src = lib.appearances.itemByName(b)
                except Exception:
                    src = None
                if src:
                    break
            if src:
                break
        if src is None:
            for lib in libs:
                for j in range(lib.appearances.count):
                    a = lib.appearances.item(j)
                    if any(c in a.name for c in claves):
                        src = a
                        break
                if src:
                    break
        if src is None:
            _aps[nombre] = None
            return None
        ap = design.appearances.addByCopy(src, nombre)
        if tipo in ("plastico", "brillo", "translucido"):
            prop = ap.appearanceProperties.itemByName("Color")
            if prop is None:
                for k in range(ap.appearanceProperties.count):
                    pr = ap.appearanceProperties.item(k)
                    if adsk.core.ColorProperty.cast(pr):
                        prop = pr
                        break
            cp = adsk.core.ColorProperty.cast(prop)
            if cp:
                try:
                    cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], opac)
                except Exception:
                    pass
    _aps[nombre] = ap
    return ap


def combinar(comp, objetivo, herramientas, op):
    col = adsk.core.ObjectCollection.create()
    for h in herramientas:
        col.add(h)
    inp = comp.features.combineFeatures.createInput(objetivo, col)
    inp.operation = op
    inp.isKeepToolBodies = False
    comp.features.combineFeatures.add(inp)


def prisma_yz(comp, pts, ancho, op, cuerpo=None):
    sk = comp.sketches.add(comp.yZConstructionPlane)
    lines = sk.sketchCurves.sketchLines
    q = [sk.modelToSketchSpace(P(0, y, z)) for (y, z) in pts]
    first = lines.addByTwoPoints(q[0], q[1])
    prev = first
    for i in range(2, len(q)):
        prev = lines.addByTwoPoints(prev.endSketchPoint, q[i])
    lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
    prof = sk.profiles.item(0)
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, op)
    inp.setSymmetricExtent(adsk.core.ValueInput.createByReal(ancho * MM), True)
    if cuerpo is not None:
        inp.participantBodies = [cuerpo]
    return ext.add(inp)


# ---------- geometria comun ----------
tr = math.radians(TILT)
P0, P1, P2 = (0.0, 0.0), (0.0, H_B), (D_C, H_B)
P3 = (D_C + S * math.sin(tr), H_B + S * math.cos(tr))
P4 = (P3[0] - VISERA, H)
PROF = [P0, P1, P2, P3, P4, (D, H), (D, 0.0)]
T_PAN = (0.0, math.sin(tr), math.cos(tr))       # a lo largo de la pantalla (hacia arriba)
N_IN = (0.0, math.cos(tr), -math.sin(tr))       # hacia dentro de la caja


def pant(x, s, d):
    """Punto de la pantalla: x ancho, s a lo largo desde P2, d hacia dentro desde la cara exterior."""
    return (x, P2[0] + s * T_PAN[1] + d * N_IN[1], P2[1] + s * T_PAN[2] + d * N_IN[2])


def caja_pant(x, s, d0, d1, lx, ls):
    c = pant(x, s, (d0 + d1) / 2)
    # u = X, v = a lo largo; u x v = (0, -tz, ty) = -N_IN
    return caja_or(c, (1, 0, 0), T_PAN, lx, ls, abs(d1 - d0))


def interseca(p, d1, q, d2):
    """Interseccion de rectas 2D p + a d1 y q + b d2."""
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    a = ((q[0] - p[0]) * (-d2[1]) - (q[1] - p[1]) * (-d2[0])) / det
    return (p[0] + a * d1[0], p[1] + a * d1[1])


def perfil_interior():
    """Hueco del cuerpo: deja paredes de T en frente, consola, pantalla, visera y suelo;
    abre la trasera y el techo (los pone la tapa)."""
    fr = ((T, 0.0), (0.0, 1.0))
    co = ((0.0, H_B - T), (1.0, 0.0))
    pa = ((P2[0] + T * N_IN[1], P2[1] + T * N_IN[2]), (T_PAN[1], T_PAN[2]))
    k = math.sqrt(0.5)
    vi = ((P3[0] + T * k, P3[1] + T * k), (-k, k))
    a = interseca(*fr, *co)
    b = interseca(*co, *pa)
    c = interseca(*pa, *vi)
    # la visera interior llega a z = H + 10
    t_ = (H + 10 - c[1]) / k
    e = (c[0] - k * t_, H + 10)
    return [(T, T), a, b, c, e, (D + 10, H + 10), (D + 10, T)]


def y_visera_int(z):
    k = math.sqrt(0.5)
    c0 = (P3[0] + T * k, P3[1] + T * k)
    return c0[0] - (z - c0[1])


# ======================= PIEZAS IMPRESAS =======================
def hacer_cuerpo(raiz, ap):
    pz = Pieza(raiz, "Cuerpo (imprimir)")
    comp = pz.comp
    ext = prisma_yz(comp, PROF, W, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    cuerpo = ext.bodies.item(0)
    cuerpo.name = "Cuerpo"
    cuerpo.appearance = ap
    prisma_yz(comp, perfil_interior(), W - 2 * T, adsk.fusion.FeatureOperations.CutFeatureOperation, cuerpo)

    suma, resta = [], []
    # torretas de la tapa (en los laterales)
    for sg in (-1, 1):
        xw = sg * (W / 2 - T)
        for z in TAPA_Z:
            suma.append(caja(xw, xw - sg * 9, D - T - 14, D - T, z - 5, z + 5))
            resta.append(cil((sg * (W / 2 - T - 4.5), D - T + 1, z), (sg * (W / 2 - T - 4.5), D - T - 13, z), M3_GUIA / 2))
        # carriles donde apoya el techo de la tapa
        suma.append(caja(xw, xw - sg * 3, y_visera_int(H - T) + 2, D - T - 15, H - T - 3, H - T))
    # torretas de la matriz (perpendiculares a la pantalla)
    for x in (-(L / 2 + 8), L / 2 + 8):
        for s in (12.0, S - 12.0):
            suma.append(cil(pant(x, s, T - 0.5), pant(x, s, T + DIF_T + REJ_T + MAT_T), 4))
            resta.append(cil(pant(x, s, T + 1), pant(x, s, T + DIF_T + REJ_T + MAT_T + 1), M3_GUIA / 2))
    # torretas del LCD (frontal, hacia dentro)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * LCD_AGUJ[0] / 2, LCD_Z + sz * LCD_AGUJ[1] / 2
            suma.append(cil((x, T - 0.5, z), (x, T + LCD_MARCO[2], z), 2.5))
            resta.append(cil((x, T + 0.8, z), (x, T + LCD_MARCO[2] + 1, z), M3_GUIA / 2))
    # torretas del joystick (cuelgan de la consola)
    zc = H_B - T
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = JOY_XY[0] + sx * JOY_AGUJ[0] / 2, JOY_XY[1] + sy * JOY_AGUJ[1] / 2
            suma.append(cil((x, y, zc + 0.5), (x, y, zc - JOY_BAJO), 3))
            resta.append(cil((x, y, zc - JOY_BAJO - 1), (x, y, zc - 1), M3_GUIA / 2))
    # torretas de los soportes de los tactiles
    for (bx, by) in BOTONES:
        for sy in (-1, 1):
            y = by + sy * BOT_TORR
            suma.append(cil((bx, y, zc + 0.5), (bx, y, zc - SOP_BOT_BAJO), 3.5))
            resta.append(cil((bx, y, zc - SOP_BOT_BAJO - 1), (bx, y, zc - 1), M3_GUIA / 2))
    # postes de la Discovery (esquina con escalon para el PCB)
    for (cx, cy, ox, oy) in esquinas_disco():
        px, py = cx + 2 * ox, cy + 2 * oy
        suma.append(caja(px - 4, px + 4, py - 4, py + 4, T - 0.5, T + DISCO_ALTO + DISCO[2]))
        resta.append(caja(min(cx, cx - 3 * ox), max(cx, cx - 3 * ox), min(cy, cy - 3 * oy), max(cy, cy - 3 * oy),
                          T + DISCO_ALTO, T + DISCO_ALTO + 5))
        resta.append(cil((px, py, T + DISCO_ALTO + DISCO[2] + 1), (px, py, 1.0), M3_GUIA / 2))
    # torretas de la placa perforada
    for (x, y) in agujeros_perf():
        suma.append(cil((x, y, T - 0.5), (x, y, T + PERF_ALTO), 3.5))
        resta.append(cil((x, y, T + PERF_ALTO + 1), (x, y, 1.0), M3_GUIA / 2))
    # torreta del zumbador (lateral izquierdo)
    zx, zy, zz = -(W / 2 - T), ZUMB_YZ[0] + 9.0, ZUMB_YZ[1]
    suma.append(cil((zx - 0.5, zy, zz), (zx + 8.0, zy, zz), 3))
    resta.append(cil((zx + 1, zy, zz), (zx + 9.5, zy, zz), M3_GUIA / 2))

    # ventanas y agujeros
    resta.append(caja_pant(0, S / 2, -1, T + 0.01, L, L))                      # matriz
    resta.append(caja(-LCD_VISIBLE[0] / 2 - 1, LCD_VISIBLE[0] / 2 + 1, -1, T + 1,
                      LCD_Z - LCD_VISIBLE[1] / 2 - 1, LCD_Z + LCD_VISIBLE[1] / 2 + 1))   # LCD
    resta.append(cil((JOY_XY[0], JOY_XY[1], H_B - T - 1), (JOY_XY[0], JOY_XY[1], H_B + 1), JOY_AGUJERO / 2))
    for (bx, by) in BOTONES:
        resta.append(cil((bx, by, H_B - T - 1), (bx, by, H_B + 1), BOT_D / 2 + HOLG))
    for i in range(3):                                                         # rejilla del zumbador
        for j in range(3):
            y, z = ZUMB_YZ[0] - 4.5 + 4.5 * i, ZUMB_YZ[1] - 4.5 + 4.5 * j
            resta.append(cil((-W / 2 - 1, y, z), (-W / 2 + T + 1, y, z), 1.5))

    pz.add(unir(suma), "suma", None)
    pz.add(unir(resta), "resta", None)
    s_b, r_b = pz.fin()
    combinar(comp, cuerpo, [s_b], adsk.fusion.FeatureOperations.JoinFeatureOperation)
    combinar(comp, cuerpo, [r_b], adsk.fusion.FeatureOperations.CutFeatureOperation)
    return pz, cuerpo


def esquinas_disco():
    """(x, y, ox, oy): esquina del PCB y sentido hacia fuera."""
    x0, y0, x1, y1 = DISCO_X0, DISCO_Y0, DISCO_X0 + DISCO[0], DISCO_Y0 + DISCO[1]
    return [(x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1)]


def agujeros_perf():
    a = PERF_AGUJ
    x0, y0 = PERF_X0, PERF_Y0
    return [(x0 + a, y0 + a), (x0 + PERF[0] - a, y0 + a), (x0 + a, y0 + PERF[1] - a), (x0 + PERF[0] - a, y0 + PERF[1] - a)]


def disco_usb_x():
    return DISCO_X0 + DISCO_USB_X


def hacer_tapa(raiz, ap):
    pz = Pieza(raiz, "Tapa trasera (imprimir)")
    x0, x1 = -W / 2 + T + HOLG, W / 2 - T - HOLG
    tras = caja(x0, x1, D - T, D, T, H)
    ya, yb = y_visera_int(H) + HOLG, y_visera_int(H - T) + HOLG
    techo = caja(x0, x1, ya, D - T + 0.1, H - T, H)
    # bisel a 45 grados que asienta en la visera
    k = math.sqrt(0.5)
    ym, zm = (ya + yb) / 2, H - T / 2
    corte = caja_or((0, ym - 5 * k, zm - 5 * k), (1, 0, 0), (0, -k, k), W, 30, 10)
    restar(techo, [corte])
    t = unir([tras, techo])
    r = []
    for sx in (-1, 1):
        for z in TAPA_Z:
            r.append(cil((sx * (W / 2 - T - 4.5), D + 1, z), (sx * (W / 2 - T - 4.5), D - T - 1, z), M3_PASO / 2))
    r.append(cil((JACK[0], D + 1, JACK[1]), (JACK[0], D - T - 1, JACK[1]), JACK[2] / 2))
    r.append(caja(INTERR[0] - INTERR[2] / 2, INTERR[0] + INTERR[2] / 2, D - T - 1, D + 1, INTERR[1] - INTERR[3] / 2, INTERR[1] + INTERR[3] / 2))
    ux = disco_usb_x()
    zu = T + DISCO_ALTO + DISCO[2] + 2
    r.append(caja(ux - 7, ux + 7, D - T - 1, D + 1, zu - 6, zu + 6))
    for i in range(9):
        x = -48 + 12 * i
        r.append(caja(x - 2, x + 2, D - T - 1, D + 1, H - 75, H - 25))
    restar(t, r)
    pz.add(t, "Tapa", ap)
    pz.fin()
    return pz


def hacer_pantalla(raiz):
    pz = Pieza(raiz, "Pantalla")
    blanco = aspecto("SED difusor", (245, 245, 240), "translucido")
    negro = aspecto("SED PLA negro", (30, 30, 32))
    azul = aspecto("SED PLA azul", (70, 120, 180))
    d = T
    pz.add(caja_pant(0, S / 2, d, d + DIF_T, L + 6, L + 6), "Difusor (opal o PLA blanco)", blanco)
    d += DIF_T
    rej = caja_pant(0, S / 2, d, d + REJ_T, L, L)
    h = []
    c = L - REJ_PARED
    for i in range(16):
        for j in range(16):
            x = -L / 2 + PASO / 2 + PASO * i
            s = S / 2 - L / 2 + PASO / 2 + PASO * j
            h.append(caja_pant(x, s, d - 1, d + REJ_T + 1, PASO - REJ_PARED, PASO - REJ_PARED))
    restar(rej, h)
    pz.add(rej, "Rejilla 16x16 (imprimir)", negro)
    d += REJ_T
    # matriz: PCB + LED (cuerpos por color)
    pcb = caja_pant(0, S / 2, d, d + MAT_T, L, L)
    pz.add(pcb, "Matriz WS2812B (PCB)", aspecto("SED PCB negro", (20, 20, 22), "brillo"))
    serp = {(3, 4), (4, 4), (5, 4), (6, 4), (7, 4), (7, 5), (7, 6), (7, 7), (8, 7), (9, 7), (10, 7), (10, 8)}
    fruta = {(12, 11)}
    grupos = {"verde": [], "rojo": [], "apagado": []}
    for i in range(16):
        for j in range(16):
            x = -L / 2 + PASO / 2 + PASO * i
            s = S / 2 - L / 2 + PASO / 2 + PASO * j
            b = caja_pant(x, s, d - LED_T, d, 5, 5)
            k = "verde" if (i, j) in serp else ("rojo" if (i, j) in fruta else "apagado")
            grupos[k].append(b)
    pz.add_sueltos(grupos["verde"], "LED serpiente", aspecto("SED LED verde", (60, 230, 90)))
    pz.add_sueltos(grupos["rojo"], "LED fruta", aspecto("SED LED rojo", (255, 60, 50)))
    pz.add_sueltos(grupos["apagado"], "LED apagados", aspecto("SED LED blanco", (235, 235, 225)))
    d += MAT_T
    # soporte con 4 agujeros de paso y ventana para el cable
    sop = caja_pant(0, S / 2, d, d + SOP_T, L + 2 * SOP_MARGEN + 8, S - 8)
    hh = []
    for x in (-(L / 2 + 8), L / 2 + 8):
        for s in (12.0, S - 12.0):
            hh.append(cil(pant(x, s, d - 1), pant(x, s, d + SOP_T + 1), M3_PASO / 2))
    hh.append(caja_pant(0, 18, d - 1, d + SOP_T + 1, 14, 8))
    restar(sop, hh)
    pz.add(sop, "Soporte de la matriz (imprimir)", azul)
    # conector de la matriz (JST SM 3 pines) detras del soporte
    pz.add(caja_pant(0, 18, d + SOP_T, d + SOP_T + 6, 10, 6), "Conector JST matriz", aspecto("SED blanco", (240, 240, 235)))
    cuerpos = pz.fin()
    try:
        cuerpos[0].opacity = 0.35      # difusor semitransparente para ver la rejilla y los LED
    except Exception:
        pass
    return pz


def hacer_botones(raiz, ap_boton, ap_sop):
    pz = Pieza(raiz, "Pulsadores")
    negro = aspecto("SED negro", (25, 25, 25))
    metal = aspecto("SED metal", (190, 190, 195), "metal")
    colores = [aspecto("SED boton rojo", (220, 50, 40)), aspecto("SED boton amarillo", (240, 190, 20))]
    zc = H_B - T
    for n, (bx, by) in enumerate(BOTONES):
        zs = zc - SOP_BOT_BAJO          # cara de arriba del soporte
        sop = caja(bx - 7, bx + 7, by - BOT_TORR - 3.5, by + BOT_TORR + 3.5, zs - 2.5, zs)
        r = [caja(bx - 3.15, bx + 3.15, by - 3.15, by + 3.15, zs - 2, zs + 1)]
        for sy in (-1, 1):
            r.append(cil((bx, by + sy * BOT_TORR, zs + 1), (bx, by + sy * BOT_TORR, zs - 4), M3_PASO / 2))
        for sx in (-1, 1):
            for sy in (-1, 1):
                r.append(cil((bx + sx * 3.25, by + sy * 2.25, zs - 3), (bx + sx * 3.25, by + sy * 2.25, zs - 1), 0.6))
        restar(sop, r)
        pz.add(sop, f"Soporte tactil {n + 1} (imprimir)", ap_sop)
        # tactil 6x6: cuerpo de 3,5 + boton de 1,5
        zt = zs - 2
        pz.add(caja(bx - 3, bx + 3, by - 3, by + 3, zt, zt + 3.5), f"Tactil 6x6 {n + 1}", metal)
        pz.add(cil((bx, by, zt + 3.5), (bx, by, zt + 5), 1.75), f"Tactil boton {n + 1}", negro)
        # boton impreso: cabeza + pestana + vastago
        z_pest = zc - HOLG
        cab = cil((bx, by, z_pest), (bx, by, H_B + BOT_SOBRE), BOT_D / 2)
        pest = cil((bx, by, z_pest - 1.5), (bx, by, z_pest), BOT_PESTANA / 2)
        vas = cil((bx, by, zt + 5 + 0.3), (bx, by, z_pest - 1.5), 2.5)
        pz.add(unir([cab, pest, vas]), f"Boton {n + 1} (imprimir)", colores[n % 2])
    pz.fin()
    return pz


def hacer_pinzas_disco(raiz, ap):
    pz = Pieza(raiz, "Pinzas Discovery (imprimir)")
    z0 = T + DISCO_ALTO + DISCO[2]
    for n, (cx, cy, ox, oy) in enumerate(esquinas_disco()):
        px, py = cx + 2 * ox, cy + 2 * oy
        p = caja(px - 4, px + 4, py - 4, py + 4, z0, z0 + 2)
        p = unir([p, caja(min(px, cx - 2 * ox), max(px, cx - 2 * ox), min(py, cy - 2 * oy), max(py, cy - 2 * oy), z0, z0 + 2)])
        restar(p, [cil((px, py, z0 - 1), (px, py, z0 + 3), M3_PASO / 2)])
        pz.add(p, f"Pinza {n + 1}", ap)
    pz.fin()
    return pz


# ======================= ELECTRONICA =======================
def hacer_lcd(raiz):
    pz = Pieza(raiz, "LCD 1602 + I2C")
    verde = aspecto("SED PCB verde", (30, 120, 60), "brillo")
    azul_pcb = aspecto("SED PCB azul", (25, 60, 140))
    negro = aspecto("SED negro", (25, 25, 25))
    pantalla = aspecto("SED LCD azul", (60, 110, 200))
    oro = aspecto("SED pines", (200, 170, 80), "oro")
    pot = aspecto("SED potenciometro", (40, 90, 200))
    y_marco = T
    y_pcb = T + LCD_MARCO[2]
    pcb = caja(-LCD_PCB[0] / 2, LCD_PCB[0] / 2, y_pcb, y_pcb + LCD_PCB[2], LCD_Z - LCD_PCB[1] / 2, LCD_Z + LCD_PCB[1] / 2)
    r = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * LCD_AGUJ[0] / 2, LCD_Z + sz * LCD_AGUJ[1] / 2
            r.append(cil((x, y_pcb - 1, z), (x, y_pcb + 3, z), 1.6))
    restar(pcb, r)
    pz.add(pcb, "PCB LCD", verde)
    pz.add(caja(-LCD_MARCO[0] / 2, LCD_MARCO[0] / 2, y_marco, y_pcb, LCD_Z - LCD_MARCO[1] / 2, LCD_Z + LCD_MARCO[1] / 2), "Marco LCD", negro)
    pz.add(caja(-LCD_VISIBLE[0] / 2, LCD_VISIBLE[0] / 2, y_marco - 0.01, y_marco + 0.5, LCD_Z - LCD_VISIBLE[1] / 2, LCD_Z + LCD_VISIBLE[1] / 2), "Cristal LCD", pantalla)
    # tira de 16 pines (abajo, como en la foto) y modulo I2C detras
    zp = LCD_Z - LCD_PCB[1] / 2 + 2.5
    x_ini = -LCD_PCB[0] / 2 + 32.0
    pines = []
    for i in range(16):
        x = x_ini + 2.54 * i
        pines.append(caja(x - 0.32, x + 0.32, y_pcb - 2, y_pcb + LCD_PCB[2] + I2C_SEP + I2C_PCB[2] + 1, zp - 0.32, zp + 0.32))
    pz.add_sueltos(pines, "Pines LCD", oro)
    pz.add(caja(x_ini - 1.3, x_ini + 2.54 * 15 + 1.3, y_pcb + LCD_PCB[2], y_pcb + LCD_PCB[2] + 2.5, zp - 1.3, zp + 1.3), "Peine LCD", negro)
    yi = y_pcb + LCD_PCB[2] + I2C_SEP
    xi0 = x_ini - 1.5
    pz.add(caja(xi0, xi0 + I2C_PCB[0], yi, yi + I2C_PCB[2], zp - 2.5, zp - 2.5 + I2C_PCB[1]), "Modulo PCF8574", azul_pcb)
    pz.add(caja(xi0 + 3, xi0 + 13, yi + I2C_PCB[2], yi + I2C_PCB[2] + 5, zp + 6, zp + 15), "Potenciometro contraste", pot)
    pz.add(caja(xi0 + 16, xi0 + 26, yi + I2C_PCB[2], yi + I2C_PCB[2] + 2, zp + 3, zp + 10), "PCF8574 (chip)", negro)
    # 4 pines I2C saliendo por el lado +x
    xs = xi0 + I2C_PCB[0]
    pp = []
    for i in range(4):
        z = zp + 2 + 2.54 * i
        pp.append(caja(xs - 2, xs + 6, yi + 0.5, yi + 1.14, z - 0.32, z + 0.32))
    pz.add_sueltos(pp, "Pines I2C", oro)
    pz.fin()
    return pz, [(xs + 6, yi + 0.8, zp + 2 + 2.54 * i) for i in range(4)]   # GND VCC SDA SCL


def hacer_joystick(raiz):
    pz = Pieza(raiz, "Joystick HW-504")
    negro = aspecto("SED negro", (25, 25, 25))
    pcb_c = aspecto("SED PCB negro", (20, 20, 22))
    oro = aspecto("SED pines", (200, 170, 80), "oro")
    metal = aspecto("SED metal", (190, 190, 195), "metal")
    x0, y0 = JOY_XY
    zt = H_B - T - JOY_BAJO
    pcb = caja(x0 - JOY_PCB[0] / 2, x0 + JOY_PCB[0] / 2, y0 - JOY_PCB[1] / 2, y0 + JOY_PCB[1] / 2, zt - JOY_PCB[2], zt)
    r = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = x0 + sx * JOY_AGUJ[0] / 2, y0 + sy * JOY_AGUJ[1] / 2
            r.append(cil((x, y, zt - 3), (x, y, zt + 1), 1.6))
    restar(pcb, r)
    pz.add(pcb, "PCB joystick", pcb_c)
    pz.add(caja(x0 - 9, x0 + 9, y0 - 9, y0 + 9, zt, zt + 10), "Cardan", metal)
    dome_c = (x0, y0, zt + 10)
    pz.add(esfera(dome_c, 8), "Cupula", negro)
    pz.add(cil((x0, y0, zt + 10), (x0, y0, H_B + 9), 2.2), "Palanca", negro)
    pz.add(unir([cil((x0, y0, H_B + 4), (x0, y0, H_B + 12), JOY_CAP / 2), cil((x0, y0, H_B + 12), (x0, y0, H_B + 14), JOY_CAP / 2 - 1.5)]), "Capuchon tipo mando", negro)
    pins = []
    for i in range(5):
        x = x0 - 5.08 + 2.54 * i
        pins.append(caja(x - 0.32, x + 0.32, y0 + JOY_PCB[1] / 2 - 2, y0 + JOY_PCB[1] / 2 + 7, zt - 3.2, zt - 2.56))
    pz.add_sueltos(pins, "Pines joystick", oro)
    pz.add(caja(x0 - 6.35, x0 + 6.35, y0 + JOY_PCB[1] / 2 - 2, y0 + JOY_PCB[1] / 2 + 0.5, zt - 4.2, zt - 1.6), "Peine joystick", negro)
    pz.fin()
    yp = y0 + JOY_PCB[1] / 2 + 7
    return pz, [(x0 - 5.08 + 2.54 * i, yp, zt - 2.88) for i in range(5)]   # GND +V VRx VRy SW


def hacer_disco(raiz):
    pz = Pieza(raiz, "STM32F411E-DISCO")
    azul = aspecto("SED PCB Discovery", (30, 50, 120))
    negro = aspecto("SED negro", (25, 25, 25))
    oro = aspecto("SED pines", (200, 170, 80), "oro")
    metal = aspecto("SED metal", (190, 190, 195), "metal")
    azul_b = aspecto("SED boton azul", (40, 90, 220))
    x0, y0 = DISCO_X0, DISCO_Y0
    x1, y1 = x0 + DISCO[0], y0 + DISCO[1]
    zb = T + DISCO_ALTO
    zt = zb + DISCO[2]
    pz.add(caja(x0, x1, y0, y1, zb, zt), "PCB Discovery", azul)
    xm = (x0 + x1) / 2
    pz.add(caja(xm - 7, xm + 7, y0 + 38, y0 + 52, zt, zt + 1.4), "STM32F411 (LQFP100)", negro)
    pz.add(caja(xm + 4, xm + 11, y1 - 25, y1 - 18, zt, zt + 1.4), "ST-LINK (STM32F103)", negro)
    ux = disco_usb_x()
    pz.add(caja(ux - 3.85, ux + 3.85, y1 - 7.5, y1 + 1.5, zt, zt + 4), "USB mini ST-LINK", metal)
    pz.add(caja(xm + 12, xm + 20, y0 - 1, y0 + 5, zt, zt + 3), "USB micro (user)", metal)
    pz.add(caja(x0 + 12, x0 + 24, y0 - 2, y0 + 12, zt, zt + 6), "Jack de audio", negro)
    pz.add(cil((xm - 12, y0 + 28, zt), (xm - 12, y0 + 28, zt + 4), 1.8), "Boton USER", azul_b)
    pz.add(cil((xm - 12, y0 + 62, zt), (xm - 12, y0 + 62, zt + 4), 1.8), "Boton RESET", negro)
    # cabeceras P1 y P2: 2 x 25, arriba y abajo
    pines, plast = [], []
    cab = []
    for xe, sg in ((x0, 1), (x1, -1)):
        filas = [xe + sg * 3.0, xe + sg * (3.0 + 2.54)]
        plast.append(caja(min(filas) - 1.27, max(filas) + 1.27, y0 + 3, y0 + 3 + 25 * 2.54, zt, zt + 2.5))
        plast.append(caja(min(filas) - 1.27, max(filas) + 1.27, y0 + 3, y0 + 3 + 25 * 2.54, zb - 2.5, zb))
        for fx in filas:
            for i in range(25):
                y = y0 + 3 + 1.27 + 2.54 * i
                pines.append(caja(fx - 0.32, fx + 0.32, y - 0.32, y + 0.32, zb - 8.5, zt + 8.5))
                cab.append((fx, y, zt + 8.5))
    pz.add_sueltos(plast, "Cabeceras P1 P2", negro)
    pz.add_sueltos(pines, "Pines P1 P2", oro)
    pz.fin()
    return pz, cab


FILAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def hp(ref, dz=0.0):
    """Agujero de la placa perforada segun placa_snake_v1 (fila A al fondo, columna 1 a la izquierda)."""
    f, c = FILAS.index(ref[0]), int(ref[1:])
    x = PERF_X0 + (PERF[0] - 33 * 2.54) / 2 + (c - 1) * 2.54
    y = PERF_Y0 + PERF[1] - (PERF[1] - 25 * 2.54) / 2 - f * 2.54
    return (x, y, T + PERF_ALTO + PERF[2] + dz)


def hacer_perf(raiz):
    """Placa perforada con la disposicion de placa_snake_v1 (hojas de montaje)."""
    pz = Pieza(raiz, "Placa perforada")
    cobre = aspecto("SED placa perforada", (200, 140, 80))
    negro = aspecto("SED negro", (25, 25, 25))
    azul = aspecto("SED borna", (40, 110, 210))
    cond = aspecto("SED condensador", (30, 40, 90))
    resis = aspecto("SED resistencia", (220, 200, 150))
    oro = aspecto("SED pines", (200, 170, 80), "oro")
    ceram = aspecto("SED ceramico", (220, 160, 60))
    x0, y0 = PERF_X0, PERF_Y0
    zb = T + PERF_ALTO
    zt = zb + PERF[2]
    pcb = caja(x0, x0 + PERF[0], y0, y0 + PERF[1], zb, zt)
    restar(pcb, [cil((x, y, zb - 1), (x, y, zt + 1), 1.6) for (x, y) in agujeros_perf()])
    pz.add(pcb, "Placa perforada 90x70", cobre)
    # bornas (paso 5,08), entrada por el lado del fondo
    for nombre, (a_, b_) in (("Borna entrada 5 V", ("B4", "D4")), ("Borna salida matriz", ("B31", "D31"))):
        pa, pb = hp(a_), hp(b_)
        pz.add(caja(pa[0] - 3.8, pa[0] + 3.8, pb[1] - 2.5, pa[1] + 2.5, zt, zt + 10), nombre, azul)
    for nombre, ref in (("C1 470 uF", "B27"), ("C1b 470 uF", "B23")):
        p, q = hp(ref), hp("D" + ref[1:])
        pz.add(cil(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, zt), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, zt + 13), 4), nombre, cond)
    # U1 en zocalo: fila J (pines 14..8) y fila M (pines 1..7), columnas 11..17
    pj, pm, pf = hp("J11"), hp("M11"), hp("M17")
    pz.add(caja(pj[0] - 2.5, pf[0] + 2.5, pm[1] - 1.8, pj[1] + 1.8, zt, zt + 3), "Zocalo DIP-14", negro)
    pz.add(caja(pj[0] - 2.0, pf[0] + 2.0, pm[1] - 1.0, pj[1] + 1.0, zt + 3, zt + 6.5), "U1 74HCT125", negro)
    p, q = hp("G10"), hp("J10")
    pz.add(caja(p[0] - 2, p[0] + 2, q[1] + 0.5, p[1] - 0.5, zt, zt + 5), "C2 100 nF", ceram)
    p, q = hp("O13"), hp("S13")
    pz.add(cil((p[0], p[1] - 1.5, zt + 1.3), (q[0], q[1] + 1.5, zt + 1.3), 1.15), "R1 220", resis)
    p, q = hp("F21"), hp("F25")
    pz.add(cil((p[0] + 1.5, p[1], zt + 1.3), (q[0] - 1.5, q[1], zt + 1.3), 1.15), "R2 10k", resis)
    p = hp("K25")
    pz.add(cil(p, (p[0], p[1], zt + 4.5), 2.3), "Q1 NPN", negro)
    p, q = hp("R26"), hp("R30")
    pz.add(cil((p[0] + 1.5, p[1], zt + 1.0), (q[0] - 1.5, q[1], zt + 1.0), 1.0), "D1 1N4148", aspecto("SED diodo", (230, 120, 100)))
    # tiras de pines
    cab = {}
    pines = []
    for nombre, refs in (("CON_DISCO", ["H5", "H6", "H7", "H8"]), ("CON_LCD", ["H30", "H31"]),
                         ("CON_ZUMB", ["P26", "P27", "P28"]), ("PIN_DIN", ["S31"])):
        p, q = hp(refs[0]), hp(refs[-1])
        pz.add(caja(p[0] - 1.27, q[0] + 1.27, p[1] - 1.27, p[1] + 1.27, zt, zt + 2.5), nombre, negro)
        for r in refs:
            x, y, _ = hp(r)
            pines.append(caja(x - 0.32, x + 0.32, y - 0.32, y + 0.32, zb - 3, zt + 8.5))
            cab[r] = (x, y, zt + 8.5)
    pz.add_sueltos(pines, "Pines placa", oro)
    pz.fin()
    bornas = {"in+": add(hp("B4", 5), (0, 2.5, 0)), "in-": add(hp("D4", 5), (0, 7.5, 0)),
              "m+": add(hp("B31", 5), (0, 2.5, 0)), "m-": add(hp("D31", 5), (0, 7.5, 0))}
    return pz, cab, bornas


def hacer_zumbador(raiz):
    """KY-006 pegado al lateral izquierdo: zumbador contra la rejilla, pines hacia delante."""
    pz = Pieza(raiz, "Zumbador KY-006")
    negro = aspecto("SED negro", (25, 25, 25))
    pcb_c = aspecto("SED PCB negro", (20, 20, 22))
    oro = aspecto("SED pines", (200, 170, 80), "oro")
    xw = -(W / 2 - T)
    y, z = ZUMB_YZ
    pz.add(cil((xw, y, z), (xw + 8, y, z), 6), "Zumbador pasivo", negro)
    pcb = caja(xw + 8, xw + 8 + ZUMB_PCB[2], y - 6.5, y - 6.5 + ZUMB_PCB[0], z - ZUMB_PCB[1] / 2, z + ZUMB_PCB[1] / 2)
    restar(pcb, [cil((xw + 7, y + 9, z), (xw + 11, y + 9, z), 1.6)])
    pz.add(pcb, "PCB zumbador", pcb_c)
    pins, pts = [], []
    for i in range(3):          # S, +, - de arriba a abajo
        zz = z + 2.54 - 2.54 * i
        pins.append(caja(xw + 9.6, xw + 10.24, y - 11.5, y - 4.5, zz - 0.32, zz + 0.32))
        pts.append((xw + 9.9, y - 11.5, zz))
    pz.add_sueltos(pins, "Pines zumbador", oro)
    pz.fin()
    return pz, pts     # S + -


def hacer_panel(raiz):
    pz = Pieza(raiz, "Jack e interruptor")
    negro = aspecto("SED negro", (25, 25, 25))
    metal = aspecto("SED metal", (190, 190, 195), "metal")
    x, z, dj = JACK
    pz.add(cil((x, D + 2, z), (x, D - T - 14, z), dj / 2 - 0.2), "Jack DC 5,5 x 2,1", negro)
    pz.add(cil((x, D + 0.1, z), (x, D + 2.5, z), dj / 2 + 2), "Tuerca jack", metal)
    xi, zi, a, h = INTERR
    pz.add(caja(xi - a / 2, xi + a / 2, D - T - 14, D, zi - h / 2, zi + h / 2), "Interruptor KCD1", negro)
    pz.add(caja(xi - a / 2 - 1.5, xi + a / 2 + 1.5, D, D + 2, zi - h / 2 - 1.5, zi + h / 2 + 1.5), "Marco interruptor", negro)
    pz.fin()
    return pz, {"jack+": (x - 2, D - T - 14, z), "jack-": (x + 2, D - T - 14, z),
                "sw1": (xi - 2, D - T - 14, zi), "sw2": (xi + 2, D - T - 14, zi)}


# ======================= TORNILLOS =======================
def tornillo(p, dirv, largo):
    """p: apoyo de la cabeza; dirv: hacia dentro del material."""
    n = math.sqrt(sum(c * c for c in dirv))
    d = (dirv[0] / n, dirv[1] / n, dirv[2] / n)
    cab = cil(add(p, d, -2.2), p, 2.8)
    cana = cil(p, add(p, d, largo), 1.5)
    t = unir([cab, cana])
    # ranura en cruz
    a = (1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0)
    u = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    nu = math.sqrt(sum(c * c for c in u)); u = (u[0] / nu, u[1] / nu, u[2] / nu)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    c = add(p, d, -2.2)
    restar(t, [caja_or(c, u, v, 3.4, 0.8, 2.0), caja_or(c, v, u, 3.4, 0.8, 2.0)])
    return t


def hacer_tornillos(raiz):
    pz = Pieza(raiz, "Tornilleria")
    metal = aspecto("SED tornillo", (170, 170, 175), "metal")
    lista = {}

    def pon(nombre, p, d, largo):
        lista.setdefault(f"M3 x {largo:g}", []).append(nombre)
        pz.add(tornillo(p, d, largo), f"{nombre} M3x{largo:g}", metal)

    for sx in (-1, 1):
        for z in TAPA_Z:
            pon("Tapa", (sx * (W / 2 - T - 4.5), D, z), (0, -1, 0), 16)
    dsop = T + DIF_T + REJ_T + MAT_T + SOP_T
    for x in (-(L / 2 + 8), L / 2 + 8):
        for s in (12.0, S - 12.0):
            pon("Soporte matriz", pant(x, s, dsop), (0, -N_IN[1], -N_IN[2]), 16)
    for sx in (-1, 1):
        for sz in (-1, 1):
            pon("LCD", (sx * LCD_AGUJ[0] / 2, T + LCD_MARCO[2] + LCD_PCB[2], LCD_Z + sz * LCD_AGUJ[1] / 2), (0, -1, 0), 8)
    zt = H_B - T - JOY_BAJO - JOY_PCB[2]
    for sx in (-1, 1):
        for sy in (-1, 1):
            pon("Joystick", (JOY_XY[0] + sx * JOY_AGUJ[0] / 2, JOY_XY[1] + sy * JOY_AGUJ[1] / 2, zt), (0, 0, 1), 16)
    for (bx, by) in BOTONES:
        for sy in (-1, 1):
            pon("Soporte tactil", (bx, by + sy * BOT_TORR, H_B - T - SOP_BOT_BAJO - 2.5), (0, 0, 1), 16)
    z0 = T + DISCO_ALTO + DISCO[2] + 2
    for (cx, cy, ox, oy) in esquinas_disco():
        pon("Pinza Discovery", (cx + 2 * ox, cy + 2 * oy, z0), (0, 0, -1), 16)
    for (x, y) in agujeros_perf():
        pon("Placa perforada", (x, y, T + PERF_ALTO + PERF[2]), (0, 0, -1), 16)
    pon("Zumbador", (-(W / 2 - T) + 8 + ZUMB_PCB[2], ZUMB_YZ[0] + 9, ZUMB_YZ[1]), (-1, 0, 0), 10)
    pz.fin()
    return pz, lista


# ======================= CABLES =======================
COL_CABLE = {"rojo": (210, 40, 30), "negro": (30, 30, 30), "verde": (40, 160, 60), "amarillo": (230, 190, 30),
             "azul": (40, 90, 210), "naranja": (240, 130, 30), "blanco": (230, 230, 230), "morado": (130, 60, 170),
             "gris": (130, 130, 130), "marron": (120, 70, 30)}


class Cables:
    def __init__(self, raiz):
        occ = raiz.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        self.comp = occ.component
        self.comp.name = "Cables"
        self.n = 0
        self.fallos = []
        self.dupont = Pieza(raiz, "Conectores Dupont")

    def cable(self, nombre, pts, color, diam=1.6, dupont_ini=None, dupont_fin=None):
        """pts: puntos en mm. dupont_*: direccion del conector en ese extremo (None = sin conector)."""
        sk = self.comp.sketches.add(self.comp.xYConstructionPlane)
        sk.name = nombre
        sk.isComputeDeferred = True
        col = adsk.core.ObjectCollection.create()
        for p in pts:
            col.add(sk.modelToSketchSpace(P(*p)))
        spl = sk.sketchCurves.sketchFittedSplines.add(col)
        sk.isComputeDeferred = False
        try:
            path = self.comp.features.createPath(spl, False)
            inp = self.comp.features.pipeFeatures.createInput(path, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            inp.sectionSize = adsk.core.ValueInput.createByReal(diam * MM)
            pf = self.comp.features.pipeFeatures.add(inp)
            b = pf.bodies.item(0)
            b.name = nombre
            b.appearance = aspecto(f"SED cable {color}", COL_CABLE[color], "brillo")
        except Exception as e:
            self.fallos.append(f"{nombre}: {e}")
        sk.isLightBulbOn = False
        for extremo, dirc in ((pts[0], dupont_ini), (pts[-1], dupont_fin)):
            if dirc is not None:
                c = add(extremo, dirc, 7.0)
                a = (1, 0, 0) if abs(dirc[0]) < 0.9 else (0, 1, 0)
                self.dupont.add(caja_or(c, dirc, a, 14, 2.54, 2.54), f"Dupont {nombre}", aspecto("SED negro", (25, 25, 25)))
        self.n += 1


def hacer_cables(raiz, disco_pins, lcd_pins, joy_pins, perf_pins, bornas, zumb_pins, panel):
    """Cables segun placa_snake_v1. Los pines de la Discovery son ilustrativos (mapa de pines por hacer)."""
    cb = Cables(raiz)
    up = (0, 0, -1)
    SOBRE = 8.0     # el conector Dupont (14) queda apoyado en el plastico de la tira

    def pin_d(i):
        x, y, z = disco_pins[i]
        return (x, y, z + SOBRE)

    def pin_p(ref):
        x, y, z = perf_pins[ref]
        return (x, y, z + SOBRE)

    def arco(a, b, alto):
        return [a, add(a, (0, 0, 10)), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + alto), add(b, (0, 0, 10)), b]

    # alimentacion: jack y KCD1 -> BORNA_IN
    j1, j2, s1, s2 = panel["jack+"], panel["jack-"], panel["sw1"], panel["sw2"]
    bi, bg = bornas["in+"], bornas["in-"]
    cb.cable("Jack+ a interruptor", [j1, add(j1, (0, -6, 0)), add(s1, (0, -6, 0)), s1], "rojo", 1.8)
    cb.cable("Interruptor a borna +5V", [s2, add(s2, (0, -8, -4)), (25, 172, 45), add(bi, (0, 10, 6)), bi], "rojo", 1.8)
    cb.cable("Jack- a borna GND", [j2, add(j2, (0, -8, -4)), (25, 175, 38), add(bg, (0, 8, 6)), bg], "negro", 1.8)
    # matriz: BORNA_MAT (alimentacion gruesa) y PIN_DIN
    dm = T + DIF_T + REJ_T + MAT_T + SOP_T + 6
    m_ini = pant(0, 18, dm)
    m1, m2, m3 = add(m_ini, (-3, 0, 0)), m_ini, add(m_ini, (3, 0, 0))
    hacia = (0, N_IN[1], N_IN[2])
    bm, bmg = bornas["m+"], bornas["m-"]
    cb.cable("Matriz 5V", [bm, add(bm, (0, 8, 10)), (35, 160, 60), add(m1, hacia, 15), m1], "rojo", 2.4)
    cb.cable("Matriz GND", [bmg, add(bmg, (0, 8, 14)), (38, 158, 66), add(m3, hacia, 15), m3], "negro", 2.4)
    p_din = pin_p("S31")
    cb.cable("Matriz DIN", [p_din, add(p_din, (0, 0, 12)), (30, 135, 55), add(m2, hacia, 14), m2], "verde", 1.6, dupont_ini=up)
    # CON_DISCO: 5V, GND, DIN, BUZ
    for ref, idd, col, nom in (("H5", 99, "rojo", "5V"), ("H6", 97, "negro", "GND"), ("H7", 95, "amarillo", "DIN"), ("H8", 93, "naranja", "BUZ")):
        cb.cable(f"Placa {nom} a Discovery", arco(pin_p(ref), pin_d(idd), 14), col, 1.6, up, up)
    # LCD: VCC y GND desde CON_LCD; SDA y SCL desde la Discovery
    for k, (ref, col, nom) in enumerate((("H31", "negro", "GND"), ("H30", "rojo", "VCC"))):
        a = add(lcd_pins[k], (SOBRE, 0, 0))
        b = pin_p(ref)
        cb.cable(f"LCD {nom}", [a, add(a, (10, 0, 0)), (a[0] + 25, 60, 30), (b[0], b[1] - 25, b[2] + 15), add(b, (0, 0, 10)), b], col, 1.6, dupont_ini=(-1, 0, 0), dupont_fin=up)
    for k, (col, nom) in enumerate((("azul", "SDA"), ("morado", "SCL"))):
        a = add(lcd_pins[2 + k], (SOBRE, 0, 0))
        b = pin_d(5 + 2 * k)
        cb.cable(f"LCD {nom}", [a, add(a, (10, 0, 0)), (a[0] + 15, 45 + 3 * k, 32 + 2 * k), (b[0] + 6, b[1] - 20, 45), add(b, (0, 0, 12)), b], col, 1.6, dupont_ini=(-1, 0, 0), dupont_fin=up)
    # joystick -> Discovery
    for k, col in enumerate(["negro", "rojo", "naranja", "amarillo", "blanco"]):
        a = add(joy_pins[k], (0, SOBRE, 0))
        b = pin_d(20 + 2 * k)
        cb.cable(f"Joystick {['GND', '+V', 'VRx', 'VRy', 'SW'][k]}", [a, add(a, (0, 8, 0)), (a[0] + 2, a[1] + 20, 35 + k), add(b, (0, -10, 12)), b], col, 1.6, dupont_ini=(0, -1, 0), dupont_fin=up)
    # pulsadores -> Discovery
    for n, (bx, by) in enumerate(BOTONES):
        zs = H_B - T - SOP_BOT_BAJO - 3.5
        for k, col in enumerate(["verde", "negro"]):
            a = (bx - 3.25 + 6.5 * k, by + 2.25, zs)
            b = pin_d(51 + 2 * (2 * n + k))
            cb.cable(f"Pulsador {n + 1} {'senal' if k == 0 else 'GND'}", [a, add(a, (0, 0, -6)), (bx - 10, by + 30, 30), add(b, (0, -15, 12)), b], col, 1.4, dupont_fin=up)
    # zumbador: S y - a CON_ZUMB (el pin del medio no se usa)
    for k, (ref, col, nom) in ((0, ("P28", "marron", "S")), (2, ("P26", "negro", "-"))):
        a = add(zumb_pins[k], (0, -9.0, 0))
        b = pin_p(ref)
        cb.cable(f"Zumbador {nom}", [a, add(a, (0, -8, 0)), (a[0] + 30, a[1] - 15, 45), (b[0] - 15, b[1] + 5, b[2] + 15), add(b, (0, 0, 10)), b], col, 1.6, (0, 1, 0), up)
    cb.dupont.fin()
    return cb


# ======================= PRINCIPAL =======================
def run(context):
    global app, design, tbm
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        tbm = adsk.fusion.TemporaryBRepManager.get()
        raiz = design.rootComponent
        raiz.name = "Snake arcade SED G23"

        ap_cuerpo = aspecto("SED PLA gris", (205, 212, 222))
        ap_tapa = aspecto("SED PLA naranja", (240, 170, 80))
        ap_azul = aspecto("SED PLA azul", (70, 120, 180))
        ap_negro = aspecto("SED PLA negro", (30, 30, 32))

        pz_cuerpo, cuerpo = hacer_cuerpo(raiz, ap_cuerpo)
        pz_tapa = hacer_tapa(raiz, ap_tapa)
        hacer_pantalla(raiz)
        hacer_botones(raiz, None, ap_negro)
        hacer_pinzas_disco(raiz, ap_azul)
        _, lcd_pins = hacer_lcd(raiz)
        _, joy_pins = hacer_joystick(raiz)
        _, disco_pins = hacer_disco(raiz)
        _, perf_pins, bornas = hacer_perf(raiz)
        _, zumb_pins = hacer_zumbador(raiz)
        _, panel = hacer_panel(raiz)
        _, torn = hacer_tornillos(raiz)
        cb = hacer_cables(raiz, disco_pins, lcd_pins, joy_pins, perf_pins, bornas, zumb_pins, panel)

        try:
            app.activeViewport.fit()
        except Exception:
            pass

        msg = [f"Snake arcade: {W:.0f} x {D:.0f} x {H:.0f} mm (cama A1: 256)", "", "Tornilleria:"]
        for k, v in sorted(torn.items()):
            msg.append(f"  {k}: {len(v)}")
        msg.append(f"Cables: {cb.n}")
        if cb.fallos:
            msg.append("Cables que no se pudieron barrer:")
            msg += ["  " + f for f in cb.fallos]

        if EXPORTAR:
            carpeta = os.path.join(os.path.expanduser("~"), "Desktop", "SnakeSED_export")
            os.makedirs(carpeta, exist_ok=True)
            em = design.exportManager
            for occ in raiz.allOccurrences:
                for b in occ.component.bRepBodies:
                    if "imprimir" in occ.component.name.lower() or "imprimir" in b.name.lower():
                        nombre = b.name.split(" (")[0].replace(" ", "_")
                        em.execute(em.createSTLExportOptions(b, os.path.join(carpeta, nombre + ".stl")))
            em.execute(em.createSTEPExportOptions(os.path.join(carpeta, "snake_arcade.step"), raiz))
            msg.append(f"Exportado a {carpeta}")
        print("\n".join(msg))
        if MENSAJE:
            ui.messageBox("\n".join(msg), "SnakeSED")
    except Exception:
        if ui and MENSAJE:
            ui.messageBox("Error:\n{}".format(traceback.format_exc()))
        raise
