#!/usr/bin/env python3
"""法政大 2026 A方式（文・経営・人間環境）英語の解答・解説 HTML を生成する。
PDF 化: node build/render.js build/hosei.html hosei_2026_A_english_solution.pdf
"""
import html
import pathlib

from build import annotate_togi
from build_benjamin import EXTRA_CSS, fmt
from hosei_qa import QA
from hosei_text import PROBLEMS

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

    details = []
    for q in qa:
        opts = "".join(f"""
<div class="opt {vclass(v)}">
  <div class="oh"><span class="onum">{html.escape(n)}</span><span class="ov">{html.escape(v)}</span><span class="ot">{html.escape(t)}</span></div>
  <div class="where"><span class="wl">本文</span>{fmt(w)}</div>
  <div class="oe">{fmt(e)}</div>
</div>""" for n, t, v, w, e in q["opts"])
        details.append(f"""
<div class="qa2">
  <div class="qh2"><span class="qn">{pid}-{html.escape(q['q'])}</span>正解 <b>{html.escape(q['ans'])}</b></div>
  <div class="point"><span class="pl">着眼点</span>{fmt(q['point'])}</div>
  {opts}
  <div class="tip"><span class="pl">解法のコツ</span>{fmt(q['tip'])}</div>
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
