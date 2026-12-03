#!/usr/bin/env python3
"""早稲田・教育 2023 II（表情と感情）の解答・解説 HTML を生成する。
PDF 化: node build/render.js build/emotion.html waseda_edu_2023_II_solution.pdf
"""
import html
import pathlib

from build import annotate_togi, plain
from build_benjamin import EXTRA_CSS, fmt
from emotion_qa import GUESS, ORDER, QA
from emotion_text import SENTS

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "emotion.html"
CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"


def paras():
    out = []
    for label, *rest in SENTS:
        if not out or out[-1][0] != label:
            out.append((label, []))
        out[-1][1].append(rest)
    return out


LOGIC = [
    ("1", "問題提起①：普遍派", "表情は感情を伝えるか？ → 論争中 → 普遍派：世界中で同じ表情（微笑み＝幸せ、しかめ面＝怒り…）→ 多数の研究とダーウィン『表情』を根拠に、普遍的な表情は自然選択で進化したと主張。",
     "Some experts の立場を紹介。最後の「ダーウィン・自然選択」は [13] で覆される伏線。"),
    ("2", "問題提起②：多様派", "反対派：表情は多様すぎて普遍的な信号になりえない（憎しみで微笑む、喜びでしかめ面、メラネシアでは目を見開く顔＝攻撃）→ 普遍的とされる表情は文化的固定観念にすぎない → 両派ともばらつきは認める。争点は「感情を見抜けるほどの一様性があるか」。",
     "Other scientists の立場。争点（uniformity があるか）が明示され、[18] の結論（Variety, not uniformity）で回収される。"),
    ("3", "論争の重要性", "論争は学問上の話にとどまらない → 例：AI 面接で不採用／法廷で反省の色なしと重い判決／幼稚園での表情の固定観念教育／自閉症の子どもには役立たない。",
     "主題文（第1文）＋具体例4つ。「表情＝感情」という前提が社会で使われていることの危うさ。"),
    ("4", "転換と予告", "どちらが正しいか？ → 答えには「知らずに関わった医師」「科学上の誤り」「ダーウィンの著作の1世紀にわたる誤解」が関わる → 皮肉にもダーウィン自身の観察が解決策になる。",
     "以降の構成の予告：医師 [5]〜[6] → 誤り [7]〜[13] → 誤解 [14]〜[15] → 解決 [16]〜[18]。"),
    ("5", "誤りの源①：デュシェンヌ", "普遍的表情という前提の源はデュシェンヌの写真 → 顔の筋肉を電気で刺激して収縮を撮影。",
     "an unwitting physician の正体。"),
    ("6", "ダーウィンへの影響と通説", "写真に触発されダーウィンが「表情は感情の普遍的なしるし」と提唱 → 通説：ダーウィンは生得的・普遍的・動物と共有の表情を発見した → 表情は信号システムだという話になった。",
     "「通説（the way the story is usually told）」の紹介。筆者の考えではない。"),
    ("7", "反論：ダーウィンは間違い", "そう思われるだけ → 圧倒的証拠でダーウィンは誤り → 表情は大きくばらつく（怒りでしかめ面は35％のみ／しかめ面は集中・ガスでも）→ どの感情・どの指標でも同様。",
     "a scientific error の中身。データによる反証。"),
    ("8", "感情 AI への批判", "だから感情 AI は感情を検出していない（物理的信号を検出しているだけ）→ 動きと意味の混同は西洋文化・科学に根づく → 例：600万本の動画研究でラベルが感情語だけ／本人の感情を確かめる方法なし。",
     "[7] の帰結を AI に当てはめる。"),
    ("9", "文脈の重要性", "顔は脳が取り込む多くの文脈情報の一つにすぎない → 同じしかめ顔でも単独なら痛み、ゴールのランナーなら勝利 → 顔は他の信号より弱い手がかり。",
     "[3] の disembodied faces（文脈のない顔）の問題点の説明にもなっている。"),
    ("10", "誤りの原因：本質主義", "『表情』は、感情の事例に共通の不変の本質があると示唆 → 科学者はさまざまな本質を提案 → 本質主義は直感的で有害（存在しないことを証明できない）→ 見つからなくても信じ続け、道具が不十分だと正当化する。",
     "誤りの根本原因を「本質主義」と名指しする。これが conundrum（難問）。"),
    ("11", "解決策：『種の起源』", "難問の解決策は『種の起源』に → 生物学を本質主義から解放 → 以前：種には神が創った理想形と本質（ドッグショー型）→ Origin：種は本質をもたない多様な個体の集団、ばらつきは誤りではなく自然選択の材料 → しかし感情についてはダーウィン自身が本質主義のとりこに。",
     "[4] の Ironically, his own observations の回収。ダーウィンの「正しい面（Origin）」と「誤った面（Expression）」の対比。"),
    ("12", "本質主義の弊害の例", "本質主義のせいでダーウィンはばかげた考えに（感情の乱れで縮れ毛、昆虫が体をこすり合わせて感情表現）。",
     "[11] 最終文の具体例。"),
    ("13", "AI 開発者への批判と『表情』の実際", "本質主義は AI 開発者も誘い込む（感情は自然選択で機能のために進化したという前提）→ だが『表情』では自然選択はほとんど出てこない、むしろ表情は「目的のない」痕跡的な動きだと書いた → ダーウィンにとって表情は、人間が動物で進化してきた証拠 → 祖先には役に立ったものが残っている。",
     "[1] の「ダーウィン＝自然選択」という引用が誤りだと示す。"),
    ("14", "誤解の源：オールポート", "『表情』は100年以上誤って引用 → 原因はオールポート → 表情は新生児で痕跡的に始まり、すぐ社会的機能を帯びると推論 → 祖先の有用な反応と子孫の表出的痕跡を、両方とも子孫にあるとした。",
     "a century-long misinterpretation の正体。"),
    ("15", "誤解の広がり", "オールポートの誤った考えは同じ考えの科学者に採用 → ダーウィンの後継者を名乗れた → 一文で科学・法律・医療・世論・AI における西洋の感情理解を誤った方向へ。",
     "[3] の社会的影響とつながる。"),
    ("16", "解決：個体群思考", "それでもハッピーエンド → 感情のばらつきには名前がある＝ダーウィン自身が種に見たばらつき → 種は本質のない多様な個体の集まり → 個体群思考と呼ばれ、遺伝学が裏づける。",
     "Nevertheless で転換。本文の結論の提示。"),
    ("17", "感情への適用", "個体群思考は生物学に続き感情科学を変えつつある → 感情も多様な事例の集団（恐怖で目を見開く・しかめる・泣く・笑う・眠る）→ 本質はない → ばらつきが標準で、生理と状況に結びつく。",
     "種 ↔ 感情のアナロジー。"),
    ("18", "提言", "多くの研究者が本質主義を乗り越えつつある → AI 推進者・企業は誇大宣伝をやめ、表情と感情は普遍的に対応しないと認めるべき → 同じ感情に違う表情、同じ表情に違う意味 → 多様性こそ原則。",
     "[2] の争点（uniformity）への最終回答。"),
    ("19", "教訓", "『表情』は歴史的文献とみなすべき → 科学は権威による真理ではなく、多様な文脈での反復観察による疑いの数量化 → 偉大な科学者も間違う → 誤りは発見の機会。",
     "個別の話題から「科学とは何か」へ一般化して締めくくる。"),
]


def build():
    parts = []
    P = paras()

    rows = "".join(f"<tr><td class='qn'>{q['q']}</td><td class='an'>{html.escape(q['ans'])}</td><td>{html.escape(q['ans_text'])}</td></tr>" for q in QA)
    order_rows = "".join(f"<tr><td class='qn'>{q}</td><td>{html.escape(k)}</td><td>{html.escape(w)}</td><td class='an'>{html.escape(p)}</td></tr>" for q, k, w, p in ORDER)
    guess = "".join(f"""
<div class="opt na">
  <div class="oh"><span class="ov">{html.escape(v)}</span><b>{html.escape(t)}</b></div>
  <div class="oe">{fmt(e)}</div>
</div>""" for t, v, e in GUESS)

    details = []
    for q in QA:
        opts = []
        for num, text, verdict, where, expl in q["opts"]:
            cls = "ok" if ("○" in verdict or "正解" in verdict) else ("ng" if ("×" in verdict) else "na")
            opts.append(f"""
<div class="opt {cls}">
  <div class="oh"><span class="onum">{num}</span><span class="ov">{html.escape(verdict)}</span><span class="ot">{html.escape(text)}</span></div>
  <div class="where"><span class="wl">本文</span>{fmt(where)}</div>
  <div class="oe">{fmt(expl)}</div>
</div>""")
        details.append(f"""
<div class="qa2">
  <div class="qh2"><span class="qn">{q['q']}</span>正解 <b>{html.escape(q['ans'])}</b></div>
  <div class="point"><span class="pl">着眼点</span>{fmt(q['point'])}</div>
  {''.join(opts)}
  <div class="tip"><span class="pl">解法のコツ</span>{fmt(q['tip'])}</div>
</div>""")

    body = []
    for label, sents in P:
        txt = " ".join(f'<sup class="no">{CIRCLED[i]}</sup>{html.escape(plain(a))}' for i, (_, a, _, _) in enumerate(sents))
        body.append(f'<div class="para"><span class="plabel">[{label}]</span><p>{txt}</p></div>')

    parts.append(f"""
<section class="sec">
  <h2><span class="num">1</span>設問の解答と完成本文</h2>
  <h3>解答一覧</h3>
  <table class="answers"><thead><tr><th>設問</th><th>正解</th><th>内容</th></tr></thead><tbody>{rows}</tbody></table>
  <p class="small">※ 解説中の「[7] 第4文」などは、完成本文・全和訳の段落番号と ①②… の文番号に対応しています。<br>
  ※ 判定：<span class="tagok">○</span>正解　<span class="tagng">×</span>誤り（どこがずれているかを、本文の該当箇所とともに説明）</p>
</section>
<section class="sec page">
  <h3>設問の並びと本文の対応</h3>
  <table class="answers"><thead><tr><th>設問</th><th>種類</th><th>根拠の位置</th><th>段落</th></tr></thead><tbody>{order_rows}</tbody></table>
  <div class="point" style="margin-top:3mm"><span class="pl">結論</span>
  <b>設問は基本的に本文の順番どおりに並んでいる</b>（1・2 → [2]・[3]、4 → [4]、6・7 → [10]・[11]、9〜12 → [13]〜[15]、14 → [18]）。
  例外は ①内容一致・不一致問題（3・5・8・13）：根拠が複数の段落にまたがる（5 は [2] と [7]、8 は [5]〜[11]）。②15・16：本文全体が対象。<br>
  → おすすめの解き方：本文を1〜2段落読むごとに、該当する下線部・空所の問題を解く。内容一致問題（3・5・8・13）は範囲の段落を読み終えた時点で解き、15・16 は最後に解く。</div>
  <h3>下線部・空所は、単語を知らなくても文法・文脈から導き出せるか</h3>
  <p class="small">◎＝周りの文法・文脈だけでほぼ確実に解ける　○＝文法・文脈で絞れる（熟語の知識があると確実）</p>
  {guess}
</section>
<section class="sec page">
  <h3>設問解説（全選択肢）</h3>
  {''.join(details)}
</section>
<section class="sec page">
  <h3>完成本文（空所に正解を入れた本文・文番号つき）</h3>
  <div class="fulltext">{''.join(body)}</div>
</section>""")

    tr = "".join(
        f'<div class="para"><span class="plabel">[{label}]</span><p>{"".join(f"<sup class=no>{CIRCLED[i]}</sup>{ja}" for i, (_, _, _, ja) in enumerate(sents))}</p></div>'
        for label, sents in P)
    parts.append(f"""
<section class="sec page">
  <h2><span class="num">2</span>全和訳</h2>
  <div class="translation">{tr}</div>
</section>""")

    blocks, n = [], 0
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
    <div><b>従属節（レベル②）</b>：S'・V'・O'・C'・M'（さらに内側は S''・V''…）。名詞が欠けている位置・省略は <span class="gap">●</span></div>
    <div><b>準動詞（レベル③）</b>：ing・to do・p.p. の内側のミクロ文型は (S)(V)(O)(M) で表す（tactics 034）</div>
    <div><span class="br">[ ]</span> 名詞のカタマリ　<span class="br">( )</span> 形容詞のカタマリ　<span class="br">&lt; &gt;</span> 副詞のカタマリ（tactics 037）</div>
    <div>仮S・真S：形式主語 It と真主語</div>
  </div>
  {''.join(blocks)}
</section>""")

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
    <div class="block"><div class="bh">序論 [1]〜[4]　論争の提示と予告</div>
      <p>表情は普遍的か：普遍派 [1] vs 多様派 [2]。争点は「感情を見抜けるほどの一様性があるか」<br>→ 論争は AI 面接・裁判・教育など現実に影響する [3]<br>→ 答えには「医師・科学上の誤り・ダーウィンの誤読」が関わる（以降の構成の予告）[4]</p></div>
    <div class="arrow">▼</div>
    <div class="block"><div class="bh">本論① [5]〜[9]　ダーウィンの誤りと証拠</div>
      <p>デュシェンヌの写真 → ダーウィンが普遍的表情を唱える（通説）[5]〜[6]<br>→ 実際は表情は大きくばらつく：ダーウィンは誤り [7]<br>→ 感情 AI は感情ではなく動きを検出しているだけ [8]／顔は文脈情報の一つにすぎない [9]</p></div>
    <div class="arrow">▼</div>
    <div class="block"><div class="bh">本論② [10]〜[15]　誤りの原因と広がり</div>
      <p>原因は本質主義（直感的で有害）[10]<br>→ 解決策は『種の起源』だが、感情ではダーウィン自身が本質主義に陥った [11]〜[12]<br>→ 実は『表情』は自然選択・機能を説いていない [13]<br>→ オールポートの誤読が広まり、西洋の感情理解を誤らせた [14]〜[15]</p></div>
    <div class="arrow">▼</div>
    <div class="block conclusion"><div class="bh">結論 [16]〜[19]　個体群思考と科学の教訓</div>
      <p>ダーウィン自身の「個体群思考」で感情も理解できる：感情は多様な事例の集団で、本質はない [16]〜[17]<br>→ AI 業界は誇大宣伝をやめよ。一様性ではなく多様性こそ原則 [18]<br>→ 科学は権威ではなく観察。誤りは発見の機会 [19]</p></div>
  </div>
  <h3>要旨（150字程度）</h3>
  <p class="summary">顔の表情は感情の普遍的なしるしだという考えは、ダーウィンの『表情』とそれを誤読したオールポートに由来するが、実際の表情は感情ごとに大きくばらつき、文脈にも左右される。誤りの根は本質主義にあり、その解決はダーウィン自身が『種の起源』で示した個体群思考にある。感情に本質はなく多様性こそが原則であり、感情 AI もこれを認めるべきだ。</p>
  <h3>読解のポイント</h3>
  <ul class="points">
    <li><b>対立する2つの立場</b>：Some experts（普遍派：universal・uniformity）↔ Other scientists／筆者（多様派：variation・variability・variety）。[2] の uniformity が [18] で再登場して結論になる。</li>
    <li><b>予告文で構成を読む</b>：[4] 第2文の「医師・誤り・誤読」が [5] → [7] → [14] の順に対応（設問4）。</li>
    <li><b>ダーウィンの2つの顔</b>：『表情』（Expression）＝本質主義に陥った誤り ／『種の起源』（Origin）＝本質主義から解放した発見。どちらの本の話かを常に区別する（設問8・13・15）。</li>
    <li><b>キーワードの言い換え</b>：error＝mistake／essence＝defining properties／essentialism＝belief in essences／variation＝variability＝variety／population thinking＝a collection of varied individuals with no essence。</li>
    <li><b>評価語に注目</b>：pernicious・ridiculous・incorrect・misdirected（マイナス）↔ powerful resolution・most important discovery・happy ending（プラス）。筆者がどちらを支持しているかがわかる（設問15・16）。</li>
  </ul>
</section>""")

    css = (HERE / "style.css").read_text(encoding="utf-8") + EXTRA_CSS
    doc = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>早稲田大 教育 2023 英語 II 解答・解説</title>
<style>{css}</style></head>
<body>
<header class="cover">
  <div class="kicker">早稲田大学 教育学部（文科系）2023年度 英語 II</div>
  <h1>表情は感情を伝えるのか<br><small>解答・全選択肢の解説・設問の並び・全訳・文構造・論理展開</small></h1>
  <ol class="toc">
    <li>設問の解答・設問の並び・推測のしかた・設問解説・完成本文</li><li>全和訳</li><li>文構造（S・V・O・C 書き込み）</li><li>論理展開（段落ごと・全体）</li>
  </ol>
</header>
{''.join(parts)}
</body></html>"""
    doc = doc.replace("❨", "(").replace("❩", ")")
    OUT.write_text(doc, encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    build()
