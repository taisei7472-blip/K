#!/usr/bin/env python3
"""英語長文 V（Benjamin）の解答・解説 HTML を生成する。
PDF 化: node build/render.js build/benjamin.html english_passage_V_benjamin_solution.pdf
"""
import html
import pathlib
import re

from build import annotate_togi, plain
from benjamin_qa import QA, REORDER
from benjamin_text import SENTS

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "benjamin.html"
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"


def fmt(s):
    """`英文` → 引用、**x** → 太字。"""
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r'<span class="q">\1</span>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s


def paras():
    out = []
    for label, *rest in SENTS:
        if not out or out[-1][0] != label:
            out.append((label, []))
        out[-1][1].append(rest)
    return out


LOGIC = [
    ("A", "導入：アウラと儀式",
     "芸術作品の唯一性は伝統と切り離せない → 伝統は変わりやすい（例：ヴィーナス像＝ギリシャ人には崇拝の対象／中世の聖職者には恐ろしい偶像）→ それでも両者とも作品の唯一性＝アウラと向き合った → 最古の芸術は儀式（呪術→宗教）に仕えた → 結論：「本物の」作品の唯一の価値は儀式に基盤をもつ。",
     "本文全体の出発点。キーワード uniqueness＝aura＝authentic と ritual を結びつける。"),
    ("B", "衰退と反動",
     "儀式的基盤は、最も非宗教的な「美の崇拝」の中にもなお残る → しかしルネサンス以降の世俗的な美の崇拝は、儀式的基盤の衰えを示していた → 写真（最初の革命的複製手段）の登場で、芸術は危機を感じた → 反動として「芸術のための芸術」→「純粋芸術」（社会的機能も題材による分類も否定）。",
     "[A] の「儀式的基盤」が時代とともに薄れていく過程。純粋芸術は危機に対する芸術側の“抵抗”として位置づけられる。"),
    ("C", "転換点：儀式から政治へ",
     "機械的複製は、世界史上初めて芸術を儀式への依存から解放する → 例：ネガから何枚でもプリントでき、「本物のプリント」は無意味 → 真正性の基準が当てはまらなくなった瞬間、芸術の機能全体が逆転 → 芸術の基盤は儀式から政治へ。",
     "本文の主張の核。「複製 → 真正性（＝アウラ）の消滅 → 機能の逆転」という因果。"),
    ("D", "2つの価値：礼拝的価値と展示的価値",
     "芸術作品の受け取られ方には正反対の2つの型がある：礼拝的価値／展示的価値 → 芸術は祭具から始まり、重要なのは「存在すること」で「見られること」ではなかった（例：洞窟の鹿＝呪術の道具、主に精霊のため）→ 礼拝的価値は作品が隠されていることを求める（例：聖職者しか近づけない神像、地上から見えない大聖堂の彫刻）→ 儀式から解放されると展示の機会が増える（例：運べる胸像 ↔ 定位置の神像、絵画 ↔ モザイク・フレスコ）。",
     "[C] の「儀式からの解放」を、礼拝的価値 → 展示的価値という対立軸で具体的に説明する段落。例が多いので、各例がどちらの価値の例かを整理して読む。"),
    ("E", "本質の変容（先史時代との対比）",
     "複製技術で展示への適性が高まり、両極間の重点の移動が、芸術の本質の変容に変わった → 先史時代：礼拝的価値の絶対的重視 → まず呪術の道具、芸術と認められたのは後から → 今日：展示的価値の絶対的重視 → まったく新しい機能をもつ創造物、芸術的機能はのちに付随的とみなされるかもしれない → その典型が写真と映画。",
     "「先史時代 ↔ 今日」の対比で、どちらも芸術的要素は二次的だと示す。量的変化（展示性の増大）が質的変化（本質の変容）になった、という主張。"),
    ("F", "礼拝的価値の最後の抵抗",
     "写真では展示的価値があらゆる面で礼拝的価値を押しのけ始める → しかし礼拝的価値は抵抗し、最後の防衛線＝人間の顔に退く → 初期写真の中心が肖像なのは偶然ではない：愛する人を偲ぶ崇拝が礼拝的価値の最後の避難所 → 初期写真の顔の表情に最後のアウラ（憂いを帯びた美）→ 人間が写真から退くと、展示的価値が初めて優位に立つ。",
     "[E] の「写真が新しい機能の典型」を受け、写真の内部でも礼拝的価値 → 展示的価値の移行が起きたことを示す。戦いの比喩（all along the line／resistance／position of defence／refuge）に注意。"),
    ("G", "結論：問うべきだった問い",
     "19世紀の「絵画か写真か」論争は今日見ると混乱している → しかしそれは論争の重要性をむしろ際立たせる：論争は歴史的変容の兆候で、両陣営ともその影響に気づいていなかった → 機械的複製が芸術を礼拝から切り離したとき、芸術の自律という考えは消えた → 「写真は芸術か」という無益な問いではなく、「写真の発明が芸術の本質そのものを変えたのではないか」こそが問うべき根本の問いだった。",
     "全体の結論。[B] の純粋芸術（芸術の自律）の崩壊と、[C]・[E] の「芸術の機能・本質の変容」を、写真論争の評価としてまとめる。"),
]


def build():
    parts = []
    P = paras()

    # --- 1. 解答 -------------------------------------------------------------
    rows = "".join(f"<tr><td class='qn'>{q['q']}</td><td class='an'>{q['ans']}</td><td>{html.escape(q['ans_text'])}</td></tr>" for q in QA)

    details = []
    for q in QA:
        if not q["opts"]:
            continue
        opts = []
        for num, text, verdict, where, expl in q["opts"]:
            cls = "ok" if ("○" in verdict or "正解" in verdict) else ("ng" if "×" in verdict else "na")
            opts.append(f"""
<div class="opt {cls}">
  <div class="oh"><span class="onum">{num}</span><span class="ov">{html.escape(verdict)}</span><span class="ot">{html.escape(text)}</span></div>
  <div class="where"><span class="wl">本文</span>{fmt(where)}</div>
  <div class="oe">{fmt(expl)}</div>
</div>""")
        details.append(f"""
<div class="qa2">
  <div class="qh2"><span class="qn">{q['q']}</span>正解 <b>{q['ans']}</b></div>
  <div class="point"><span class="pl">着眼点</span>{fmt(q['point'])}</div>
  {''.join(opts)}
  <div class="tip"><span class="pl">解法のコツ</span>{fmt(q['tip'])}</div>
</div>""")

    chips = "".join(f'<span class="chip"><i>{i + 1}</i>{html.escape(w)}<small>（{n}）</small></span>'
                    for i, (w, n) in enumerate(REORDER["order"]))
    steps = "".join(f"<li>{fmt(s)}</li>" for s in REORDER["steps"])
    reorder = f"""
<div class="qa2">
  <div class="qh2"><span class="qn">(48)(49)</span>正解 (48) <b>7</b>　(49) <b>1</b></div>
  <div class="point"><span class="pl">完成形</span>The primary question—whether the very <b class="q">invention of photography had not transformed the entire nature of art</b>—was not raised.（[G] 第6文）</div>
  <div class="chips">{chips}</div>
  <p class="small">3番目＝photography（7）、8番目＝entire（1）。語群：{html.escape('　'.join(REORDER['words']))}</p>
  <ol class="steps">{steps}</ol>
</div>"""

    # 完成本文（文番号つき）
    body = []
    for label, sents in P:
        txt = " ".join(f'<sup class="no">{CIRCLED[i]}</sup>{html.escape(plain(a))}' for i, (_, a, _, _) in enumerate(sents))
        body.append(f'<div class="para"><span class="plabel">[{label}]</span><p>{txt}</p></div>')

    parts.append(f"""
<section class="sec">
  <h2><span class="num">1</span>設問の解答と完成本文</h2>
  <h3>解答一覧</h3>
  <table class="answers"><thead><tr><th>設問</th><th>正解</th><th>内容</th></tr></thead><tbody>{rows}</tbody></table>
  <p class="small">※ 解説中の「[A] 第3文」などは、完成本文・全和訳の ①②… の番号と対応しています。<br>
  ※ 判定：<span class="tagok">○</span>正解（根拠と一致）　<span class="tagng">×</span>誤り（どこがずれているかを本文の該当箇所とともに説明）</p>
</section>
<section class="sec page">
  <h3>設問解説（全選択肢）</h3>
  {''.join(details)}
  {reorder}
</section>
<section class="sec page">
  <h3>完成本文（空所 X に正解を入れた本文・文番号つき）</h3>
  <div class="fulltext">{''.join(body)}</div>
</section>""")

    # --- 2. 全和訳 -----------------------------------------------------------
    tr = "".join(
        f'<div class="para"><span class="plabel">[{label}]</span><p>{"".join(f"<sup class=no>{CIRCLED[i]}</sup>{ja}" for i, (_, _, _, ja) in enumerate(sents))}</p></div>'
        for label, sents in P)
    parts.append(f"""
<section class="sec page">
  <h2><span class="num">2</span>全和訳</h2>
  <div class="translation">{tr}</div>
  <p class="small">※ cult value は「礼拝的価値」、exhibition value は「展示的価値」、aura は「アウラ」（作品が“いま・ここ”に一つしかないことから生まれる独特の雰囲気・権威）と訳しています。</p>
</section>""")

    # --- 3. 文構造 -----------------------------------------------------------
    blocks, prev, n = [], None, 0
    for label, sents in P:
        blocks.append(f'<h3 class="ph">段落 [{label}]</h3>')
        for i, (pattern, ann, notes, ja) in enumerate(sents):
            n += 1
            li = "".join(f"<li>{html.escape(x)}</li>" for x in notes)
            blocks.append(f"""
<div class="sent">
  <div class="sn">{n}</div>
  <div class="pattern">[{label}] 第{i + 1}文　{html.escape(pattern)}</div>
  <div class="en togi">{annotate_togi(ann)}</div>
  <ul class="notes">{li}</ul>
  <div class="ja"><span class="jt">訳</span>{ja}</div>
</div>""")
    demo = annotate_togi("{S|S} {Vt|V} {O|O} {M|M}")
    parts.append(f"""
<section class="sec page">
  <h2><span class="num">3</span>文構造（S・V・O・C 書き込み）</h2>
  <div class="legend togi">
    <div><b>記号の見方</b>（『英文読解戦略』プリントの表記に合わせています）</div>
    <div>{demo}　<b>主節（レベル①）</b>：黄色＝S・V・O・C（主役・中心・抽象）、緑色＝M（修飾語・具体・説明）。ラベルは丸囲み（tactics 001・037）</div>
    <div>V の右下：<b>i</b>＝自動詞（Vi）、<b>t</b>＝他動詞（Vt）、<b>受</b>＝受身（be＋p.p.）</div>
    <div><b>従属節（レベル②）</b>：S'・V'・O'・C'・M'（さらに内側は S''・V''…）。関係詞の内側で名詞が欠けている位置は <span class="gap">●</span>（S'欠・O'欠）</div>
    <div><b>準動詞（レベル③）</b>：ing・to do・p.p. の内側のミクロ文型は (S)(V)(O)(C)(M) で表す（tactics 034）</div>
    <div><span class="br">[ ]</span> 名詞のカタマリ　<span class="br">( )</span> 形容詞のカタマリ　<span class="br">&lt; &gt;</span> 副詞のカタマリ（tactics 037）</div>
    <div>仮S・真S：形式主語 It と真主語</div>
  </div>
  {''.join(blocks)}
</section>""")

    # --- 4. 論理展開 ---------------------------------------------------------
    rows_l = "".join(f"""
<div class="lg">
  <div class="lg-h"><span class="plabel">[{l}]</span><span class="role">{r}</span></div>
  <div class="lg-b"><p class="flow">{html.escape(f)}</p><p class="func">▶ {html.escape(fn)}</p></div>
</div>""" for l, r, f, fn in LOGIC)

    parts.append(f"""
<section class="sec page">
  <h2><span class="num">4</span>論理展開</h2>
  <h3>段落ごとの論理展開</h3>
  {rows_l}
</section>
<section class="sec page">
  <h3>全体の論理展開</h3>
  <div class="overview">
    <div class="block"><div class="bh">序論 [A]〜[B]　アウラと儀式、そしてその衰退</div>
      <p>芸術作品の唯一性（アウラ）は儀式に基盤をもつ [A]<br>→ その儀式的基盤はルネサンス以降衰え、写真の登場で危機に。芸術は「純粋芸術」で抵抗した [B]</p></div>
    <div class="arrow">▼</div>
    <div class="block"><div class="bh">本論① [C]　転換点</div>
      <p>機械的複製は芸術を儀式から解放し、真正性の基準を無意味にする<br>→ 芸術の機能全体が逆転し、基盤は儀式から政治へ</p></div>
    <div class="arrow">▼</div>
    <div class="block"><div class="bh">本論② [D]〜[F]　礼拝的価値 → 展示的価値</div>
      <p>芸術の2つの極：礼拝的価値（存在すること・隠されること）と展示的価値（見られること・運べること）[D]<br>→ 複製技術で展示性が増し、芸術の本質が変容。先史時代と同様、今日も芸術的機能は二次的になりうる [E]<br>→ 写真では礼拝的価値が人の顔（肖像）に最後の抵抗をするが、人が写真から消えると展示的価値が勝つ [F]</p></div>
    <div class="arrow">▼</div>
    <div class="block conclusion"><div class="bh">結論 [G]　問うべきだった問い</div>
      <p>「写真は芸術か」という19世紀の論争は的外れだった。<br>本当に問うべきは「写真の発明が芸術の本質そのものを変えたのではないか」である。</p></div>
  </div>
  <h3>要旨（150字程度）</h3>
  <p class="summary">芸術作品の唯一性すなわちアウラは、もともと儀式に基盤をもっていた。しかし写真に始まる機械的複製は真正性の基準を無意味にし、芸術を儀式から解放して、その基盤を政治へと移した。芸術の重心は礼拝的価値から展示的価値へ移り、芸術の本質そのものが変容した。ゆえに問うべきは写真が芸術か否かではなく、写真が芸術の本質を変えたか否かである。</p>
  <h3>読解のポイント</h3>
  <ul class="points">
    <li><b>言い換えグループ①（礼拝側）</b>：ritual＝cult＝ceremony／magic・religious・worship・spirits。設問では ritual ↔ ceremony（38）、cult ↔ ritual（47）、magic・spirits ↔ supernatural（42）と言い換えられる。</li>
    <li><b>言い換えグループ②（唯一性）</b>：uniqueness＝aura＝“authentic”＝unique value。複製によって失われるのはこのグループ。</li>
    <li><b>中心の対立軸</b>：cult value（礼拝的価値：存在すること・隠されること・定位置）↔ exhibition value（展示的価値：見られること・運べること・複製）。[D] の例はすべてどちらかの側に分類して読む。</li>
    <li><b>時間軸の対比</b>：先史時代（礼拝的価値が絶対 → 芸術は二次的）↔ 今日（展示的価値が絶対 → 芸術的機能は付随的）。In the same way が対比の目印（設問45）。</li>
    <li><b>however の3つの用法</b>：[A] 第4文 `, however,`（挿入＝しかし）／[B] 第1文 `however remote`（however＋形容詞＝どれほど〜でも）／[B] 第2文 文頭の `However`（しかし）。直後に形容詞・副詞が来るかで見分ける。</li>
    <li><b>譲歩 → 主張の型</b>：He <b>did</b> expose it …, <b>but</b> in the main …（[D] 第6文）。But cult value does not give way …（[F] 第2文）。主張は but の後ろにある。</li>
  </ul>
</section>""")

    css = (HERE / "style.css").read_text(encoding="utf-8") + EXTRA_CSS
    doc = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>英語長文 V 解答・解説</title>
<style>{css}</style></head>
<body>
<header class="cover">
  <div class="kicker">英語長文 V　Walter Benjamin “The Work of Art in the Age of Mechanical Reproduction”</div>
  <h1>複製技術時代の芸術作品<br><small>解答・全選択肢の解説・全訳・文構造・論理展開</small></h1>
  <ol class="toc">
    <li>設問の解答と完成本文</li><li>全和訳</li><li>文構造（S・V・O・C 書き込み）</li><li>論理展開（段落ごと・全体）</li>
  </ol>
</header>
{''.join(parts)}
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print("wrote", OUT)


EXTRA_CSS = """
.q { font-family:"Liberation Serif","DejaVu Serif",serif; font-style:italic; }
.small { font-size:9pt; color:#333; margin:2mm 0; }
.tagok, .tagng { display:inline-block; width:1.4em; text-align:center; color:#fff; border-radius:2px; margin-right:.2em; }
.tagok { background:#b3261e; } .tagng { background:#555; }
.qa2 { border:1px solid #999; padding:2.5mm 3.5mm; margin:0 0 4mm; }
.qh2 { font-weight:bold; font-size:11pt; border-bottom:1px solid var(--rule); padding-bottom:1mm; margin-bottom:1.5mm; break-after:avoid; }
.qh2 .qn { display:inline-block; background:var(--ink); color:#fff; padding:0 2mm; margin-right:2mm; border-radius:2px; }
.point, .tip { font-size:9.6pt; background:var(--soft); padding:1.5mm 2.5mm; margin:1mm 0 2mm; line-height:1.7; break-inside:avoid; }
.tip { margin:2mm 0 0; }
.pl { display:inline-block; font-size:8.3pt; font-weight:bold; border:1px solid var(--ink); padding:0 1.2mm; margin-right:2mm; line-height:1.45; background:#fff; }
.opt { border-left:3px solid #aaa; padding:1mm 0 1.2mm 3mm; margin:0 0 2mm; break-inside:avoid; }
.opt.ok { border-left-color:#b3261e; background:#fdf3f2; }
.opt.na { border-left-color:#1d4ed8; }
.oh { font-size:10pt; }
.onum { display:inline-block; width:1.5em; height:1.5em; line-height:1.4em; text-align:center; border:1px solid var(--ink); border-radius:50%; font-size:8.5pt; margin-right:1.5mm; }
.ov { display:inline-block; font-size:8.5pt; font-weight:bold; padding:0 1.5mm; margin-right:2mm; border-radius:2px; color:#fff; background:#555; }
.opt.ok .ov { background:#b3261e; }
.opt.na .ov { background:#1d4ed8; }
.ot { font-family:"Liberation Serif","DejaVu Serif",serif; font-size:10.5pt; }
.where { font-size:9.4pt; margin:.6mm 0 .3mm; line-height:1.6; }
.wl { display:inline-block; font-size:8pt; color:#fff; background:#15803d; padding:0 1.3mm; margin-right:1.5mm; border-radius:2px; line-height:1.5; }
.oe { font-size:9.6pt; line-height:1.7; }
.chips { margin:2mm 0 1mm; line-height:2.4; }
.chip { display:inline-block; border:1px solid var(--ink); padding:0 1.8mm; margin:0 1mm 1mm 0; font-family:"Liberation Serif",serif; font-size:10.5pt; line-height:1.6; }
.chip i { font-style:normal; font-family:"IPAPGothic",sans-serif; font-size:7.5pt; color:#fff; background:var(--ink); border-radius:50%; display:inline-block; width:1.5em; text-align:center; margin-right:1mm; }
.chip:nth-child(3), .chip:nth-child(8) { background:#fff1a6; }
.chip small { font-family:"IPAPGothic",sans-serif; font-size:7.5pt; color:#555; }
.steps { font-size:9.6pt; padding-left:1.3em; margin:1mm 0 0; line-height:1.7; }
.steps li { margin-bottom:1mm; }
sup.no { font-family:"IPAPGothic",sans-serif; font-size:7.5pt; color:#b3261e; margin:0 .15em 0 .3em; vertical-align:.45em; }
.pattern { margin-bottom:.5mm; }
"""

if __name__ == "__main__":
    build()
