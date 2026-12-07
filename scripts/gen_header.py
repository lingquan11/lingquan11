"""生成"七自由度机械臂抓起铭牌"头图 SVG（浅色/深色两版）。
侧视图：J2/J4/J6 为俯仰关节（圆形铰点），J1/J3/J5/J7 为旋转关节（环带）。
每一帧用两连杆逆运动学求解，夹爪始终竖直向下。"""
import math, os, sys

PALETTES = {
    "light": dict(rail="#d0d7de", body="#424a53", link="#57606a", accent="#0969da", plate="#f6f8fa",
                  plate_stroke="#d0d7de", text="#1f2328", muted="#656d76", shadow="#1f2328", ok="#1a7f37", pin="#ffffff"),
    "dark":  dict(rail="#30363d", body="#8b949e", link="#6e7681", accent="#58a6ff", plate="#161b22",
                  plate_stroke="#3d444d", text="#e6edf3", muted="#8b949e", shadow="#000000", ok="#3fb950", pin="#0d1117"),
}

L1, L2, L3 = 160.0, 150.0, 40.0          # 大臂、小臂、腕到抓取点
J2 = (200.0, 196.0)                        # 肩关节位置
X4, X6 = J2[0] + L1, J2[0] + L1 + L2       # 零位（全水平）时 J4、J6 的 x
DUR, BEGIN, N = "6.5s", "0.4s", 130

P0 = (330.0, 62.0)     # 待机
P1 = (470.0, 120.0)    # 铭牌上方
P2 = (470.0, 169.0)    # 抓取点（铭牌在地面）
P3 = (440.0, 100.0)    # 举起后
PH = dict(move=(0.04, 0.30), down=(0.32, 0.46), grip=(0.48, 0.56), lift=(0.58, 0.80), hold=0.82)
STATES = [("IDLE", 0.0, PH["move"][0]), ("MOVE", PH["move"][0], PH["down"][0]), ("DESCEND", PH["down"][0], PH["grip"][0]),
          ("GRIP", PH["grip"][0], PH["lift"][0]), ("LIFT", PH["lift"][0], PH["hold"]), ("HOLD", PH["hold"], 1.0)]

def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)

def seg(t, a, b):
    return ease((t - a) / (b - a))

def lerp(p, q, u):
    return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)

def grip_point(t):
    if t < PH["move"][1]:
        return lerp(P0, P1, seg(t, *PH["move"]))
    if t < PH["down"][1] or t < PH["lift"][0]:
        return lerp(P1, P2, seg(t, *PH["down"]))
    return lerp(P2, P3, seg(t, *PH["lift"]))

def jaw_open(t):          # 1 = 张开，0 = 闭合
    return 1.0 - seg(t, *PH["grip"])

def ik(g):
    x, y = g[0], g[1] - L3                 # 夹爪朝下，J6 在抓取点正上方
    dx, dy = x - J2[0], y - J2[1]
    c = (dx * dx + dy * dy - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    c = max(-1.0, min(1.0, c))
    best = None
    for s in (1, -1):                      # 选肘部朝上的解
        t4 = s * math.acos(c)
        p1 = math.atan2(dy, dx) - math.atan2(L2 * math.sin(t4), L1 + L2 * math.cos(t4))
        ey = J2[1] + L1 * math.sin(p1)
        if best is None or ey < best[0]:
            best = (ey, p1, t4)
    _, p1, t4 = best
    p2 = p1 + t4
    return p1, p2                           # 大臂、小臂的绝对角（SVG 坐标，顺时针为正）

def fk(p1, p2):
    j4 = (J2[0] + L1 * math.cos(p1), J2[1] + L1 * math.sin(p1))
    j6 = (j4[0] + L2 * math.cos(p2), j4[1] + L2 * math.sin(p2))
    return {
        "J3": (J2[0] + L1 / 2 * math.cos(p1), J2[1] + L1 / 2 * math.sin(p1)),
        "J4": j4,
        "J5": (j4[0] + L2 / 2 * math.cos(p2), j4[1] + L2 / 2 * math.sin(p2)),
        "J6": j6,
        "J7": (j6[0], j6[1] + 13),
    }

def q_deg(g):
    p1, p2 = ik(g)
    return [0, math.degrees(p1), 0, math.degrees(p2 - p1), 0, math.degrees(math.pi / 2 - p2), 0]

# ---------- 采样 ----------
times = [i / N for i in range(N + 1)]
frames = []
for t in times:
    g = grip_point(t)
    p1, p2 = ik(g)
    attached = t >= PH["lift"][0]
    plate = (g[0] - P2[0], g[1] - P2[1]) if attached else (0.0, 0.0)
    frames.append(dict(g=g, r2=math.degrees(p1), r4=math.degrees(p2 - p1), r6=math.degrees(math.pi / 2 - p2),
                       jaw=jaw_open(t), plate=plate, fk=fk(p1, p2)))
KT = ";".join(f"{t:.4f}".rstrip("0").rstrip(".") if t not in (0, 1) else str(int(t)) for t in times)
n1 = lambda v: f"{v:.1f}"

def anim_rotate(vals, cx, cy):
    v = ";".join(f"{n1(a)} {cx:g} {cy:g}" for a in vals)
    return (f'<animateTransform attributeName="transform" type="rotate" dur="{DUR}" begin="{BEGIN}" fill="freeze" '
            f'calcMode="linear" keyTimes="{KT}" values="{v}"/>')

def anim_translate(pts):
    v = ";".join(f"{n1(x)} {n1(y)}" for x, y in pts)
    return (f'<animateTransform attributeName="transform" type="translate" dur="{DUR}" begin="{BEGIN}" fill="freeze" '
            f'calcMode="linear" keyTimes="{KT}" values="{v}"/>')

def anim_attr(attr, vals):
    return (f'<animate attributeName="{attr}" dur="{DUR}" begin="{BEGIN}" fill="freeze" calcMode="linear" '
            f'keyTimes="{KT}" values="{";".join(n1(v) for v in vals)}"/>')

def discrete(vals, kts):
    return (f'<animate attributeName="opacity" dur="{DUR}" begin="{BEGIN}" fill="freeze" calcMode="discrete" '
            f'values="{";".join(vals)}" keyTimes="{";".join(kts)}"/>')

def build(c):
    f0 = frames[0]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 250" width="860" height="250" role="img" '
         'aria-labelledby="t"><title id="t">七自由度机械臂抓起写着 lingquan11 的铭牌</title>',
         '<style>.mono{font-family:ui-monospace,SFMono-Regular,"JetBrains Mono",Menlo,Consolas,monospace}'
         '.cjk{font-family:-apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC",sans-serif}</style>']

    # 地面 + 铭牌影子
    o.append(f'<line x1="40" y1="236.5" x2="660" y2="236.5" stroke="{c["rail"]}" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/>')
    o.append(f'<ellipse cx="{P2[0]}" cy="238" rx="175" ry="4" fill="{c["shadow"]}" opacity="0.14">'
             + anim_attr("cx", [P2[0] + fr["plate"][0] for fr in frames])
             + anim_attr("rx", [175 - 0.8 * (-fr["plate"][1]) for fr in frames])
             + anim_attr("opacity", [0.14 - 0.0013 * (-fr["plate"][1]) for fr in frames]) + '</ellipse>')

    # 铭牌（绝对坐标画在地面位置，按抓取点平移）
    gx, gy = P2
    o.append(f'<g transform="translate(0 0)">' + anim_translate([fr["plate"] for fr in frames]))
    o.append(f'<rect x="{gx-6}" y="{gy-9}" width="12" height="18" rx="2" fill="{c["body"]}"/>')
    o.append(f'<rect x="{gx-170}" y="{gy+9}" width="340" height="56" rx="10" fill="{c["plate"]}" stroke="{c["plate_stroke"]}" stroke-width="1.5"/>')
    for sx, sy in [(gx - 157, gy + 21), (gx + 157, gy + 21), (gx - 157, gy + 53), (gx + 157, gy + 53)]:
        o.append(f'<circle cx="{sx}" cy="{sy}" r="2.6" fill="none" stroke="{c["muted"]}" stroke-width="1.2"/>'
                 f'<line x1="{sx-1.6}" y1="{sy}" x2="{sx+1.6}" y2="{sy}" stroke="{c["muted"]}" stroke-width="1"/>')
    o.append(f'<text x="{gx}" y="{gy+48}" text-anchor="middle" class="mono" font-size="33" font-weight="700" letter-spacing="2" fill="{c["text"]}">lingquan11</text>')
    o.append('</g>')

    # 底座 + J1（旋转关节，环带）
    o.append(f'<rect x="150" y="226" width="100" height="10" rx="3" fill="{c["body"]}"/>')
    o.append(f'<rect x="176" y="200" width="48" height="27" rx="5" fill="{c["link"]}"/>')
    o.append(f'<rect x="174" y="210" width="52" height="7" rx="2" fill="{c["accent"]}"/>')

    # 机械臂：嵌套组 = 正运动学
    o.append(f'<g transform="rotate({n1(f0["r2"])} {J2[0]:g} {J2[1]:g})">' + anim_rotate([fr["r2"] for fr in frames], *J2))
    o.append(f'<rect x="{J2[0]-9}" y="{J2[1]-9}" width="{L1+18}" height="18" rx="9" fill="{c["link"]}"/>')
    o.append(f'<rect x="{J2[0]+L1/2-5}" y="{J2[1]-11}" width="10" height="22" rx="2" fill="{c["accent"]}"/>')   # J3
    o.append(f'<g transform="rotate({n1(f0["r4"])} {X4:g} {J2[1]:g})">' + anim_rotate([fr["r4"] for fr in frames], X4, J2[1]))
    o.append(f'<rect x="{X4-8}" y="{J2[1]-7.5}" width="{L2+16}" height="15" rx="7.5" fill="{c["link"]}"/>')
    o.append(f'<rect x="{X4+L2/2-4.5}" y="{J2[1]-9.5}" width="9" height="19" rx="2" fill="{c["accent"]}"/>')  # J5
    o.append(f'<g transform="rotate({n1(f0["r6"])} {X6:g} {J2[1]:g})">' + anim_rotate([fr["r6"] for fr in frames], X6, J2[1]))
    cy = J2[1]
    o.append(f'<rect x="{X6}" y="{cy-6}" width="18" height="12" rx="3" fill="{c["link"]}"/>')
    o.append(f'<rect x="{X6+10}" y="{cy-8}" width="6" height="16" rx="1.5" fill="{c["accent"]}"/>')              # J7
    o.append(f'<rect x="{X6+17}" y="{cy-14}" width="5" height="28" rx="2" fill="{c["body"]}"/>')                 # 掌
    for sign in (-1, 1):
        py = cy + sign * 11
        path = f"M{X6+20} {py} L{X6+38} {py} L{X6+46} {py - sign*2}"
        open_deg = 20 * sign
        o.append(f'<path d="{path}" fill="none" stroke="{c["body"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" '
                 f'transform="rotate({n1(open_deg * f0["jaw"])} {X6+20} {py})">'
                 + anim_rotate([open_deg * fr["jaw"] for fr in frames], X6 + 20, py) + '</path>')
    o.append(f'<circle cx="{X6}" cy="{cy}" r="7" fill="{c["pin"]}" stroke="{c["body"]}" stroke-width="2.5"/>')    # J6
    o.append('</g>')
    o.append(f'<circle cx="{X4}" cy="{cy}" r="8" fill="{c["pin"]}" stroke="{c["body"]}" stroke-width="2.5"/>')    # J4
    o.append('</g>')
    o.append(f'<circle cx="{J2[0]}" cy="{J2[1]}" r="10" fill="{c["pin"]}" stroke="{c["body"]}" stroke-width="3"/>')  # J2
    o.append('</g>')

    # 关节编号（跟随关节移动，文字不旋转）
    o.append(f'<text x="232" y="219" class="mono" font-size="10" fill="{c["muted"]}">J1</text>')
    o.append(f'<text x="{J2[0]-30}" y="{J2[1]+4}" class="mono" font-size="10" fill="{c["muted"]}">J2</text>')
    for j, (ox, oy) in {"J3": (-22, -6), "J4": (-8, -16), "J5": (4, -14), "J6": (12, -4), "J7": (14, 6)}.items():
        x0, y0 = frames[0]["fk"][j]
        pts = [(fr["fk"][j][0] - x0, fr["fk"][j][1] - y0) for fr in frames]
        o.append(f'<g>{anim_translate(pts)}<text x="{n1(x0+ox)}" y="{n1(y0+oy)}" class="mono" font-size="10" fill="{c["muted"]}">{j}</text></g>')

    # HUD：状态机 + 关节角
    o.append(f'<text x="676" y="40" class="mono" font-size="11" font-weight="700" letter-spacing="1.5" fill="{c["muted"]}">7-DOF ARM</text>')
    o.append(f'<circle cx="680" cy="58" r="3.2" fill="{c["ok"]}"><animate attributeName="opacity" values="1;0.25;1" dur="0.8s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="690" y="62" class="mono" font-size="12" fill="{c["muted"]}">fsm</text>')
    o.append(f'<text x="676" y="84" class="mono" font-size="11" fill="{c["muted"]}">joints</text>')
    for name, t0, t1 in STATES:
        q = q_deg(grip_point(t1 - 1e-6) if t1 < 1 else P3)
        if t0 == 0:
            vals, kts, init = ["1", "0"], ["0", f"{t1:.2f}"], "1"
        elif t1 == 1:
            vals, kts, init = ["0", "1"], ["0", f"{t0:.2f}"], "0"
        else:
            vals, kts, init = ["0", "1", "0"], ["0", f"{t0:.2f}", f"{t1:.2f}"], "0"
        color = c["ok"] if name == "HOLD" else c["accent"]
        o.append(f'<g opacity="{init}">{discrete(vals, kts)}')
        o.append(f'<text x="722" y="62" class="mono" font-size="12" font-weight="700" fill="{color}">{name}</text>')
        for i, v in enumerate(q):
            col, row = i // 4, i % 4
            x0, y0 = 676 + col * 80, 102 + row * 17
            o.append(f'<text x="{x0}" y="{y0}" class="mono" font-size="11" fill="{c["muted"]}">q{i+1}</text>'
                     f'<text x="{x0 + 56}" y="{y0}" text-anchor="end" class="mono" font-size="11" fill="{c["text"]}">{round(v):d}°</text>')
        o.append('</g>')

    # 举起后的提示
    o.append(f'<text x="{P3[0]}" y="207" text-anchor="middle" class="cjk" font-size="14" fill="{c["muted"]}" opacity="0">抓取成功 · 欢迎来逛 👋'
             f'<animate attributeName="opacity" dur="{DUR}" begin="{BEGIN}" fill="freeze" values="0;0;1;1" keyTimes="0;{PH["hold"]};0.97;1"/></text>')
    o.append('</svg>')
    return "\n".join(o)

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for mode, pal in PALETTES.items():
    p = os.path.join(out, f"header-{mode}.svg")
    open(p, "w", encoding="utf-8").write(build(pal))
    print("wrote", p, os.path.getsize(p), "bytes")
# 检查：抓取时 J6 到抓取点的可达性
for name, g in [("P0", P0), ("P1", P1), ("P2", P2), ("P3", P3)]:
    d = math.hypot(g[0] - J2[0], g[1] - L3 - J2[1])
    print(name, "reach", round(d, 1), "/", L1 + L2, "q", [round(v) for v in q_deg(g)])
