"""Recria as peças do StudAI em FreeCAD (medidas tiradas dos STL originais).

Uso:  QT_QPA_PLATFORM=offscreen freecad modelos-3d/cad/gerar_modelo.py
Produz studai.FCStd e um STEP por peça nesta pasta.
As quatro peças partilham as coordenadas de montagem.
"""
import os
import FreeCAD as App
import Part
import FreeCADGui as Gui

AQUI = os.path.dirname(os.path.abspath(__file__))
doc = App.newDocument("studai")

# ---------------------------------------------------------------- parâmetros
PARAMS = [
    ("x0", -2.25, "Caixa: face exterior oposta ao USB"),
    ("x1", 68.5, "Caixa: face exterior do lado USB"),
    ("larg", 53, "Caixa: largura exterior (Y)"),
    ("alt", 33.5, "Caixa: altura exterior (Z)"),
    ("raio", 1.5, "Caixa: raio dos cantos"),
    ("ix0", 0.6, "Caixa: face interior oposta ao USB"),
    ("ix1", 66.15, "Caixa: face interior do lado USB"),
    ("pary", 1.85, "Caixa: espessura das paredes laterais"),
    ("topo", 2, "Caixa: espessura do topo"),
    ("vent_d", 4, "Grelha: diâmetro dos furos"),
    ("vent_x", 32.25, "Grelha: centro do primeiro furo em X"),
    ("vent_px", 7.5, "Grelha: passo em X"),
    ("vent_py", 6.6667, "Grelha: passo em Y"),
    ("bx", 14.25, "Botão: centro X"),
    ("by", 26.5, "Botão: centro Y"),
    ("furo_r", 8.51, "Botão: raio do furo na caixa"),
    ("gola_r", 10.01, "Botão: raio exterior da gola"),
    ("botao_r", 8.31, "Botão: raio da peça"),
    ("botao_h", 11, "Botão: altura do corpo"),
    ("haste_h", 2, "Botão: altura da haste que prime o interruptor"),
    ("usb_y0", 17.5, "USB: início da abertura em Y"),
    ("usb_y1", 35.19, "USB: fim da abertura em Y"),
    ("usb_z0", 15, "USB: base da abertura"),
    ("usb_z1", 25, "USB: topo da abertura"),
    ("cordao_d", 5, "Furos laterais: diâmetro"),
    ("cordao_z", 24, "Furos laterais: altura do centro"),
    ("sx0", 1.5, "Suporte: X mínimo"),
    ("sx1", 66, "Suporte: X máximo"),
    ("sy0", 2, "Suporte: Y mínimo"),
    ("sy1", 51, "Suporte: Y máximo"),
    ("sh", 16.5, "Suporte: altura"),
    ("aba", 1.5, "Suporte: espessura do rebordo"),
    ("pcb_z", 13.5, "Suporte: altura do apoio da PCB"),
]
P = doc.addObject("Spreadsheet::Sheet", "P")
P.Label = "Parametros"
for i, (nome, v, desc) in enumerate(PARAMS, 1):
    P.set(f"A{i}", desc)
    P.set(f"B{i}", str(v))
    P.setAlias(f"B{i}", nome)
P.setColumnWidth("A", 330)
doc.recompute()
NOMES = {n for n, _, _ in PARAMS}


def ex(v):
    """Número ou expressão curta ('alt-topo') -> expressão FreeCAD."""
    import re
    return re.sub(r"[A-Za-z_]\w*", lambda m: "P." + m[0] if m[0] in NOMES else m[0], str(v))


def put(o, prop, v):
    if isinstance(v, str):
        o.setExpression(prop, ex(v))
    elif prop.startswith(".Placement.Base."):
        p = o.Placement
        setattr(p.Base, prop[-1], v)
        o.Placement = p
    else:
        setattr(o, prop, v)


def pos(o, x, y, z):
    for a, v in zip("xyz", (x, y, z)):
        put(o, f".Placement.Base.{a}", v)


def menos(b, a):
    return b - a if not (isinstance(a, str) or isinstance(b, str)) else f"({b})-({a})"


def box(nome, a, b):
    o = doc.addObject("Part::Box", nome)
    for prop, lo, hi in zip(("Length", "Width", "Height"), a, b):
        put(o, prop, menos(hi, lo))
    pos(o, *a)
    return o


def cil(nome, r, base, h, eixo="z"):
    o = doc.addObject("Part::Cylinder", nome)
    if eixo != "z":
        o.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), App.Vector(*{"x": (1, 0, 0), "y": (0, 1, 0)}[eixo]))
    put(o, "Radius", r)
    put(o, "Height", h)
    pos(o, *base)
    return o


def fuse(nome, objs):
    o = doc.addObject("Part::MultiFuse", nome)
    o.Shapes = objs
    return o


def cut(nome, a, b):
    o = doc.addObject("Part::Cut", nome)
    o.Base, o.Tool = a, b
    return o


def filete(nome, base, cond, r, expr=None):
    doc.recompute()
    o = doc.addObject("Part::Fillet", nome)
    o.Base = base
    o.Edges = [(i, r, r) for i, e in enumerate(base.Shape.Edges, 1) if cond(e)]
    return o


def direcao(e):
    d = e.Vertexes[1].Point - e.Vertexes[0].Point
    return max(range(3), key=lambda k: abs(d[k]))


def oblongo(nome, xa, xb, yc, r, z0, h):
    return fuse(nome, [
        cil(nome + "_a", r, (xa + r, yc, z0), h), cil(nome + "_b", r, (xb - r, yc, z0), h),
        box(nome + "_c", (xa + r, yc - r, z0), (xb - r, yc + r, f"{z0}+{h}"))])


def cunha(nome, x, sentido, y0, y1, z0, z1, prof, yr, zt0, zt1):
    """Tronco de pirâmide a sair do plano x, no sentido +1/-1."""
    o = doc.addObject("Part::Wedge", nome)
    # eixo local Y = profundidade; local X = Y global; local Z = Z global
    o.Xmin, o.Xmax, o.Zmin, o.Zmax, o.Ymin, o.Ymax = y0, y1, z0, z1, 0, prof
    o.X2min, o.X2max, o.Z2min, o.Z2max = y0 + yr, y1 - yr, zt0, zt1
    if sentido > 0:   # espelha em X rodando 180 graus em torno de Z e reposicionando
        o.Xmin, o.Xmax, o.X2min, o.X2max = -y1, -y0, -y1 + yr, -y0 - yr
        o.Placement = App.Placement(App.Vector(x, 0, 0), App.Rotation(App.Vector(0, 0, 1), -90))
    else:
        o.Placement = App.Placement(App.Vector(x, 0, 0), App.Rotation(App.Vector(0, 0, 1), 90))
    return o


CLIPES = ((3.18, 9.18), (43.83, 49.83))

# --------------------------------------------------------------------- caixa
bruto = box("caixa_bruto", ("x0", 0, 0), ("x1", "larg", "alt"))
ext = filete("caixa_cantos", bruto, lambda e: direcao(e) == 2 or min(v.Point.z for v in e.Vertexes) > 1, 1.5)
vazio = [box("caixa_interior", ("ix0", "pary", 0), ("ix1", "larg-pary", "alt-topo"))]
vazio.append(box("caixa_entalhe", (40, "larg-pary", 0), (50, "larg", 5)))
usb = box("caixa_usb_bruto", ("ix1", "usb_y0", "usb_z0"), ("x1", "usb_y1", "usb_z1"))
vazio.append(filete("caixa_usb", usb, lambda e: direcao(e) == 0, 2.5))
for i in range(5):
    for j in (-3, -2, -1, 1, 2, 3):
        vazio.append(cil(f"grelha_{i}_{j+3}", "vent_d/2",
                         (f"vent_x+{i}*vent_px", f"by+({j})*vent_py", "alt-topo"), "topo"))
vazio.append(oblongo("ranhura_aberta", 52.75, 64.25, 26.5, 2, "alt-topo", "topo"))
vazio.append(oblongo("ranhura_decorativa", 30.25, 49.25, 26.5, 2, "alt-0.5", "0.5"))
vazio.append(cil("furo_botao", "furo_r", ("bx", "by", "alt-topo"), "topo"))
vazio.append(cil("furo_lateral_x", "cordao_d/2", ("x0", 9.83, "cordao_z"), "ix0-x0", "x"))
vazio.append(cil("furo_lateral_y", "cordao_d/2", (9.78, 0, "cordao_z"), "pary", "y"))
casca = cut("caixa_casca", ext, fuse("caixa_vazios", vazio))
gola = cut("gola", cil("gola_ext", "gola_r", ("bx", "by", "alt-topo-8"), "8"),
           fuse("gola_vazios", [cil("gola_int", "furo_r", ("bx", "by", "alt-topo-8"), "8"),
                                box("gola_ranhura", ("bx-0.75", 16, "alt-topo-8"), ("bx+0.75", 18.4, "alt-topo"))]))
bolsos = fuse("clipes_bolsos", [box(f"clipe_bolso_{i}", ("ix1", a, 0), ("ix1+0.5", b, 2)) for i, (a, b) in enumerate(CLIPES)])
dentes = [cunha(f"clipe_{l}_{i}", x, s, a, b, 0, 2, .8, .8, .8, 1.2)
          for l, x, s in (("esq", .6, 1), ("dir", 66.65, -1)) for i, (a, b) in enumerate(CLIPES)]
caixa = fuse("caixa", [cut("caixa_com_bolsos", casca, bolsos), gola] + dentes)

# --------------------------------------------------------------- suporte PCB
sb = box("suporte_bruto", ("sx0", "sy0", 0), ("sx1", "sy1", "sh"))
sv = [
    box("rebordo_pcb", ("sx0+aba", "sy0+aba", "pcb_z"), ("sx1-aba", "sy1-aba", "sh")),
    box("poco_pcb", (8.85, 9.35, 10), (60.15, 43.65, "pcb_z")),
    box("passagem_1", (9, 19.5, 9), (39.75, 31.5, 10)),
    box("passagem_2", (18.5, 31.5, 9), (34.78, 38, 10)),
    box("topo_nervura", (61.11, 18.25, 9), (63.25, 32.75, 12)),
    box("vao_lateral_1", (4.5, "sy0", 1), (63.25, 8.39, 12)),
    box("vao_lateral_2", (4.5, 44.61, 1), (63, "sy1", 12)),
    box("vao_central_1", (4.5, 8.39, 1), (63.25, 17, 9)),
    box("vao_central_2", (4.5, 17, 1), (39.75, 34, 9)),
    box("vao_central_3", (39.75, 18.25, 1), (63.25, 32.75, 9)),
    box("vao_central_4", (4.5, 34, 1), (63, 44.61, 9)),
    box("janela_topo", ("sx0", 11.39, 1), (4.5, 41.61, 9)),
    box("fundo_ranhura", (41.25, 22.35, 0), (63.25, 28.65, 1)),
    box("fundo_cruz", (51.25, 18.25, .5), (54.25, 32.75, 1)),
]
for l, x, s in (("esq", 1.5, 1), ("dir", 66, -1)):
    for i, (a, b) in enumerate(((3.58, 8.78), (44.23, 49.42))):
        sv.append(cunha(f"encaixe_{l}_{i}", x, s, a, b, .4, 2.2, .6, .6, .98, 1.02))
suporte = fuse("suporte_pcb", [cut("suporte_cortado", sb, fuse("suporte_vazios", sv)),
                                box("fundo_ressalto", (54.25, 28.65, 0.9), (63.25, 32.75, 1.5))])

# --------------------------------------------------------------------- botão
bz = "alt-botao_h"
botao = fuse("botao", [
    cil("botao_corpo", "botao_r", ("bx-0.01", "by-0.06", bz), "botao_h"),
    cil("botao_haste", 2.305, ("bx-0.01", "by-0.06", bz + "-haste_h"), "haste_h"),
    box("botao_guia", ("bx-0.51", 15.63, bz + "-haste_h"), ("bx+0.49", "by-0.06", "alt-2.2"))])

# ----------------------------------------------------------------- tampa USB
tb = box("tampa_bruto", ("sx1", "usb_y0", "usb_z0"), ("x1", "usb_y1", "usb_z1"))
lg = box("lingueta_bruto", ("x1", 22.11, 19.6), ("x1+3", 30.58, 20.39))
tampa = fuse("tampa_usb", [
    filete("tampa_corpo", tb, lambda e: direcao(e) == 0, 2.5),
    filete("lingueta", lg, lambda e: direcao(e) == 2 and e.Vertexes[0].Point.x > 70, 1)])

doc.recompute()
erros = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
finais = {"caixa": caixa, "suporte-pcb": suporte, "botao": botao, "tampa-usb": tampa}
CORES = {"caixa": (.96, .72, .15), "suporte-pcb": (.25, .27, .3), "botao": (.9, .3, .2), "tampa-usb": (.25, .27, .3)}
log = open(os.environ.get("STUDAI_LOG", os.devnull), "w")
print("erros:", erros, file=log)
for n, o in finais.items():
    o.Label = n
    Part.export([o], os.path.join(AQUI, n + ".step"))
    print(n, "valido", o.Shape.isValid(), "solidos", len(o.Shape.Solids), "vol", round(o.Shape.Volume, 1), file=log)
    tmp = os.environ.get("STUDAI_STL")
    if tmp:
        import MeshPart
        MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=.01, AngularDeflection=.1).write(f"{tmp}/{n}.stl")
for o in doc.Objects:
    if o.ViewObject:
        o.ViewObject.Visibility = o in finais.values()
for n, o in finais.items():
    o.ViewObject.ShapeColor = CORES[n]
if Gui.ActiveDocument and Gui.ActiveDocument.ActiveView:
    Gui.ActiveDocument.ActiveView.viewIsometric()
doc.saveAs(os.path.join(AQUI, "studai.FCStd"))
log.close()
os._exit(0)
