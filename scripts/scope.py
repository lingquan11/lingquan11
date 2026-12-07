#!/usr/bin/env python3
"""把最近 N 天的 GitHub 贡献画成一块示波器屏幕（SVG）。

数据来源：
  1. 有 GITHUB_TOKEN 时走 GraphQL（GitHub Actions 里默认就有）；
  2. 否则解析 https://github.com/users/<user>/contributions 页面（本地预览用）。

用法：
  python3 scripts/scope.py --user lingquan11 --days 90 --out dist/scope.svg
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request

UA = "profile-scope-script"


# ---------------------------------------------------------------- 取数据
def fetch_graphql(user, token):
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": UA, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def fetch_html(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    id_to_date = {}
    for tag in re.findall(r"<td\b[^>]*>", page):
        date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        tid = re.search(r'\bid="([^"]+)"', tag)
        if date and tid:
            id_to_date[tid.group(1)] = date.group(1)
    counts = {}
    for target, text in re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if target in id_to_date:
            m = re.match(r"\s*(\d+)\s+contribution", text)
            counts[id_to_date[target]] = int(m.group(1)) if m else 0
    if not counts:
        raise RuntimeError("贡献日历页面里没有解析到数据")
    return counts


def load(user, days):
    token = os.environ.get("GITHUB_TOKEN")
    counts = None
    if token:
        try:
            counts = fetch_graphql(user, token)
        except Exception as e:  # noqa: BLE001
            print(f"GraphQL 失败，改用网页解析：{e}", file=sys.stderr)
    if counts is None:
        counts = fetch_html(user)
    last = max(dt.date.fromisoformat(d) for d in counts)
    series = []
    for i in range(days - 1, -1, -1):
        day = last - dt.timedelta(days=i)
        series.append((day, counts.get(day.isoformat(), 0)))
    return series


# ---------------------------------------------------------------- 画图
W, H = 860, 300
SX0, SY0, SX1, SY1 = 24, 50, 836, 244          # 屏幕区域
DIV_X, DIV_Y = 10, 8                            # 横向 10 格，纵向 8 格
C = dict(body="#161b22", edge="#30363d", screen="#04110a", grid="#1d3b2a", axis="#2c5a40",
         trace="#5dffa0", text="#b9f5d0", dim="#5f8a73", label="#8b949e", run="#3fb950", ch1="#5dffa0")


def nice_step(raw):
    """把每格对应的贡献数取整到 1/2/5×10^k。"""
    if raw <= 1:
        return 1
    exp = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 5, 10):
        if raw <= m * exp:
            return m * exp
    return 10 * exp


def render(user, series):
    n = len(series)
    vals = [v for _, v in series]
    total, vmax = sum(vals), max(vals)
    peak_day = series[vals.index(vmax)][0] if vmax else None
    active = sum(1 for v in vals if v > 0)
    per_div = nice_step(vmax / (DIV_Y - 1.5)) if vmax else 1
    sw, sh = SX1 - SX0, SY1 - SY0
    xs = [SX0 + i * sw / (n - 1) for i in range(n)]
    ys = [SY1 - v / (per_div * DIV_Y) * sh for v in vals]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    days_per_div = n / DIV_X
    updated = series[-1][0].isoformat()

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">',
         f'<title id="t">{user} 最近 {n} 天的每日贡献，画成示波器波形</title>',
         '<defs>',
         '<filter id="glow" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="2.6"/></filter>',
         f'<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{C["trace"]}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{C["trace"]}" stop-opacity="0.16"/></linearGradient>',
         f'<clipPath id="scr"><rect x="{SX0}" y="{SY0}" width="{sw}" height="{sh}"/></clipPath>',
         '</defs>',
         '<style>text{font-family:ui-monospace,SFMono-Regular,"JetBrains Mono",Menlo,Consolas,monospace}'
         '.cjk{font-family:-apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}</style>']

    # 机身
    o.append(f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="14" fill="{C["body"]}" stroke="{C["edge"]}" stroke-width="1.5"/>')

    # 顶栏
    o.append(f'<rect x="{SX0}" y="16" width="40" height="20" rx="4" fill="{C["ch1"]}"/>'
             f'<text x="{SX0+20}" y="30.5" text-anchor="middle" font-size="12" font-weight="700" fill="{C["screen"]}">CH1</text>')
    o.append(f'<text x="{SX0+52}" y="31" font-size="12.5" fill="{C["text"]}">{user}</text>'
             f'<text x="{SX0+52+len(user)*7.6+10}" y="31" class="cjk" font-size="12.5" fill="{C["label"]}">每日贡献 · 最近 {n} 天</text>')
    o.append(f'<text x="560" y="31" font-size="12" fill="{C["label"]}">{per_div:g}/div</text>'
             f'<text x="630" y="31" font-size="12" fill="{C["label"]}">{days_per_div:g}d/div</text>')
    o.append(f'<circle cx="730" cy="26.5" r="4" fill="{C["run"]}"><animate attributeName="opacity" values="1;.3;1" dur="1.2s" repeatCount="indefinite"/></circle>'
             f'<text x="739" y="31" font-size="12" font-weight="700" fill="{C["run"]}">RUN</text>'
             f'<text x="{SX1}" y="31" text-anchor="end" font-size="12" fill="{C["label"]}">Trig AUTO</text>')

    # 屏幕 + 网格
    o.append(f'<rect x="{SX0}" y="{SY0}" width="{sw}" height="{sh}" rx="4" fill="{C["screen"]}"/>')
    for i in range(1, DIV_X):
        x = SX0 + i * sw / DIV_X
        o.append(f'<line x1="{x:.1f}" y1="{SY0}" x2="{x:.1f}" y2="{SY1}" stroke="{C["grid"]}" stroke-dasharray="1 4"/>')
    for j in range(1, DIV_Y):
        y = SY0 + j * sh / DIV_Y
        o.append(f'<line x1="{SX0}" y1="{y:.1f}" x2="{SX1}" y2="{y:.1f}" stroke="{C["grid"]}" stroke-dasharray="1 4"/>')
    cx, cy = SX0 + sw / 2, SY0 + sh / 2
    o.append(f'<line x1="{cx}" y1="{SY0}" x2="{cx}" y2="{SY1}" stroke="{C["axis"]}"/>'
             f'<line x1="{SX0}" y1="{cy}" x2="{SX1}" y2="{cy}" stroke="{C["axis"]}"/>')
    for k in range(DIV_X * 5 + 1):
        x = SX0 + k * sw / (DIV_X * 5)
        o.append(f'<line x1="{x:.1f}" y1="{cy-3}" x2="{x:.1f}" y2="{cy+3}" stroke="{C["axis"]}"/>')
    for k in range(DIV_Y * 5 + 1):
        y = SY0 + k * sh / (DIV_Y * 5)
        o.append(f'<line x1="{cx-3}" y1="{y:.1f}" x2="{cx+3}" y2="{y:.1f}" stroke="{C["axis"]}"/>')

    # 月份刻度
    for (day, _), x in zip(series, xs):
        if day.day == 1:
            o.append(f'<line x1="{x:.1f}" y1="{SY1-14}" x2="{x:.1f}" y2="{SY1}" stroke="{C["dim"]}" stroke-opacity=".6"/>'
                     f'<text x="{x+4:.1f}" y="{SY1-5}" font-size="10" fill="{C["dim"]}">{day.year % 100:02d}-{day.month:02d}</text>')

    # 通道地线标记
    o.append(f'<path d="M{SX0-10} {SY1-5} l8 5 l-8 5 z" fill="{C["ch1"]}"/>'
             f'<text x="{SX0-9}" y="{SY1+3}" font-size="7" font-weight="700" fill="{C["screen"]}">1</text>')

    # 波形：辉光 + 本体，开场从左到右"扫"出来
    draw = '<animate attributeName="stroke-dashoffset" from="1" to="0" dur="2.6s" begin="0.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.2 1"/>'
    o.append(f'<g clip-path="url(#scr)">')
    o.append(f'<polyline points="{pts}" fill="none" stroke="{C["trace"]}" stroke-width="6" stroke-opacity="0.35" '
             f'stroke-linejoin="round" filter="url(#glow)" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">{draw}</polyline>')
    o.append(f'<polyline points="{pts}" fill="none" stroke="{C["trace"]}" stroke-width="1.8" stroke-linejoin="round" '
             f'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">{draw}</polyline>')
    # 扫描线
    o.append(f'<rect x="{SX0-60}" y="{SY0}" width="60" height="{sh}" fill="url(#scan)">'
             f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{sw+60} 0" dur="4s" begin="2.8s" repeatCount="indefinite"/></rect>')
    o.append('</g>')
    # 最新一天的亮点
    o.append(f'<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3.2" fill="{C["trace"]}" opacity="0">'
             f'<animate attributeName="opacity" values="0;1;.35;1" keyTimes="0;.1;.55;1" dur="1.4s" begin="2.8s" repeatCount="indefinite"/></circle>')
    # 峰值光标
    if vmax:
        px, py = xs[vals.index(vmax)], ys[vals.index(vmax)]
        o.append(f'<line x1="{SX0}" y1="{py:.1f}" x2="{SX1}" y2="{py:.1f}" stroke="#f2cc60" stroke-opacity=".55" stroke-dasharray="6 4"/>'
                 f'<text x="{SX1-6}" y="{py-5:.1f}" text-anchor="end" font-size="10.5" fill="#f2cc60">Vmax</text>')

    # 测量栏
    meas = [("Σ", f"{total}", "合计"),
            ("Vmax", f"{vmax}", f"峰值 {peak_day.month}/{peak_day.day}" if peak_day else "峰值"),
            ("Vavg", f"{total / n:.2f}", "日均"),
            ("Duty", f"{active / n * 100:.0f}%", "有提交的天数占比")]
    bx, bw, gap = SX0, 178, 8
    for i, (k, v, hint) in enumerate(meas):
        x = bx + i * (bw + gap)
        o.append(f'<rect x="{x}" y="254" width="{bw}" height="34" rx="5" fill="#0d1117" stroke="{C["edge"]}"/>'
                 f'<text x="{x+10}" y="275.5" font-size="11.5" fill="{C["label"]}">{k}</text>'
                 f'<text x="{x+52}" y="276" font-size="14" font-weight="700" fill="{C["text"]}">{v}</text>'
                 f'<text x="{x+bw-8}" y="275.5" text-anchor="end" class="cjk" font-size="10.5" fill="{C["dim"]}">{hint}</text>')
    o.append(f'<text x="{SX1}" y="269" text-anchor="end" class="cjk" font-size="10.5" fill="{C["dim"]}">每天自动更新</text>'
             f'<text x="{SX1}" y="284" text-anchor="end" font-size="10.5" fill="{C["dim"]}">{updated}</text>')
    o.append('</svg>')
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--user", required=True)
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--out", default="dist/scope.svg")
    a = ap.parse_args()
    series = load(a.user, a.days)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(render(a.user, series))
    vals = [v for _, v in series]
    print(f"wrote {a.out}: {len(series)} days, total={sum(vals)}, max={max(vals)}")


if __name__ == "__main__":
    main()
