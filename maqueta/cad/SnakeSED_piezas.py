# SnakeSED_piezas: piezas que faltan por imprimir del Snake (SED Grupo 23), v2 08-12-2026.
# v2: las torretas del joystick y de los pulsadores bajo la consola fallaron al imprimir. El joystick y
# los pulsadores van ahora en torres que llegan al suelo del cuerpo y se pegan; lo que quede de esas
# torretas se corta a ras de la consola.
# Crea un diseno nuevo con el cuerpo YA IMPRESO como referencia (geometria de SnakeSED v2, 03-12)
# y las piezas nuevas encajadas en el: marco de la matriz, soportes de los pulsadores + botones,
# soporte del joystick, tapa trasera y pinzas de la Discovery. Lleva tambien la matriz, el joystick,
# los tactiles y los tornillos para comprobar que todo encaja. Al final analiza interferencias.
# Uso: Utilidades > Complementos > Scripts y complementos > "+" > carpeta SnakeSED_piezas > Ejecutar.
# Ejes: Z arriba, Y del frente hacia atras, X a lo ancho (0 en el centro). Cotas en mm.

import adsk.core, adsk.fusion, traceback, math, os

# ======== CUERPO IMPRESO (v2 03-12): NO CAMBIAR, es lo que ya esta impreso ========
L = 160.0
T = 3.0
W = L + 40
S = L + 10
TILT = 25.0
H_B = 60.0
D_C = 75.0
VISERA = 14.0
D = L + 30
H = H_B + S * math.cos(math.radians(TILT)) + VISERA
HOLG = 0.3
TORR_MATRIZ = 14.0                 # alto de las torretas de la matriz (desde la cara interior de la pantalla)
TORR_MAT_XS = (-(L / 2 + 8), L / 2 + 8)
TORR_MAT_SS = (12.0, S - 12.0)
LCD_MARCO_T = 7.0
LCD_AGUJ = (75.0, 31.0)
LCD_VISIBLE = (64.5, 16.0)
LCD_Z = H_B / 2
JOY_XY = (-55.0, 48.0)
JOY_BAJO = 14.5                    # PCB del joystick: cara de arriba 14,5 mm bajo la consola
JOY_AGUJERO = 22.0
BOTONES = [(30.0, 40.0), (62.0, 52.0)]
BOT_D = 15.0
SOP_BOT_BAJO = 12.0
BOT_TORR = 14.0                    # paredes de la torre del pulsador a +-14 del centro
DISCO = (66.0, 97.0, 1.6)
DISCO_X0, DISCO_Y0 = -89.0, 83.0
DISCO_ALTO = 14.0
DISCO_USB_X = 33.0
PERF = (90.0, 70.0, 1.6)
PERF_X0, PERF_Y0 = -15.0, 95.0
PERF_ALTO = 13.0
PERF_AGUJ = 3.5
ZUMB_YZ = (164.0, 55.0)
TAPA_Z = (35.0, 120.0, 205.0)
JACK = (60.0, 40.0, 8.0)
INTERR = (60.0, 78.0, 13.0, 19.5)
M3_GUIA, M3_PASO = 2.5, 3.4

# ======== PIEZAS NUEVAS ========
# Marco de la matriz: una pieza = placa de 4 mm sobre las 4 torretas + anillo que aprieta la matriz
MARCO_T = 4.0                      # grosor de la placa
MARCO_BANDA = 30.0                 # ancho del marco (abertura central = L - 2 x 30 = 100 x 100)
MARCO_MEDIO_X = 93.0               # medio ancho de la placa (pared interior a 97)
MAT_T = 2.0                        # matriz flexible con los LED
CINTA = 1.0                        # cinta de doble cara entre matriz y anillo
# Joystick HW-504 medido por Ian (08-12): PCB 31 x 33, agujeros 20 x 27
JOY_PCB = (31.0, 33.0, 1.6)        # x, y, grosor (pines en el lado +y, hacia atras)
JOY_AGUJ = (20.0, 27.0)
JOY_CAP = 28.0
BASE_T = 2.5                       # grosor de la base de las torres (cara que se pega al suelo)
COL_R = 3.5                        # radio de las columnas de la torre del joystick
# Botones
BOT_SOBRE = 4.0
BOT_PESTANA = 20.0

EXPORTAR = False                   # True: STL de las piezas impresas en el escritorio
MENSAJE = True                     # ventana final con el resultado
# ======================================================

MM = 0.1
app = design = tbm = None
_scratch = None


def P(x, y, z):
    return adsk.core.Point3D.create(x * MM, y * MM, z * MM)


def Vc(x, y, z):
    v = adsk.core.Vector3D.create(x, y, z)
    v.normalize()
    return v


def add(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2])


def caja(x0, x1, y0, y1, z0, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vc(1, 0, 0), Vc(0, 1, 0),
                                                 abs(x1 - x0) * MM, abs(y1 - y0) * MM, abs(z1 - z0) * MM)
    return tbm.createBox(obb)


def caja_or(c, u, v, lu, lv, lw):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c), Vc(*u), Vc(*v), lu * MM, lv * MM, lw * MM))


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


def prisma_yz(pts, ancho):
    """Prisma de perfil (y, z) extruido simetrico en x. Devuelve un cuerpo temporal."""
    sk = _scratch.sketches.add(_scratch.yZConstructionPlane)
    lines = sk.sketchCurves.sketchLines
    q = [sk.modelToSketchSpace(P(0, y, z)) for (y, z) in pts]
    first = prev = lines.addByTwoPoints(q[0], q[1])
    for i in range(2, len(q)):
        prev = lines.addByTwoPoints(prev.endSketchPoint, q[i])
    lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)
    ext = _scratch.features.extrudeFeatures
    inp = ext.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    inp.setSymmetricExtent(adsk.core.ValueInput.createByReal(ancho * MM), True)
    f = ext.add(inp)
    t = tbm.copy(f.bodies.item(0))
    f.deleteMe()
    sk.deleteMe()
    return t


class Pieza:
    def __init__(self, padre, nombre):
        self.comp = padre.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
        self.comp.name = nombre
        self.cola = []

    def add(self, tb, nombre, ap):
        self.cola.append((tb, nombre, ap))

    def fin(self):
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
        return out


_aps = {}
BASES = {
    "plastico": (("Plastic - Matte (White)", "Plástico - Mate (blanco)", "Plastic - Glossy (White)", "Plástico - Brillante (blanco)"), ("Plastic", "Plástico")),
    "metal": (("Steel - Satin", "Acero - Satinado", "Aluminum - Satin", "Aluminio - Satinado"), ("Steel", "Acero")),
}


def aspecto(nombre, rgb, tipo="plastico"):
    if nombre in _aps:
        return _aps[nombre]
    ap = design.appearances.itemByName(nombre)
    if ap is None:
        bases, claves = BASES[tipo]
        libs = [app.materialLibraries.item(i) for i in range(app.materialLibraries.count)]
        libs = [l for l in libs if l.appearances.count > 0]
        src = None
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
                    if any(c in lib.appearances.item(j).name for c in claves):
                        src = lib.appearances.item(j)
                        break
                if src:
                    break
        if src is None:
            _aps[nombre] = None
            return None
        ap = design.appearances.addByCopy(src, nombre)
        if tipo == "plastico":
            cp = adsk.core.ColorProperty.cast(ap.appearanceProperties.itemByName("Color"))
            if cp:
                try:
                    cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
                except Exception:
                    pass
    _aps[nombre] = ap
    return ap


# ---------- geometria del cuerpo ----------
tr = math.radians(TILT)
P0, P1, P2 = (0.0, 0.0), (0.0, H_B), (D_C, H_B)
P3 = (D_C + S * math.sin(tr), H_B + S * math.cos(tr))
P4 = (P3[0] - VISERA, H)
PROF = [P0, P1, P2, P3, P4, (D, H), (D, 0.0)]
T_PAN = (0.0, math.sin(tr), math.cos(tr))
N_IN = (0.0, math.cos(tr), -math.sin(tr))


def pant(x, s, d):
    return (x, P2[0] + s * T_PAN[1] + d * N_IN[1], P2[1] + s * T_PAN[2] + d * N_IN[2])


def caja_pant(x, s, d0, d1, lx, ls):
    return caja_or(pant(x, s, (d0 + d1) / 2), (1, 0, 0), T_PAN, lx, ls, abs(d1 - d0))


def interseca(p, d1, q, d2):
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    a = ((q[0] - p[0]) * (-d2[1]) - (q[1] - p[1]) * (-d2[0])) / det
    return (p[0] + a * d1[0], p[1] + a * d1[1])


def perfil_interior():
    k = math.sqrt(0.5)
    fr = ((T, 0.0), (0.0, 1.0))
    co = ((0.0, H_B - T), (1.0, 0.0))
    pa = ((P2[0] + T * N_IN[1], P2[1] + T * N_IN[2]), (T_PAN[1], T_PAN[2]))
    vi = ((P3[0] + T * k, P3[1] + T * k), (-k, k))
    a, b, c = interseca(*fr, *co), interseca(*co, *pa), interseca(*pa, *vi)
    t_ = (H + 10 - c[1]) / k
    return [(T, T), a, b, c, (c[0] - k * t_, H + 10), (D + 10, H + 10), (D + 10, T)]


def y_visera_int(z):
    k = math.sqrt(0.5)
    return P3[0] + T * k - (z - (P3[1] + T * k))


def esquinas_disco():
    x0, y0, x1, y1 = DISCO_X0, DISCO_Y0, DISCO_X0 + DISCO[0], DISCO_Y0 + DISCO[1]
    return [(x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1)]


def agujeros_perf():
    a, x0, y0 = PERF_AGUJ, PERF_X0, PERF_Y0
    return [(x0 + a, y0 + a), (x0 + PERF[0] - a, y0 + a), (x0 + a, y0 + PERF[1] - a), (x0 + PERF[0] - a, y0 + PERF[1] - a)]


def cuerpo_impreso():
    """Misma geometria que hacer_cuerpo de SnakeSED v2 (lo impreso)."""
    c = prisma_yz(PROF, W)
    restar(c, [prisma_yz(perfil_interior(), W - 2 * T)])
    suma, resta = [], []
    for sg in (-1, 1):
        xw = sg * (W / 2 - T)
        for z in TAPA_Z:
            suma.append(caja(xw, xw - sg * 9, D - T - 14, D - T, z - 5, z + 5))
            resta.append(cil((sg * (W / 2 - T - 4.5), D - T + 1, z), (sg * (W / 2 - T - 4.5), D - T - 13, z), M3_GUIA / 2))
        suma.append(caja(xw, xw - sg * 3, y_visera_int(H - T) + 2, D - T - 15, H - T - 3, H - T))
    for x in TORR_MAT_XS:
        for s in TORR_MAT_SS:
            suma.append(cil(pant(x, s, T - 0.5), pant(x, s, T + TORR_MATRIZ), 4))
            resta.append(cil(pant(x, s, T + 1), pant(x, s, T + TORR_MATRIZ + 1), M3_GUIA / 2))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * LCD_AGUJ[0] / 2, LCD_Z + sz * LCD_AGUJ[1] / 2
            suma.append(cil((x, T - 0.5, z), (x, T + LCD_MARCO_T, z), 2.5))
            resta.append(cil((x, T + 0.8, z), (x, T + LCD_MARCO_T + 1, z), M3_GUIA / 2))
    # torretas del joystick y de los pulsadores bajo la consola: fallaron, se cortan a ras (no se modelan)
    for (cx, cy, ox, oy) in esquinas_disco():
        px, py = cx + 2 * ox, cy + 2 * oy
        suma.append(caja(px - 4, px + 4, py - 4, py + 4, T - 0.5, T + DISCO_ALTO + DISCO[2]))
        resta.append(caja(min(cx, cx - 3 * ox), max(cx, cx - 3 * ox), min(cy, cy - 3 * oy), max(cy, cy - 3 * oy), T + DISCO_ALTO, T + DISCO_ALTO + 5))
        resta.append(cil((px, py, T + DISCO_ALTO + DISCO[2] + 1), (px, py, 1.0), M3_GUIA / 2))
    for (x, y) in agujeros_perf():
        suma.append(cil((x, y, T - 0.5), (x, y, T + PERF_ALTO), 3.5))
        resta.append(cil((x, y, T + PERF_ALTO + 1), (x, y, 1.0), M3_GUIA / 2))
    zx, zy, zz = -(W / 2 - T), ZUMB_YZ[0] + 9.0, ZUMB_YZ[1]
    suma.append(cil((zx - 0.5, zy, zz), (zx + 8.0, zy, zz), 3))
    resta.append(cil((zx + 1, zy, zz), (zx + 9.5, zy, zz), M3_GUIA / 2))
    resta.append(caja_pant(0, S / 2, -1, T + 0.01, L, L))
    resta.append(caja(-LCD_VISIBLE[0] / 2 - 1, LCD_VISIBLE[0] / 2 + 1, -1, T + 1, LCD_Z - LCD_VISIBLE[1] / 2 - 1, LCD_Z + LCD_VISIBLE[1] / 2 + 1))
    resta.append(cil((JOY_XY[0], JOY_XY[1], H_B - T - 1), (JOY_XY[0], JOY_XY[1], H_B + 1), JOY_AGUJERO / 2))
    for (bx, by) in BOTONES:
        resta.append(cil((bx, by, H_B - T - 1), (bx, by, H_B + 1), BOT_D / 2 + HOLG))
    for i in range(3):
        for j in range(3):
            y, z = ZUMB_YZ[0] - 4.5 + 4.5 * i, ZUMB_YZ[1] - 4.5 + 4.5 * j
            resta.append(cil((-W / 2 - 1, y, z), (-W / 2 + T + 1, y, z), 1.5))
    unir([c, unir(suma)])
    restar(c, [unir(resta)])
    return c


# ======================= PIEZAS NUEVAS =======================
def marco_matriz():
    """Placa de 4 mm atornillada a las 4 torretas + anillo de 30 mm que lleva la matriz pegada
    con cinta de doble cara. La cara de los LED queda a ras de la cara interior de la pantalla."""
    d0 = T + TORR_MATRIZ                  # cara de las torretas
    s0, s1 = S / 2 - L / 2, S / 2 + L / 2  # la matriz ocupa lo mismo que la ventana
    ab = L - 2 * MARCO_BANDA               # abertura central (pasan los cables)
    placa = caja_pant(0, S / 2, d0, d0 + MARCO_T, 2 * MARCO_MEDIO_X, s1 - s0)
    anillo = caja_pant(0, S / 2, T + MAT_T + CINTA, d0 + 0.5, L, L)
    m = unir([placa, anillo])
    r = [caja_pant(0, S / 2, T, d0 + MARCO_T + 1, ab, ab)]
    for x in TORR_MAT_XS:
        for s in TORR_MAT_SS:
            r.append(cil(pant(x, s, d0 - 1), pant(x, s, d0 + MARCO_T + 1), M3_PASO / 2))
    restar(m, r)
    return m


def matriz_ref():
    return caja_pant(0, S / 2, T, T + MAT_T, L, L)



def torre_boton(bx, by):
    """Placa del tactil (misma altura que el soporte v1) sobre dos paredes que bajan al suelo.
    Base de 24 x 35 para pegar. Entre las paredes queda libre para las patas y los cables."""
    zs = H_B - T - SOP_BOT_BAJO
    y0, y1 = by - BOT_TORR - 3.5, by + BOT_TORR + 3.5
    partes = [caja(bx - 7, bx + 7, y0, y1, zs - 2.5, zs),
              caja(bx - 12, bx + 12, y0, y1, T, T + BASE_T)]
    for sy in (-1, 1):
        ya = by + sy * BOT_TORR
        partes.append(caja(bx - 7, bx + 7, min(ya - sy * 1.5, ya + sy * 3.5), max(ya - sy * 1.5, ya + sy * 3.5), T, zs - 2.5))
    t = unir(partes)
    r = [caja(bx - 3.15, bx + 3.15, by - 3.15, by + 3.15, zs - 2, zs + 1)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            r.append(cil((bx + sx * 3.25, by + sy * 2.25, zs - 3), (bx + sx * 3.25, by + sy * 2.25, zs - 1), 0.6))
    return restar(t, r)


def torre_joystick():
    """4 columnas en los agujeros reales del PCB (20 x 27) desde el suelo hasta debajo del PCB, unidas
    por dos paredes laterales que se quedan 7 mm por debajo del PCB (soldaduras) y una base para pegar.
    El PCB se atornilla arriba con 4 M3x10 antes de meter la torre en la caja."""
    x0, y0 = JOY_XY
    zt, zb = joy_z()
    ax, ay = JOY_AGUJ[0] / 2, JOY_AGUJ[1] / 2
    partes = [caja(x0 - ax - 12, x0 + ax + 12, y0 - ay - COL_R, y0 + ay + COL_R, T, T + BASE_T)]
    for sx in (-1, 1):
        partes.append(caja(x0 + sx * ax - 1.5, x0 + sx * ax + 1.5, y0 - ay, y0 + ay, T, zb - 7))
        for sy in (-1, 1):
            partes.append(cil((x0 + sx * ax, y0 + sy * ay, T), (x0 + sx * ax, y0 + sy * ay, zb), COL_R))
    t = unir(partes)
    r = [cil((x0 + sx * ax, y0 + sy * ay, zb - 12), (x0 + sx * ax, y0 + sy * ay, zb + 1), M3_GUIA / 2) for sx in (-1, 1) for sy in (-1, 1)]
    return restar(t, r)


def lcd_ref():
    """Volumen del LCD + modulo I2C + Dupont de sus 4 pines (de SnakeSED v2), para ver holguras."""
    return [caja(-40, 40, T + LCD_MARCO_T, T + LCD_MARCO_T + 1.6, LCD_Z - 18, LCD_Z + 18),
            caja(-9.5, 52, T + LCD_MARCO_T + 1.6, 22.4, 12, 31),
            caja(-6.5, 3.5, 22.4, 26.2, 20.5, 29.5)]


def boton(bx, by):
    zc = H_B - T
    zt = zc - SOP_BOT_BAJO - 2           # base del tactil
    z_pest = zc - HOLG
    return unir([cil((bx, by, z_pest), (bx, by, H_B + BOT_SOBRE), BOT_D / 2),
                 cil((bx, by, z_pest - 1.5), (bx, by, z_pest), BOT_PESTANA / 2),
                 cil((bx, by, zt + 5 + 0.3), (bx, by, z_pest - 1.5), 2.5)])


def tactil(bx, by):
    zt = H_B - T - SOP_BOT_BAJO - 2
    return unir([caja(bx - 3, bx + 3, by - 3, by + 3, zt, zt + 3.5), cil((bx, by, zt + 3.5), (bx, by, zt + 5), 1.75)])


def joy_z():
    zt = H_B - T - JOY_BAJO              # cara de arriba del PCB = fondo de las torretas
    return zt, zt - JOY_PCB[2]           # arriba, abajo del PCB



def joystick_ref():
    x0, y0 = JOY_XY
    zt, zb = joy_z()
    pcb = caja(x0 - JOY_PCB[0] / 2, x0 + JOY_PCB[0] / 2, y0 - JOY_PCB[1] / 2, y0 + JOY_PCB[1] / 2, zb, zt)
    restar(pcb, [cil((x0 + sx * JOY_AGUJ[0] / 2, y0 + sy * JOY_AGUJ[1] / 2, zb - 1), (x0 + sx * JOY_AGUJ[0] / 2, y0 + sy * JOY_AGUJ[1] / 2, zt + 1), 1.6)
                 for sx in (-1, 1) for sy in (-1, 1)])
    resto = unir([caja(x0 - 9, x0 + 9, y0 - 9, y0 + 9, zt, zt + 10), esfera((x0, y0, zt + 10), 8),
                  cil((x0, y0, zt + 10), (x0, y0, H_B + 9), 2.2),
                  cil((x0, y0, H_B + 4), (x0, y0, H_B + 12), JOY_CAP / 2), cil((x0, y0, H_B + 12), (x0, y0, H_B + 14), JOY_CAP / 2 - 1.5),
                  caja(x0 - 6.35, x0 + 6.35, y0 + JOY_PCB[1] / 2 - 2.5, y0 + JOY_PCB[1] / 2, zt, zt + 2.5)])
    return pcb, resto


def tapa():
    x0, x1 = -W / 2 + T + HOLG, W / 2 - T - HOLG
    tras = caja(x0, x1, D - T, D, T, H)
    ya, yb = y_visera_int(H) + HOLG, y_visera_int(H - T) + HOLG
    techo = caja(x0, x1, ya, D - T + 0.1, H - T, H)
    k = math.sqrt(0.5)
    restar(techo, [caja_or((0, (ya + yb) / 2 - 5 * k, H - T / 2 - 5 * k), (1, 0, 0), (0, -k, k), W, 30, 10)])
    t = unir([tras, techo])
    r = [cil((sx * (W / 2 - T - 4.5), D + 1, z), (sx * (W / 2 - T - 4.5), D - T - 1, z), M3_PASO / 2) for sx in (-1, 1) for z in TAPA_Z]
    r.append(cil((JACK[0], D + 1, JACK[1]), (JACK[0], D - T - 1, JACK[1]), JACK[2] / 2))
    r.append(caja(INTERR[0] - INTERR[2] / 2, INTERR[0] + INTERR[2] / 2, D - T - 1, D + 1, INTERR[1] - INTERR[3] / 2, INTERR[1] + INTERR[3] / 2))
    ux, zu = DISCO_X0 + DISCO_USB_X, T + DISCO_ALTO + DISCO[2] + 2
    r.append(caja(ux - 7, ux + 7, D - T - 1, D + 1, zu - 6, zu + 6))
    for i in range(9):
        x = -48 + 12 * i
        r.append(caja(x - 2, x + 2, D - T - 1, D + 1, H - 75, H - 25))
    return restar(t, r)


def pinza(cx, cy, ox, oy):
    z0 = T + DISCO_ALTO + DISCO[2]
    px, py = cx + 2 * ox, cy + 2 * oy
    p = unir([caja(px - 4, px + 4, py - 4, py + 4, z0, z0 + 2),
              caja(min(px, cx - 2 * ox), max(px, cx - 2 * ox), min(py, cy - 2 * oy), max(py, cy - 2 * oy), z0, z0 + 2)])
    return restar(p, [cil((px, py, z0 - 1), (px, py, z0 + 3), M3_PASO / 2)])


def tornillo(p, dirv, largo):
    n = math.sqrt(sum(c * c for c in dirv))
    d = (dirv[0] / n, dirv[1] / n, dirv[2] / n)
    t = unir([cil(add(p, d, -2.2), p, 2.8), cil(p, add(p, d, largo), 1.5)])
    a = (1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0)
    u = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    nu = math.sqrt(sum(c * c for c in u)); u = (u[0] / nu, u[1] / nu, u[2] / nu)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    c = add(p, d, -2.2)
    return restar(t, [caja_or(c, u, v, 3.4, 0.8, 2.0), caja_or(c, v, u, 3.4, 0.8, 2.0)])


def lista_tornillos():
    """(pieza, punto de apoyo de la cabeza, direccion hacia dentro, largo)."""
    L_ = []
    for sx in (-1, 1):
        for z in TAPA_Z:
            L_.append(("Tapa trasera", (sx * (W / 2 - T - 4.5), D, z), (0, -1, 0), 16))
    for x in TORR_MAT_XS:
        for s in TORR_MAT_SS:
            L_.append(("Marco matriz", pant(x, s, T + TORR_MATRIZ + MARCO_T), (0, -N_IN[1], -N_IN[2]), 16))
    zt, zb = joy_z()
    for sx in (-1, 1):
        for sy in (-1, 1):
            L_.append(("Torre joystick", (JOY_XY[0] + sx * JOY_AGUJ[0] / 2, JOY_XY[1] + sy * JOY_AGUJ[1] / 2, zt), (0, 0, -1), 10))
    for (cx, cy, ox, oy) in esquinas_disco():
        L_.append(("Pinza Discovery", (cx + 2 * ox, cy + 2 * oy, T + DISCO_ALTO + DISCO[2] + 2), (0, 0, -1), 16))
    return L_


def nombre_comp(b):
    return b.assemblyContext.component.name if b.assemblyContext else b.parentComponent.name


def run(context):
    global app, design, tbm, _scratch
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        tbm = adsk.fusion.TemporaryBRepManager.get()
        raiz = design.rootComponent
        try:
            raiz.name = "Snake SED G23 - piezas por imprimir"
        except Exception:
            pass
        _scratch = raiz.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component

        negro = aspecto("SED PLA negro", (35, 35, 38))
        gris = aspecto("SED cuerpo impreso", (150, 155, 165))
        verde = aspecto("SED matriz", (20, 90, 40))
        azul = aspecto("SED PCB azul", (25, 60, 140))
        metal = aspecto("SED tornillo", (170, 170, 175), "metal")
        rojo = aspecto("SED boton rojo", (220, 50, 40))
        amar = aspecto("SED boton amarillo", (240, 190, 20))

        pz = Pieza(raiz, "REFERENCIA cuerpo impreso (no imprimir)")
        pz.add(cuerpo_impreso(), "Cuerpo v2 impreso", gris)
        ref = pz.fin()
        try:
            ref[0].opacity = 0.45
        except Exception:
            pass

        pz = Pieza(raiz, "Marco matriz (imprimir)"); pz.add(marco_matriz(), "Marco matriz", negro); pz.fin()
        pz = Pieza(raiz, "Matriz 16x16 (referencia)"); pz.add(matriz_ref(), "Matriz", verde); pz.fin()
        for n, (bx, by) in enumerate(BOTONES):
            pz = Pieza(raiz, f"Torre pulsador {n + 1} (imprimir)"); pz.add(torre_boton(bx, by), f"Torre pulsador {n + 1}", negro); pz.fin()
            pz = Pieza(raiz, f"Boton {n + 1} (imprimir)"); pz.add(boton(bx, by), f"Boton {n + 1}", [rojo, amar][n]); pz.fin()
            pz = Pieza(raiz, f"Tactil {n + 1} (referencia)"); pz.add(tactil(bx, by), f"Tactil 6x6 {n + 1}", metal); pz.fin()
        pz = Pieza(raiz, "Torre joystick (imprimir)"); pz.add(torre_joystick(), "Torre joystick", negro); pz.fin()
        pz = Pieza(raiz, "LCD + I2C (referencia)")
        for i, b in enumerate(lcd_ref()):
            pz.add(b, f"LCD {i + 1}", azul)
        pz.fin()
        pcb, resto = joystick_ref()
        pz = Pieza(raiz, "Joystick HW-504 (referencia)"); pz.add(pcb, "PCB joystick", azul); pz.add(resto, "Cardan y capuchon", negro); pz.fin()
        pz = Pieza(raiz, "Tapa trasera (imprimir)"); pz.add(tapa(), "Tapa trasera", negro); pz.fin()
        pz = Pieza(raiz, "Pinzas Discovery (imprimir)")
        for i, e in enumerate(esquinas_disco()):
            pz.add(pinza(*e), f"Pinza {i + 1}", negro)
        pz.fin()
        pz = Pieza(raiz, "Tornillos (referencia)")
        tl = lista_tornillos()
        for (nom, p, d, lg) in tl:
            pz.add(tornillo(p, d, lg), f"{nom} M3x{lg}", metal)
        pz.fin()
        raiz.occurrences.item(0).deleteMe()   # componente auxiliar

        # interferencias
        col = adsk.core.ObjectCollection.create()
        for o in raiz.allOccurrences:
            for i in range(o.bRepBodies.count):
                col.add(o.bRepBodies.item(i))
        inp = design.createInterferenceInput(col)
        inp.areCoincidentFacesIncluded = False
        res = design.analyzeInterference(inp)
        rosca, choques = [], []
        for i in range(res.count):
            r = res.item(i)
            a, b = nombre_comp(r.entityOne), nombre_comp(r.entityTwo)
            try:
                vol = r.interferenceBody.volume * 1000
            except Exception:
                vol = -1
            par = f"{r.entityOne.name} / {r.entityTwo.name}: {vol:.1f} mm3"
            (rosca if ("Tornillos" in a or "Tornillos" in b) else choques).append(par)
        msg = [f"Piezas generadas. Interferencias: {len(choques)} choques, {len(rosca)} tornillos en su agujero (rosca, normal)."]
        msg += ["CHOQUE: " + c for c in choques]
        if EXPORTAR:
            carpeta = os.path.join(os.path.expanduser("~"), "Desktop", "SnakeSED_piezas_stl")
            os.makedirs(carpeta, exist_ok=True)
            em = design.exportManager
            for o in raiz.allOccurrences:
                if "(imprimir)" in o.component.name:
                    for i in range(o.component.bRepBodies.count):
                        b = o.component.bRepBodies.item(i)
                        em.execute(em.createSTLExportOptions(b, os.path.join(carpeta, b.name.replace(" ", "_") + ".stl")))
            msg.append("STL en " + carpeta)
        print("\n".join(msg))
        app.activeViewport.fit()
        if MENSAJE:
            ui.messageBox("\n".join(msg), "SnakeSED piezas")
    except Exception:
        if ui and MENSAJE:
            ui.messageBox("Error:\n" + traceback.format_exc())
        raise
