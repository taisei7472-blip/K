#!/usr/bin/env python3
"""法政大 2026 A方式（文・経営・人間環境）英語の解答・解説 HTML を生成する。
PDF 化: node build/render.js build/hosei.html hosei_2026_A_english_solution.pdf
"""
import html
import re
import pathlib

from build import annotate_togi
from build_benjamin import EXTRA_CSS, fmt
from hosei_qa import QA
from hosei_text import PROBLEMS
from hosei_iv_extra import EXTRA, TOGI_ADD, UNDERLINES

for _q in QA["IV"]:
    _q.update(EXTRA.get(_q["q"], {}))
_p4 = PROBLEMS[3]
_p4["underlines"] = UNDERLINES


def _refkey(ref):
    m = re.match(r"\[(\d+)\] 第(\d+)", ref)
    return (int(m.group(1)), int(m.group(2)))


_p4["togi"] = sorted(_p4["togi"] + TOGI_ADD, key=lambda t: _refkey(t[0]))

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "hosei.html"
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"
NOTE = {
    "I": "文学部・経営学部・人間環境学部 共通",
    "II": "文学部・経営学部・人間環境学部 共通",
    "III": "文学部・経営学部・人間環境学部 共通",
    "IV": "経営学部・人間環境学部のみ",
}


def vclass(v):
    if "○" in v or "正解" in v:
        return "ok"
    if "×" in v:
        return "ng"
    return "na"


def problem(p):
    pid, dialog = p["id"], p["id"] == "II"
    qa = QA[pid]
    rows = "".join(f"<tr><td class='qn'>{html.escape(q['q'])}</td><td class='an'>{html.escape(q['ans'])}</td><td>{html.escape(q['ans_text'])}</td></tr>" for q in qa)

    sums = "".join(f"""
<div class="lg">
  <div class="lg-h"><span class="plabel">{'発話 ' if dialog else ''}[{html.escape(l)}]</span><span class="role">{html.escape(r)}</span></div>
  <div class="lg-b"><p class="flow">{html.escape(s)}</p></div>
</div>""" for l, r, s in p["summaries"])

    sent = {}
    if not dialog:
        for label, ss in p["paras"]:
            for i, (e, j) in enumerate(ss, 1):
                sent[(int(label), i)] = (e, j)
    details = []
    for q in qa:
        oja = q.get("opt_ja", {})
        opts = "".join(f"""
<div class="opt {vclass(v)}">
  <div class="oh"><span class="onum">{html.escape(n)}</span><span class="ov">{html.escape(v)}</span><span class="ot">{html.escape(t)}</span></div>
  {f'<div class="oja">訳：{fmt(oja[n])}</div>' if n in oja else ''}
  <div class="where"><span class="wl">本文</span>{fmt(w)}</div>
  <div class="oe">{fmt(e)}</div>
</div>""" for n, t, v, w, e in q["opts"])
        details.append(f"""
<div class="qa2">
  <div class="qh2"><span class="qn">{pid}-{html.escape(q['q'])}</span>正解 <b>{html.escape(q['ans'])}</b></div>
  {f'<div class="stem"><div class="se">{html.escape(q["stem"])}</div><div class="sj">設問訳：{fmt(q["stem_ja"])}</div></div>' if q.get("stem") else ''}
  <div class="point"><span class="pl">着眼点</span>{fmt(q['point'])}</div>
  {('<div class="steps"><span class="pl">解き方の手順</span><ol>' + ''.join(f'<li>{fmt(x)}</li>' for x in q['steps']) + '</ol></div>') if q.get('steps') else ''}
  {('<div class="refs"><span class="pl">根拠となる本文（英文と訳）</span>' + ''.join(f'<div class="rf"><span class="rr">[{a}] 第{b}文</span><span class="re">{html.escape(sent[(a, b)][0])}</span><span class="rj">{sent[(a, b)][1]}</span></div>' for a, b in q['refs']) + '</div>') if q.get('refs') else ''}
  {opts}
  <div class="tip"><span class="pl">解法のコツ</span>{fmt(q['tip'])}</div>
  {('<div class="vocab"><span class="pl">語句</span>' + '　／　'.join(html.escape(x) for x in q['vocab']) + '</div>') if q.get('vocab') else ''}
</div>""")

    text = []
    for label, sents in p["paras"]:
        if dialog:
            en, ja = sents[0]
            who, line = en.split(": ", 1)
            text.append(f'<div class="bi"><div class="bl">{label}</div><div class="be"><b>{who}</b>: {html.escape(line)}</div><div class="bj">{ja}</div></div>')
        else:
            en = " ".join(f'<sup class="no">{CIRCLED[i]}</sup>{html.escape(e)}' for i, (e, _) in enumerate(sents))
            ja = "".join(f'<sup class="no">{CIRCLED[i]}</sup>{j}' for i, (_, j) in enumerate(sents))
            text.append(f'<div class="bi"><div class="bl">[{label}]</div><div class="be">{en}</div><div class="bj">{ja}</div></div>')

    togi = "".join(f"""
<div class="sent">
  <div class="sn">{i}</div>
  <div class="pattern">{html.escape(ref)}　{html.escape(pat)}</div>
  <div class="en togi">{annotate_togi(ann)}</div>
  <ul class="notes">{''.join(f'<li>{html.escape(x)}</li>' for x in notes)}</ul>
</div>""" for i, (ref, pat, ann, notes) in enumerate(p["togi"], 1))

    ul_sec = ""
    if p.get("underlines"):
        rows_ul = "".join(f"<tr><td class='qn'>{html.escape(a)}</td><td><div class='ue'>{html.escape(b)}</div><div class='uj'>{html.escape(c)}</div><div class='un'>{html.escape(e)}</div></td><td class='qn'>{html.escape(d)}</td></tr>" for a, b, c, d, e in p["underlines"])
        ul_sec = f"""
<section class="sec page">
  <h3>大問 {pid}　下線部の全和訳と語句（本文に出てくる順）</h3>
  <table class="answers ul"><thead><tr><th>下線</th><th>英文／和訳／ポイント</th><th>場所</th></tr></thead><tbody>{rows_ul}</tbody></table>
</section>"""
    return f"""
<section class="sec page">
  <h2><span class="num">{pid}</span>{html.escape(p['title'])}</h2>
  <p class="small">{NOTE[pid]}　／　出典：{html.escape(p['source'])}</p>
  <h3>解答一覧</h3>
  <table class="answers"><thead><tr><th>設問</th><th>正解</th><th>内容</th></tr></thead><tbody>{rows}</tbody></table>
  <h3>{'場面ごとの要約' if dialog else '段落ごとの要約'}</h3>
  {sums}
  <h3>全体の要旨と流れ</h3>
  <p class="summary">{html.escape(p['whole'])}</p>
</section>
{ul_sec}
<section class="sec page">
  <h3>大問 {pid}　設問解説（全選択肢）</h3>
  {''.join(details)}
</section>
<section class="sec page">
  <h3>大問 {pid}　本文と全訳（{'発話番号' if dialog else '段落番号・文番号'}つき）</h3>
  <p class="small">※ 空所には正解を入れてあります。解説の「{'発話n' if dialog else '[5] 第4文'}」はこの番号に対応します。</p>
  {''.join(text)}
</section>
<section class="sec page">
  <h3>大問 {pid}　文構造（設問に関わる文・重要構文）</h3>
  {togi}
</section>"""


def build():
    allrows = []
    for p in PROBLEMS:
        for q in QA[p["id"]]:
            allrows.append(f"<tr><td class='qn'>{p['id']}</td><td class='qn'>{html.escape(q['q'])}</td><td class='an'>{html.escape(q['ans'])}</td></tr>")
    half = (len(allrows) + 1) // 2
    head = "<thead><tr><th>大問</th><th>設問</th><th>正解</th></tr></thead>"
    demo = annotate_togi("{S|S} {Vt|V} {O|O} {M|M}")
    cover = f"""
<section class="sec">
  <h2><span class="num">★</span>全問の解答</h2>
  <div class="two">
    <table class="answers">{head}<tbody>{''.join(allrows[:half])}</tbody></table>
    <table class="answers">{head}<tbody>{''.join(allrows[half:])}</tbody></table>
  </div>
  <div class="legend togi" style="margin-top:4mm">
    <div><b>文構造の記号</b>（『英文読解戦略』プリントの表記）</div>
    <div>{demo}　主節：黄色＝S・V・O・C、緑色＝M。V の右下 i＝自動詞、t＝他動詞、受＝受身</div>
    <div>従属節：S'・V'・O'…（さらに内側は S''…）。<span class="gap">●</span>＝名詞の欠け・省略。準動詞の内側は (V)(O)(C)(M)</div>
    <div><span class="br">[ ]</span> 名詞のカタマリ　<span class="br">( )</span> 形容詞のカタマリ　<span class="br">&lt; &gt;</span> 副詞のカタマリ</div>
  </div>
</section>"""

    css = (HERE / "style.css").read_text(encoding="utf-8") + EXTRA_CSS + """
.two { display:flex; gap:5mm; } .two table { flex:1; }
.bi { margin:0 0 3.5mm; break-inside:avoid; }
.bl { font-weight:bold; font-family:"Liberation Serif",serif; font-size:11pt; }
.be { font-family:"Liberation Serif","DejaVu Serif",serif; font-size:11pt; line-height:1.8; text-align:justify; }
.bj { font-size:9.8pt; line-height:1.85; background:var(--soft); padding:1.5mm 2.5mm; margin-top:1mm; }
.lg-h { width:36mm; }
.oja { font-size:9.3pt; color:#333; margin:0.5mm 0 0.8mm 7mm; }
.stem { border:1px solid #bbb; padding:1.5mm 2.5mm; margin:1.5mm 0; background:#fafafa; }
.se { font-family:"Liberation Serif",serif; font-size:10.5pt; }
.sj { font-size:9.5pt; margin-top:0.8mm; }
.steps ol { margin:1mm 0 1mm 5mm; padding-left:4mm; font-size:9.6pt; line-height:1.7; }
.steps, .refs, .vocab { margin:1.5mm 0; }
.refs .rf { display:block; margin:0.8mm 0 1.2mm 2mm; padding-left:2mm; border-left:2px solid #c9a; }
.rr { font-weight:bold; font-size:8.8pt; margin-right:2mm; }
.re { font-family:"Liberation Serif",serif; font-size:10pt; display:block; }
.rj { font-size:9.2pt; color:#444; display:block; }
.vocab { font-size:9.3pt; }
table.ul td { vertical-align:top; }
.ue { font-family:"Liberation Serif",serif; font-size:10.5pt; font-weight:bold; }
.uj { font-size:10pt; color:#b00; margin:0.5mm 0; }
.un { font-size:9pt; color:#333; line-height:1.6; }
"""
    doc = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>法政大 2026 英語 解答・解説</title>
<style>{css}</style></head>
<body>
<header class="cover">
  <div class="kicker">法政大学 2026年度 文学部A方式I日程・経営学部A方式I日程・人間環境学部A方式　英語</div>
  <h1>英語 解答・解説<br><small>全選択肢の根拠・段落ごとの要約・全訳・文構造</small></h1>
  <ol class="toc">
    <li>[I] マンモス復活より今いる生き物を</li><li>[II] 会話文 The Mineola Twins</li>
    <li>[III] I, Human（AI と書くこと）</li><li>[IV] ブータンのマインドフルネス・シティ</li>
  </ol>
</header>
{cover}
{''.join(problem(p) for p in PROBLEMS)}
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    build()
