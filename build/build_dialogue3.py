#!/usr/bin/env python3
"""会話文 III（オンライン会議）の解答・解説 HTML を生成する。PDF化は render.js で行う。

  python3 build/build_dialogue3.py && node build/render.js dialogue_iii
"""
import html
import pathlib
import re

from build import annotate_togi as _annotate_togi, plain


def annotate_togi(s):
    """登木式の注釈。ラベルの重なりを防ぐため、次のラベルを右にずらす。
      ・I'm / it's のように直前のラベルと隙間なく続くラベル（}{）は自動でずらす
      ・{>X|...} と書いたラベルは手動でずらす（仮S・仮O など幅の広いラベルの直後用）
    """
    manual, k = set(), 0
    for i, c in enumerate(s):
        if c == "{":
            if s[i + 1] == ">":
                manual.add(k)
            k += 1
    out = _annotate_togi(s.replace("{>", "{"))
    out = re.sub(r'(</span>)(<span class="[^"]*"><span class=")tag(">)', r'\1\2tag nudge\3', out)
    k = -1

    def mark(m):
        nonlocal k
        if m.group(1) == "gap":
            return m.group(0)
        k += 1
        if k in manual and "nudge" not in m.group(2):
            return f'<span class="{m.group(1)}"><span class="tag nudge2">'
        return m.group(0)
    return re.sub(r'<span class="([^"]*)"><span class="(tag[^"]*)">', mark, out)


def plain_(s):
    return plain(s.replace("{>", "{"))

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "dialogue_iii.html"

# ---------------------------------------------------------------------------
# 挿入文と正解
# ---------------------------------------------------------------------------
CHOICES = {
    1: ("It was never like this when we met in the office.", "オフィスで集まっていた頃は、こんなことは一度もなかった。"),
    2: ("Some of them were off topic, so that caused some concern.", "その中には本題と関係ないものもあって、それが問題視されたんだ。"),
    3: ("Now I can see why it's driving you crazy.", "これで君が頭にきている理由がわかったよ。"),
    4: ("In fact, in many ways I prefer them.", "実際、いろいろな点で僕はオンライン会議のほうが好きなんだ。"),
    5: ("When we are making important decisions, they all want to have their say.", "重要な決定をするときには、全員が自分の意見を言いたがるんだ。"),
}
ANSWER = {"A": 4, "C": 5, "D": 3, "E": 1, "H": 2}  # B・F・G は何も入らない

# ---------------------------------------------------------------------------
# 会話文：(話者, [文 or "(X)"], 和訳)   和訳中の {n} は挿入文 n の訳に置き換える
# ---------------------------------------------------------------------------
DIALOGUE = [
    ("Chris", ["Do you have many online meetings?", "I'm really getting sick of them."],
     "オンライン会議って多い？ 本当にうんざりしてきてるんだ。"),
    ("Alex", ["Well as you know, I work from home three days a week, so I have them pretty regularly.",
              "Most of the time they are not too bad, but occasionally I have a really long one.",
              "It doesn't bother me much though."],
     "そうだね、知ってのとおり僕は週3日在宅勤務だから、わりと定期的にあるよ。たいていはそんなに悪くないけど、たまにすごく長いのがある。でも、あまり気にならないかな。"),
    ("Chris", ["Oh, I can't stand them.", "I find it hard to concentrate.",
               "I'm always thinking about what I need to do when I get back to the real world."],
     "ああ、僕は耐えられないよ。集中するのが難しくてさ。現実の世界に戻ったら何をしなきゃいけないか、いつもそればかり考えてしまうんだ。"),
    ("Alex", ["What do you mean by the real world?",
              "I don't think online meetings are that much different to actual meetings.", "(A)"],
     "「現実の世界」ってどういう意味？ オンライン会議が実際の会議とそんなに違うとは思わないけどな。{4}"),
    ("Chris", ["Are you serious?", "Why do you think that?"],
     "本気で言ってるの？ どうしてそう思うの？"),
    ("Alex", ["In my office, they go much more smoothly.",
              "When we meet in the office, there is a lot of chatting and things go off topic.",
              "People bring in some cookies from a place they went in the weekend.",
              "Then people start asking about their trip.", "(B)",
              "Before you know it, 30 minutes has gone by.", "That doesn't happen when we meet online."],
     "僕の職場では、オンラインのほうがずっとスムーズに進むんだ。オフィスで集まると、おしゃべりが多くて話が脱線する。誰かが週末に行った場所のクッキーを持ってくる。すると皆がその旅行について質問し始める。気づいたら30分たっているんだ。オンラインで集まるときはそんなことは起きないよ。"),
    ("Chris", ["But don't you think that it's difficult to communicate smoothly online?",
               "Everyone tries to talk at the same time in our online meetings."],
     "でも、オンラインだと円滑にコミュニケーションをとるのは難しいと思わない？ うちのオンライン会議では、全員が同時に話そうとするんだよ。"),
    ("Alex", ["Actually, my boss is pretty good about that.",
              "She keeps most meetings very small, so only the people who definitely need to be there are present.",
              "Usually there are only four or five of us."],
     "実は、僕の上司はその点がかなりうまいんだ。ほとんどの会議をごく少人数にしているから、どうしても必要な人だけが出席する。たいてい4、5人しかいないよ。"),
    ("Chris", ["Oh, you are lucky!", "My team has over 30 members.", "(C)"],
     "ああ、うらやましい！ うちのチームは30人以上いるんだ。{5}"),
    ("Alex", ["That sounds rough.", "How do you manage?"],
     "それは大変そうだね。どうやって回しているの？"),
    ("Chris", ["It usually goes in order of seniority.",
               "So, my boss will speak first, and then the group managers, and so on.",
               "But quite often one of the less experienced members will have a good idea, so we have to start at the top all over again."],
     "たいていは年功序列の順だよ。だから、上司が最初に話して、次にグループマネージャーたち、という具合。でも、経験の浅いメンバーの誰かがいいアイデアを出すことがよくあって、そうするとまた最初からやり直さなきゃいけないんだ。"),
    ("Alex", ["(D)", "That must be frustrating."],
     "{3}それはイライラするだろうね。"),
    ("Chris", ["During one we had the other day, we stopped for lunch because it was taking so long.", "(E)",
               "It would have been unthinkable to have a meeting for over three hours unless it was something very important."],
     "この間あった会議では、あまりに長引いたので昼食休憩を取ったんだ。{1}よほど重要なことでない限り、3時間以上も会議をするなんて考えられなかっただろうね。"),
    ("Alex", ["Why do you think it's so different?", "Wouldn't the same thing happen in your face-to-face meetings?"],
     "どうしてそんなに違うと思う？ 対面の会議でも同じことが起きるんじゃない？"),
    ("Chris", ["Not really.",
               "I think it's because it's easier to tell when someone has something important to share when they are sitting right in front of you.",
               "(F)"],
     "そうでもないんだ。目の前に座っていると、誰かが大事な話をしようとしているときにそれがわかりやすいからだと思う。"),
    ("Alex", ["Do you mean like making a gesture?"],
     "身ぶりをするとか、そういうこと？"),
    ("Chris", ["Yes, but I think it's also much more than that.",
               "For example, when I want to say something, I try to make eye contact with my team leader.", "(G)",
               "Once I can catch his attention, he knows that I have something to contribute, and he'll give me the floor.",
               "But it doesn't work that way online."],
     "そうだけど、それだけじゃないと思う。たとえば、僕が何か言いたいときは、チームリーダーと目を合わせようとする。いったん彼の注意を引ければ、僕に言いたいことがあると彼はわかってくれて、発言させてくれる。でもオンラインではそうはいかないんだ。"),
    ("Alex", ["Couldn't you just send a private text message to him using the chat function?",
              "That should have a similar effect."],
     "チャット機能を使って、彼に個別にメッセージを送ればいいんじゃない？ それなら同じような効果があるはずだよ。"),
    ("Chris", ["We used to do that, but the managers asked us not to.",
               "Some people accidentally sent messages to the entire group.", "(H)",
               "They also thought we might miss something important if we were typing or reading messages at the same time."],
     "前はそうしていたんだけど、マネージャーたちにやめるよう言われたんだ。うっかりグループ全体にメッセージを送ってしまう人がいて。{2}それに、同時にメッセージを打ったり読んだりしていたら、何か大事なことを聞き逃すかもしれないとも考えたんだよ。"),
    ("Alex", ["Wow, your workplace seems pretty strict.", "You have my sympathy!"],
     "うわあ、君の職場はかなり厳しそうだね。同情するよ！"),
    ("Chris", ["Yeah, it really is.",
               "I do love my job though, so I wouldn't think about changing companies just yet."],
     "うん、本当にそうなんだ。でも仕事は大好きだから、今すぐ転職しようとは思わないけどね。"),
]

# ---------------------------------------------------------------------------
# 設問解説：(空所, 正解の文番号, 根拠)
# ---------------------------------------------------------------------------
EXPLAIN = [
    (1, "E",
     ["直前：「この間の会議は長引きすぎて昼食休憩を取った」。直後：「よほど重要でない限り3時間以上の会議なんて考えられなかった（だろう）」。",
      "this＝「昼休みをはさむほど会議が長引くこと」。1 を入れると「オンラインでは長引く ⇔ オフィスでは一度もなかった」となり、直後の It would have been unthinkable 〜（オフィスなら考えられなかった）がその言い換え・補足になる。",
      "時制も過去（was / met）で、直前の stopped・直後の would have been とそろう。"]),
    (2, "H",
     ["直前：「何人かがうっかりグループ全体にメッセージを送った」。them＝その messages。",
      "off topic（本題と関係ない）なメッセージが全員に届いた → 問題視された（caused some concern）。これがマネージャーがチャットを禁止した理由①。",
      "直後の They also thought 〜 の also がポイント。「理由① 2 の concern ＋ 理由② 聞き逃す心配」と、also が2つ目の理由を追加している。"]),
    (3, "D",
     ["直前：Chris が「年功序列で順番に話すが、若手が良いアイデアを出すと最初からやり直し」と説明している。",
      "Now I can see why 〜「（説明を聞いて）今やっと〜の理由がわかった」。it＝その非効率な会議の状況、driving you crazy＝Chris が冒頭で言った I can't stand them / getting sick of them の言い換え。",
      "直後の That must be frustrating.（それはイライラするだろうね）とも、同じ「共感」の流れでつながる。"]),
    (4, "A",
     ["直前：Alex「オンライン会議が実際の会議とそんなに違うとは思わない」。them＝online meetings。",
      "In fact は「実際（は）それどころか」と前の発言を強める表現。「違わない」→「実際、むしろオンラインのほうが好き」と一歩踏み込む。",
      "直後の Chris「本気？ どうしてそう思うの？」は、この意外な発言への反応。さらに Alex は「オフィスだと脱線する、オンラインはスムーズ」と“好きな理由”を述べるので、流れが完成する。"]),
    (5, "C",
     ["直前：「うちのチームは30人以上いる」。they＝その30人以上のメンバー。",
      "直前に Chris が言った「全員が同時に話そうとする」とも対応する。have one's say「自分の意見を言う」。",
      "直後の Alex「それは大変そうだね。どうやって回しているの？」→ Chris「年功序列の順で話す」。manage（なんとかやっていく）＝「全員が発言したがる状況をどうさばくか」なので、5 が入らないと話がつながらない。"]),
]

EMPTY = [
    ("B", "Alex がオフィス会議の脱線を説明している途中。Then 〜 → Before you know it 〜 と時間の流れでつながっているので、何も入らない。1 を入れると「オフィスではこんなことはなかった」となり、Alex の主張（オフィスこそ脱線する）と正反対になる。"),
    ("F", "直後に Alex が「身ぶりをするとか？」と聞き返している。直前の「目の前にいれば、大事な話があるのがわかる」に直接反応しているので、間に文は不要。"),
    ("G", "「チームリーダーと目を合わせようとする」→ Once I can catch his attention（彼の注意を引ければ）と、his が team leader を受けて直結している。間に文を入れると his の指す相手が切れてしまう。"),
]

# ---------------------------------------------------------------------------
# 文構造（登木式表記。記法は syntax.py と同じ）
#   (話者の発言番号, 文型, 注釈付き英文, 構文メモ, 挿入文番号 or None)
# ---------------------------------------------------------------------------
TOGI = [
    (1, "SVC（第2文型）",
     "{S|I}{V|'m really getting} {C|sick <of them>}.",
     ["get＋形容詞「〜になる」の SVC。be getting と進行形なので「だんだん〜になってきている」。",
      "be sick of 〜「〜にうんざりしている」。them＝online meetings。"], None),
    (2, "SV ＋ SVO（so で等位接続）",
     "{M|Well} {M|<as {S'|you} {V't|know}>}, {S|I} {Vi|work} {M|<from home>} {M|three days a week}, so {S|I} {Vt|have} {O|them} {M|pretty regularly}.",
     ["as you know「ご存じのとおり」。three days a week の a は「〜につき」（＝per）。",
      "pretty は副詞「かなり」。them＝online meetings。"], None),
    (2, "SVC ＋ SVO（but で等位接続）",
     "{M|<Most of the time>} {S|they} {V|are} {C|not too bad}, but {M|occasionally} {S|I} {Vt|have} {O|a really long one}.",
     ["not too 〜「それほど〜ない」。one は不定代名詞で a meeting（＝an online meeting）の代わり。"], None),
    (2, "SVO（第3文型）",
     "{S|It} {Vt|doesn't bother} {O|me} {M|much} {M|though}.",
     ["bother「〜を悩ませる」。文末の though は副詞「でも、〜だけどね」（口語）。"], None),
    (3, "SVOC（仮目的語）",
     "{S|I} {Vt|find} {仮O|it} {>C|hard} {真O|[to concentrate]}.",
     ["find it 形容詞 to do「〜するのは…だと思う」。it は仮目的語で、真の目的語は to concentrate。"], None),
    (3, "SV（第1文型）",
     "{S|I}{Vi|'m always thinking} {M|<about [what {S'|I} {V't|need} {O'|[to {(V)|do} ⟪(O)欠⟫]} {M'|<when {S''|I} {V''i|get} {M''|back} {M''|<to the real world>}>}]>}.",
     ["what は関係代名詞「〜すること」。what 節の中で do の目的語が欠けている（●）。",
      "the real world「現実の世界」＝オンライン会議が終わった後の“本当の”仕事。この言い方に Alex が What do you mean by the real world? と突っ込む。"], None),
    (4, "SVO（O＝名詞節）",
     "{S|I} {Vt|don't think} {O|[{S'|online meetings} {V'|are} {C'|that much different <to actual meetings>}]}.",
     ["think の後ろの接続詞 that が省略されている。英語では「〜でないと思う」を I don't think 〜 と think の側で否定するのがふつう。",
      "that much は副詞「それほど」。different to 〜 はイギリス英語で different from 〜 と同じ意味。"], None),
    (4, "SVO（第3文型）",
     "{M|In fact}, {M|<in many ways>} {S|I} {Vt|prefer} {O|them}.",
     ["【挿入文4】In fact「実際（は）」は前の発言を強めて、さらに踏み込むときの表現。",
      "prefer「〜のほうを好む」。them＝online meetings（比べる相手は actual meetings）。"], 4),
    (6, "There＋V＋S ＋ SVC（and で等位接続）",
     "{M|<When {S'|we} {V'i|meet} {M'|<in the office>}>}, there {Vi|is} {S|a lot of chatting} and {S|things} {V|go} {C|off topic}.",
     ["There is 〜 は S が後ろ（a lot of chatting）。go off topic「話が脱線する」は go＋C「〜になる」の形。"], None),
    (6, "SVO（第3文型）",
     "{S|People} {Vt|bring in} {O|some cookies} {M|<from a place ({S'|they} {V'i|went} {M'|<in the weekend>})>}.",
     ["a place の後ろに関係詞が省略されている（a place (that) they went (to) …）。本来は go to a place なので to が必要だが、会話では省かれることがある。",
      "in the weekend はイギリス英語（アメリカ英語では on the weekend）。"], None),
    (6, "SV（第1文型）",
     "{M|<Before {S'|you} {V't|know} {O'|it}>}, {S|30 minutes} {Vi|has gone by}.",
     ["Before you know it「あっという間に」。",
      "30 minutes を「30分という一つの時間」とみているので単数扱い（has）。go by「（時間が）過ぎる」。"], None),
    (7, "SVO（否定疑問／O の中は仮S・真S）",
     "But don't {S|you} {Vt|think} {O|[that {仮S'|it}{V'|'s} {C'|difficult} {真S'|[to {(V)|communicate} {(M)|smoothly} {(M)|online}]}]}?",
     ["Don't you think 〜?「〜だと思わない？」と同意を求める否定疑問文。",
      "it は仮主語、to communicate 以下が真主語。"], None),
    (8, "SVOC ＋ SVC（so で等位接続）",
     "{S|She} {Vt|keeps} {O|most meetings} {C|very small}, so {S|only the people (who ⟪S'欠⟫ {M'|definitely} {V't|need} {O'|[to be there]})} {V|are} {C|present}.",
     ["keep O C「O を C の状態に保つ」。",
      "who は主格の関係代名詞。present は形容詞「出席している」。"], None),
    (9, "SVO（O＝不定詞）",
     "{M|<When {S'|we} {V't|are making} {O'|important decisions}>}, {S|they} {M|all} {Vt|want} {O|[to {(V)|have} {(O)|their say}]}.",
     ["【挿入文5】they＝直前の over 30 members。they all「彼ら全員」（all は they と同格）。",
      "have one's say「自分の言い分を言う」。say は名詞。"], 5),
    (10, "SVC（第2文型）",
     "{S|That} {V|sounds} {C|rough}.",
     ["sound＋形容詞「〜に聞こえる、〜そうだ」。rough「つらい、大変な」。"], None),
    (10, "SV（第1文型）",
     "How do {S|you} {Vi|manage}?",
     ["manage は自動詞で「なんとかやっていく、うまく対処する」。「30人全員が発言したがる会議をどうさばいているのか」という質問。"], None),
    (11, "SV（第1文型）",
     "{S|It} {M|usually} {Vi|goes} {M|<in order of seniority>}.",
     ["It＝発言の順番（会議の進め方）。in order of seniority「年功序列の順に」。"], None),
    (11, "SV ＋ 省略",
     "So, {S|my boss} {Vi|will speak} {M|first}, and then {S|the group managers}, and so on.",
     ["and then the group managers (will speak) と、くり返しの V が省略されている。",
      "will は「（いつも）〜するものだ」という習性・習慣。and so on「〜など」。"], None),
    (11, "SVO ＋ SV（so で等位接続）",
     "But {M|quite often} {S|one (of the less experienced members)} {Vt|will have} {O|a good idea}, so {S|we} {Vi|have to start} {M|<at the top>} {M|all over again}.",
     ["one of 〜「〜のうちの一人」。less experienced「経験の浅い」。",
      "start at the top「（年功序列の）一番上から始める」。all over again「もう一度最初から」。"], None),
    (12, "SVO（O＝名詞節）",
     "{M|Now} {S|I} {Vt|can see} {O|[why {S'|it}{V't|'s driving} {O'|you} {C'|crazy}]}.",
     ["【挿入文3】see は「わかる」。why 節は「なぜ〜か」という名詞節（間接疑問）。",
      "drive O crazy「O をひどくいらだたせる」（SVOC）。it＝やり直しが起こる会議の状況。"], 3),
    (12, "SVC（第2文型）",
     "{S|That} {V|must be} {C|frustrating}.",
     ["must は推量「〜にちがいない」。frustrating「（人を）イライラさせる」。"], None),
    (13, "SV（第1文型）",
     "{M|<During one ({S'|we} {V't|had} ⟪O'欠⟫ {M'|the other day})>}, {S|we} {Vi|stopped} {M|<for lunch>} {M|<because {S'|it} {V'i|was taking} {M'|so long}>}.",
     ["one＝an online meeting。one の後ろに関係代名詞が省略され、had の目的語が欠けている（●）。the other day「先日」。",
      "stop for lunch「昼食のために（会議を）中断する」。it was taking so long「（会議が）とても長くかかっていた」。"], None),
    (13, "SVC（第2文型）",
     "{S|It} {V|was} {M|never} {C|like this} {M|<when {S'|we} {V'i|met} {M'|<in the office>}>}.",
     ["【挿入文1】It は漠然と状況を指す it。like this「このような」は前置詞句で C になっている。",
      "this＝昼休みをはさむほど会議が長引くこと。"], 1),
    (13, "SVC（仮S・真S／仮定法過去完了）",
     "{仮S|It} {>V|would have been} {C|unthinkable} {真S|[to {(V)|have} {(O)|a meeting} {(M)|<for over three hours>}]} {M|<unless {S'|it} {V'|was} {C'|something very important}>}.",
     ["It は仮主語、to have 以下が真主語。",
      "would have been は仮定法過去完了。if 節はなく、「（オフィスで集まっていた頃なら）」という条件が前文の when we met in the office に含まれている。",
      "unless 節は「よほど重要なことでない限り」という当時の事実としての条件なので、直説法の was。something＋形容詞は後ろから修飾する。"], None),
    (14, "SVO（O＝名詞節）",
     "Why do {S|you} {Vt|think} {O|[it's so different]}?",
     ["Why do you think 〜?「なぜ〜だと思うの？」。O の名詞節の中は it（S'）'s（V'）so different（C'）。",
      "it＝オンラインと対面の会議の進み方の違い。"], None),
    (14, "SV（否定疑問）",
     "Wouldn't {S|the same thing} {Vi|happen} {M|<in your face-to-face meetings>}?",
     ["Wouldn't 〜?「〜するのではないだろうか」。would は控えめな推量。"], None),
    (15, "SVO（O の中は SVC、C の中に仮S・真S）",
     "{S|I} {Vt|think} {O|[it's {C'|<because {仮S''|it}'s {>C''|easier} {真S''|[to {(V)|tell} {(O)|[when someone has something important (to share ⟪O欠⟫)]}]} {M''|<when they are sitting right in front of you>}>}]}.",
     ["it's because 〜「それは〜だからだ」。O の名詞節の中は it（S'）'s（V'）because 〜（C'）で、because 節が C の位置にきている。",
      "because 節の中は仮S・真S の形：it（仮S''）'s（V''）easier（C''）to tell 〜（真S''）。",
      "1つ目の when は tell の O になる名詞節「いつ〜か」。2つ目の when は副詞節「〜するとき」。tell は「わかる、見分ける」。",
      "something important to share：to share は形容詞的用法で、share の目的語が欠けている。they は someone を受ける単数の they。"], None),
    (16, "SVO（第3文型）",
     "Do {S|you} {Vt|mean} {O|like making a gesture}?",
     ["like は口語で「たとえば〜みたいな」。making a gesture「身ぶりをすること」（動名詞）。"], None),
    (17, "SVO（O＝名詞節）",
     "Yes, but {S|I} {Vt|think} {O|[{S'|it}{V'|'s} {M'|also} {C'|much more than that}]}.",
     ["it＝対面だと「大事な話がある」とわかること。that＝making a gesture。「身ぶり以上のものだ」。"], None),
    (17, "SVO（O＝不定詞）",
     "{M|For example}, {M|<when {S'|I} {V't|want} {O'|[to {(V)|say} {(O)|something}]}>}, {S|I} {Vt|try} {O|[to {(V)|make} {(O)|eye contact} {(M)|<with my team leader>}]}.",
     ["try to do「〜しようとする」。make eye contact with 〜「〜と目を合わせる」。"], None),
    (17, "SVO ＋ SVOO（and で等位接続）",
     "{M|<Once {S'|I} {V't|can catch} {O'|his attention}>}, {S|he} {Vt|knows} {O|[that {S'|I} {V't|have} {O'|something (to contribute)}]}, and {S|he}{Vt|'ll give} {O|me} {O|the floor}.",
     ["Once は接続詞「いったん〜すると」。his＝my team leader（直前の文と直結）。",
      "something to contribute「（会議に）提供できること＝言いたいこと」。",
      "give O the floor「O に発言権を与える」（SVOO）。the floor は「（議場での）発言権」。"], None),
    (17, "SV（第1文型）",
     "But {S|it} {Vi|doesn't work} {M|that way} {M|online}.",
     ["work は自動詞「うまくいく」。that way「そのように」は副詞的に使う名詞句。"], None),
    (18, "SVO（否定疑問／分詞構文）",
     "Couldn't {S|you} {M|just} {Vt|send} {O|a private text message} {M|<to him>} {M|<{(V)|using} {(O)|the chat function}>}?",
     ["Couldn't you 〜?「〜できないの？」は提案のニュアンス。just「ちょっと、単に」。",
      "using 〜 は分詞構文（手段）「〜を使って」。"], None),
    (18, "SVO（第3文型）",
     "{S|That} {Vt|should have} {O|a similar effect}.",
     ["should は推量「〜のはずだ」。a similar effect＝アイコンタクトと同じような効果。"], None),
    (19, "SVO ＋ SVOC（but で等位接続）",
     "{S|We} {Vt|used to do} {O|that}, but {S|the managers} {Vt|asked} {O|us} {C|[not to]}.",
     ["used to do「以前は〜していた」。that＝チャットで個別にメッセージを送ること。",
      "ask O to do「O に〜するよう頼む」の否定 ask O not to do。not to の後ろの do that が省略された代不定詞。"], None),
    (19, "SVO（第3文型）",
     "{S|Some people} {M|accidentally} {Vt|sent} {O|messages} {M|<to the entire group>}.",
     ["accidentally「うっかり、誤って」。the entire group「グループ全体」。"], None),
    (19, "SVC ＋ SVO（so で等位接続）",
     "{S|Some (of them)} {V|were} {C|off topic}, so {S|that} {Vt|caused} {O|some concern}.",
     ["【挿入文2】them＝直前の messages。off topic「本題から外れて」は C。",
      "that＝「本題と関係ないメッセージが全員に送られたこと」。cause concern「懸念を引き起こす」。"], 2),
    (19, "SVO（O＝名詞節）",
     "{S|They} {M|also} {Vt|thought} {O|[{S'|we} {V't|might miss} {O'|something important} {M'|<if {S''|we} {V''t|were typing or reading} {O''|messages} {M''|<at the same time>}>}]}.",
     ["They＝the managers。also で「チャット禁止の理由」を追加している（理由① 2 の concern、理由② 聞き逃し）。",
      "might・were は thought（過去）に合わせた時制の一致。仮定法ではない。"], None),
    (20, "SVC（第2文型）",
     "Wow, {S|your workplace} {V|seems} {C|pretty strict}.",
     ["seem＋形容詞「〜のようだ」。strict「厳しい」。"], None),
    (21, "SVO ＋ SV（so で等位接続）",
     "{S|I} {Vt|do love} {O|my job} {M|though}, so {S|I} {Vi|wouldn't think} {M|<about [{(V)|changing} {(O)|companies}]>} {M|just yet}.",
     ["do love の do は強調の助動詞「本当に大好きだ」。",
      "change companies「転職する」（会社を2つ行き来するので複数形）。not 〜 just yet「今のところまだ〜ない」。would は控えめな言い方。"], None),
]

# ---------------------------------------------------------------------------
# 会話の流れ
# ---------------------------------------------------------------------------
FLOW = [
    ("発言 1〜3", "導入：オンライン会議への態度の違い",
     "Chris「オンライン会議にうんざり」⇔ Alex「長いのもあるが気にならない」→ Chris「集中できない、“現実の世界”に戻ってからのことばかり考える」。",
     "二人の立場の対比（Chris＝否定的／Alex＝肯定的）が会話全体の軸になる。"),
    ("発言 4〜6", "Alex の主張：むしろオンラインがよい",
     "Alex「実際の会議とそれほど違わない」→【A＝4】「むしろオンラインのほうが好き」→ Chris「本気？」→ Alex「オフィスはクッキーや旅行の話で脱線し、気づくと30分。オンラインではそうならない」。",
     "Are you serious? という驚きの反応が、直前に“意外な発言”（4）がある手がかり。"),
    ("発言 7〜13", "Chris の問題：大人数のオンライン会議",
     "Chris「全員が同時に話そうとする」→ Alex「うちの上司は4、5人に絞る」→ Chris「うちは30人以上」→【C＝5】「全員が発言したがる」→ Alex「どう回している？」→ Chris「年功序列で発言、若手の好アイデアで最初からやり直し」→【D＝3】Alex「頭にくる理由がわかった」→ Chris「昼休みをはさんだ」→【E＝1】「オフィスではこんなことはなかった」→「3時間なんて考えられなかった」。",
     "人数の対比（4、5人 ⇔ 30人以上）と、長さの対比（オンラインで3時間 ⇔ オフィスではありえない）。3つの空所がこの段に集中している。"),
    ("発言 14〜17", "原因の分析：対面だと発言の合図が伝わる",
     "Alex「なぜ違う？」→ Chris「目の前にいれば大事な話があるとわかる」→ Alex「身ぶり？」→ Chris「それ以上。アイコンタクトでリーダーの注意を引けば発言させてもらえる。オンラインではそうはいかない」。",
     "空所 F・G は直後の発言と直結しているので何も入らない。"),
    ("発言 18〜19", "代案と却下",
     "Alex「チャットで個別に送れば？」→ Chris「前はそうしたがマネージャーに禁止された」：理由①うっかり全体送信 →【H＝2】本題と関係ないものもあり問題視された／理由② also 同時に打つと聞き逃す。",
     "They also thought の also が「理由が2つ目」であることを示す。"),
    ("発言 20〜21", "結び",
     "Alex「厳しい職場だね、同情するよ」→ Chris「本当に。でも仕事は大好きだから、まだ転職は考えない」。",
     "不満を述べてきた Chris が、最後に前向きな一言で会話を締める。"),
]

POINTS = [
    ("代名詞が指すものを確かめる", "挿入文の them・they・it・this が、空所の直前の何を指すかを必ず確認する。4 の them＝online meetings、5 の they＝30 members、2 の them＝messages、3 の it＝会議の状況、1 の this＝長引く会議。"),
    ("相手の反応から逆算する", "Are you serious?（A の直後）、That sounds rough. How do you manage?（C の直後）、That must be frustrating.（D の直後）のように、次の話者の反応は直前の発言の内容を映している。"),
    ("つなぎの語に注目する", "In fact（前の発言をさらに強める）、Now（説明を聞いた今）、also（追加）、Once … his（直前の team leader を受ける）。"),
    ("時制をそろえる", "1・2 は過去形なので、過去の出来事を話している E（stopped / would have been）と H（sent / thought）に合う。"),
    ("空所が余る問題", "8か所に5文なので、3か所（B・F・G）は何も入らない。前後が直接つながっている空所は「入らない」候補になる。"),
]


def completed_turn(sents):
    out = []
    for s in sents:
        if s.startswith("(") and len(s) == 3:
            k = s[1]
            if k in ANSWER:
                n = ANSWER[k]
                out.append(f'<span class="ins"><span class="mk">({k})={n}</span>{html.escape(CHOICES[n][0])}</span>')
        else:
            out.append(html.escape(s))
    return " ".join(out)


def ja_turn(ja):
    for n, (_, j) in CHOICES.items():
        ja = ja.replace("{%d}" % n, f'<span class="ins-ja">{j}</span>')
    return ja


def build():
    # 整合性チェック：文構造の英文は完成会話文の中にあるか
    full = " ".join(
        s if not (s.startswith("(") and len(s) == 3) else (CHOICES[ANSWER[s[1]]][0] if s[1] in ANSWER else "")
        for _, sents, _ in DIALOGUE for s in sents)
    for t, _, ann, _, _ in TOGI:
        p = plain_(ann)
        assert p in full, p
        turn_text = " ".join(DIALOGUE[t - 1][1])
        assert DIALOGUE[t - 1][0] and (p in turn_text or any(p == CHOICES[n][0] for n in CHOICES)), (t, p)

    parts = []
    # --- 1. 解答 -------------------------------------------------------------
    rows = "".join(
        f"<tr><td class='qn'>{n}</td><td class='an'>({k})</td><td>{html.escape(CHOICES[n][0])}</td></tr>"
        for n, k, _ in EXPLAIN)
    detail = "".join(
        f"<div class='qa'><div class='qh'><span class='qn'>{n}</span> → 正解 <b>({k})</b>　<span class='qt'>{html.escape(CHOICES[n][0])}</span></div>"
        f"<ul class='why'>{''.join(f'<li>{html.escape(x)}</li>' for x in ex)}</ul></div>"
        for n, k, ex in EXPLAIN)
    empty = "".join(f"<li><b>({k})</b>　{html.escape(t)}</li>" for k, t in EMPTY)
    parts.append(f"""
<section class="sec">
  <h2><span class="num">1</span>設問の解答と解説</h2>
  <h3>解答一覧</h3>
  <table class="answers"><thead><tr><th>文</th><th>箇所</th><th>入る文</th></tr></thead><tbody>{rows}</tbody></table>
  <p class="small">まとめると (A)＝4　(B)＝なし　(C)＝5　(D)＝3　(E)＝1　(F)＝なし　(G)＝なし　(H)＝2</p>
  <h3>設問解説</h3>
  {detail}
  <h3>何も入らない箇所</h3>
  <ul class="why">{empty}</ul>
</section>""")

    # --- 完成会話文 ---
    turns = "".join(
        f'<div class="turn"><span class="tn">{i}</span><span class="spk">{spk}:</span><p>{completed_turn(sents)}</p></div>'
        for i, (spk, sents, _) in enumerate(DIALOGUE, 1))
    parts.append(f"""
<section class="sec page">
  <h3>完成した会話文（挿入した文は下線）</h3>
  <div class="dialogue en-d">{turns}</div>
</section>""")

    # --- 2. 全和訳 ---
    tr = "".join(
        f'<div class="turn"><span class="tn">{i}</span><span class="spk">{spk}:</span><p>{ja_turn(ja)}</p></div>'
        for i, (spk, _, ja) in enumerate(DIALOGUE, 1))
    parts.append(f"""
<section class="sec page">
  <h2><span class="num">2</span>全和訳</h2>
  <p class="small">左の数字は発言の番号です（文構造・会話の流れで使います）。挿入した文の訳は下線。</p>
  <div class="dialogue">{tr}</div>
</section>""")

    # --- 3. 文構造 ---
    blocks, prev = [], None
    jmap = {}
    for n, (t, pattern, ann, notes, ins) in enumerate(TOGI, 1):
        if t != prev:
            blocks.append(f'<h3 class="ph">発言 {t}（{DIALOGUE[t - 1][0]}）</h3>')
            prev = t
        badge = f'<span class="insb">挿入文 {ins}</span>' if ins else ""
        li = "".join(f"<li>{html.escape(x)}</li>" for x in notes)
        blocks.append(f"""
<div class="sent{' is-ins' if ins else ''}">
  <div class="sn">{n}</div>
  <div class="pattern">{html.escape(pattern)}</div>{badge}
  <div class="en togi">{annotate_togi(ann)}</div>
  <ul class="notes">{li}</ul>
</div>""")
    demo = annotate_togi("{S|S} {Vt|V} {O|O} {M|M}")
    parts.append(f"""
<section class="sec page">
  <h2><span class="num">3</span>文構造（S・V・O・C 書き込み）</h2>
  <div class="legend togi">
    <div><b>記号の見方</b>（『英文読解戦略』プリントの表記に合わせています）</div>
    <div>{demo}　<b>主節（レベル①）</b>：黄色＝S・V・O・C、緑色＝M。ラベルは丸囲み</div>
    <div>V の右下：<b>i</b>＝自動詞（Vi）、<b>t</b>＝他動詞（Vt）</div>
    <div><b>従属節（レベル②③…）</b>：S'・V'・O'…（さらに内側は S''・V''…）。名詞が欠けている位置は <span class="gap">●</span></div>
    <div><b>準動詞</b>：ing・to do の内側は (V)(O)(M)　　<span class="br">[ ]</span> 名詞のカタマリ　<span class="br">( )</span> 形容詞のカタマリ　<span class="br">&lt; &gt;</span> 副詞のカタマリ</div>
    <div>仮S・真S／仮O・真O：形式主語・形式目的語の it と、その中身</div>
  </div>
  <p class="small">あいさつや短い応答（Are you serious? など）以外の文を取り上げています。枠が太い文が挿入文です。</p>
  {''.join(blocks)}
</section>""")

    # --- 4. 会話の流れ ---
    flow = "".join(f"""
<div class="lg">
  <div class="lg-h"><span class="plabel">{l}</span><span class="role">{r}</span></div>
  <div class="lg-b"><p class="flow">{html.escape(f)}</p><p class="func">▶ {html.escape(fn)}</p></div>
</div>""" for l, r, f, fn in FLOW)
    pts = "".join(f"<li><b>{html.escape(h)}</b>：{html.escape(b)}</li>" for h, b in POINTS)
    parts.append(f"""
<section class="sec page">
  <h2><span class="num">4</span>会話の流れ（論理展開）</h2>
  <h3>場面ごとの流れ</h3>
  {flow}
  <h3>全体の構図</h3>
  <div class="overview">
    <div class="block"><div class="bh">Chris（オンライン会議が苦手）</div>
      <p>30人以上の大人数・全員が発言したがる・年功序列で順番待ち・やり直し<br>→ 3時間以上かかり昼休憩まで。アイコンタクトが使えず、チャットも禁止。</p></div>
    <div class="arrow">⇕ 対比</div>
    <div class="block"><div class="bh">Alex（オンライン会議のほうが好き）</div>
      <p>上司が4、5人に絞る・脱線しない<br>→ オフィスの会議（雑談で30分）よりスムーズ。</p></div>
    <div class="arrow">▼</div>
    <div class="block conclusion"><div class="bh">ポイント</div>
      <p>オンライン会議の良し悪しは「形式」ではなく、人数や進め方などの運営しだい。<br>Chris は職場の厳しさに不満を言いつつも、仕事そのものは好きなので転職は考えていない。</p></div>
  </div>
  <h3>解き方のポイント</h3>
  <ul class="points">{pts}</ul>
</section>""")

    css = (HERE / "style.css").read_text(encoding="utf-8") + EXTRA_CSS
    doc = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>会話文 III 解答・解説</title>
<style>{css}</style></head>
<body>
<header class="cover">
  <div class="kicker">英語 III　会話文・文挿入</div>
  <h1>オンライン会議は好き？ 嫌い？<br><small>解答・全訳・文構造・会話の流れ</small></h1>
  <ol class="toc">
    <li>設問の解答と解説・完成した会話文</li><li>全和訳</li><li>文構造（S・V・O・C 書き込み）</li><li>会話の流れ（論理展開）</li>
  </ol>
</header>
{''.join(parts)}
</body></html>"""
    OUT.write_text(doc, encoding="utf-8")
    print("wrote", OUT)


EXTRA_CSS = """
/* 会話文用 */
.small { font-size:9pt; color:#444; margin:1.5mm 0; }
.why { margin:.5mm 0 0 1mm; padding-left:1.3em; font-size:10pt; }
.why li { margin:.4mm 0; }
.dialogue .turn { display:flex; gap:2mm; margin:0 0 2.4mm; break-inside:avoid; }
.dialogue .tn { flex:none; width:6mm; font-size:8pt; color:#666; text-align:right; padding-top:.6mm; }
.dialogue .spk { flex:none; width:13mm; font-weight:bold; font-family:"Liberation Serif",serif; }
.dialogue p { margin:0; text-align:justify; line-height:1.85; }
.en-d p { font-family:"Liberation Serif","DejaVu Serif",serif; font-size:11.5pt; }
.ins { text-decoration:underline; text-decoration-thickness:1.5px; text-underline-offset:2px; font-weight:bold; }
.ins .mk { font-family:"IPAPGothic",sans-serif; font-size:8pt; font-weight:bold; border:1px solid var(--ink); padding:0 1mm; margin-right:1mm; text-decoration:none; display:inline-block; line-height:1.3; }
.ins-ja { text-decoration:underline; text-underline-offset:3px; }
.sent.is-ins { border:2px solid var(--ink); border-radius:2px; padding:1mm 2mm 2mm 10mm; }
.sent.is-ins .sn { left:1.5mm; }
.insb { display:inline-block; margin-left:2mm; font-size:8.5pt; background:var(--ink); color:#fff; padding:0 1.5mm; line-height:1.5; }
.lg-h .plabel { font-size:10pt; }
.togi .tag.nudge > span { left:1.1em; }
.togi .tag.nudge2 > span { left:1.7em; }
"""

if __name__ == "__main__":
    build()
