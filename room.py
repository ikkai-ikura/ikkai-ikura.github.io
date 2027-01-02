"""楽天ROOM用のネタ帳ページ（本人だけが使う。検索エンジンには載せない）。
毎日のビルドで、日替わりの2ジャンルから「コスパ最強（なければ最安）」の商品と紹介文を作る。
商品リンクはアフィリエイトではない普通の商品ページ（本人がクリックしても自己クリックにならないように）。"""
import html
import json
import re
from datetime import datetime

# 紹介文のハッシュタグ（ジャンルの区分ごと）
TAGS = {
    "baby": "#赤ちゃん #育児グッズ", "pet": "#ペットのいる暮らし", "laundry": "#洗濯 #家事楽",
    "paper": "#日用品ストック", "care": "#バスタイム", "food": "#食費節約", "eye": "#コンタクト",
    "furusato": "#ふるさと納税 #返礼品", "manga": "#漫画 #全巻セット",
}
# 「洗濯・キッチン」の中の台所の物に #洗濯 が付いていた（2027-01-02 ブリタ）
KITCHEN = {"dishwasher-tablet", "dish-soap-refill", "brita-cartridge", "kitchen-paper", "food-wrap"}


def amt(v):
    """量の表示: 1.8kg を「2kg」と丸めない（2026-12-18）。100以上か整数なら小数なし、それ以外は小数2桁まで"""
    return f"{v:,.0f}" if v >= 100 or abs(v - round(v)) < 0.005 else f"{v:.2f}".rstrip("0")


def pick_day(cands, n=2, today=None):
    """候補（報酬の目安が大きい順）を1日ごとにずらして n 件選ぶ。毎日投稿するので日替わり（2026-11-27〜）"""
    if not cands:
        return []
    start = ((today or datetime.now()).toordinal() * n) % len(cands)
    return [cands[(start + i) % len(cands)] for i in range(min(n, len(cands)))]


def pick_new(cands, shown, today, n=2):
    """まだネタ帳に出したことのない商品から n 件（候補は報酬の目安が大きい順）。
    shown = {商品コード: 最後に出した日}。同じ日に2回ビルドしても同じ商品になるよう、今日出した分を先に使う。
    新しい商品が足りない日は、出したのがいちばん古い商品で埋める（2026-11-29 本人「もう投稿したやつ」で日替わり順送りから変更）"""
    if not cands:
        return []
    picked = [c for c in cands if shown.get(c["code"]) == today][:n]
    seen = {c["code"] for c in picked}
    # 2026-12-06 本人「もう投稿してあるやつ」: 同じジャンルの別ショップ・別サイズ（貼るカイロ240枚など）が数日おきに出ていた。
    # ジャンルごとに最後に出した日を "g:<slug>" で覚え、出したのが古いジャンルから選ぶ（同じ日なら元の並び＝報酬の目安順）
    cands = sorted(cands, key=lambda c: shown.get("g:" + c.get("slug", ""), ""))
    for c in cands:
        if len(picked) >= n:
            break
        if c["code"] not in shown and c["code"] not in seen:
            picked.append(c)
            seen.add(c["code"])
    for c in sorted(cands, key=lambda c: shown.get(c["code"], "")):
        if len(picked) >= n:
            break
        if c["code"] not in seen:
            picked.append(c)
            seen.add(c["code"])
    for c in picked:
        shown[c["code"]] = today
        if c.get("slug"):
            shown["g:" + c["slug"]] = today
    return picked


def pick_week(cands, n=10, today=None):
    """候補（報酬の目安が大きい順）を週ごとにずらして n 件選ぶ。同じ週は同じ10件"""
    if not cands:
        return []
    week = (today or datetime.now()).isocalendar()[1]
    start = (week * n) % len(cands)
    return [cands[(start + i) % len(cands)] for i in range(min(n, len(cands)))]


# 最後のひとこと（使った感想にはしない＝使っていない商品の体験談を作らない。事実やちょっとしたコツだけ）
ONE = {
    "manga": ["一気読みしたい人に。", "中古でも全巻そろえるならこの値段はかなり安いと思います。", "年末年始の一気読み用にどうぞ。",
              "バラで買うより全巻セットのほうがずっと安く済みます。"],
    "furusato": ["今年の控除に入るのは12/31の寄付まで。年末は発送が遅れやすいので早めがおすすめ。",
                 "日用品の返礼品は、届いてから使い道に困らないのがいいところ。", "寄付額あたりの量で選ぶと差がはっきり出ます。"],
    "baby": ["成長が早いので、サイズアウトだけ注意して買う量を決めるのがコツ。", "夜中に切らすと困るので、ストックはひとつ多めに。",
             "パックの値段ではなく、1枚あたりで比べるのがコツ。"],
    "pet": ["毎日使うものだから、1枚・1回あたりの差が月で大きく効いてきます。", "重い・かさばるものは玄関まで届くネット買いがラク。"],
    "": ["ストックが切れる前に買っておくと安心。", "楽天のセールやお買い物マラソンの日に買い足すとさらにお得。",
         "かさばるけど、この単価ならまとめ買いアリだと思います。", "毎回買うものだから、1回あたりの値段で選ぶのがいちばん。",
         "重いものはネットで玄関まで届くのがラク。", "箱の大きさより、1回あたりの値段で選ぶのがコツ。"],
}


def one_liner(c):
    """商品ごとに決まった1つを選ぶ（同じ日は同じ文。日が変わると入れ替わる）"""
    pool = ONE["manga"] if c["kind"] == "manga" or c.get("manga") else ONE["furusato"] if c["furusato"] else ONE.get(c["group"], ONE[""])
    h = sum(ord(ch) for ch in c["code"]) + datetime.now().toordinal()
    return pool[h % len(pool)]


# 2026-12-04 本人共有の型: ①たった1人 ②毎日のモヤっと（問いかけ・体験談は書かない）③ラクな未来（実データの数字）④最後に商品をそっと置く
PAIN = {
    "baby": "夜中のおむつ替えで「あと数枚しかない…」と焦ること、ありませんか？",
    "pet": "ペット用品、気づいたら残りわずかで、近所で割高なのを買い足すこと、ありませんか？",
    "laundry": "洗剤や詰め替え、切れてから慌てて割高なのを買うこと、ありませんか？",
    "eye": "コンタクト代、毎月じわじわ重くないですか？",
    "furusato": "ふるさと納税、何を選べば得なのか毎年迷いませんか？",
    "manga": "続きが気になって、1冊ずつ買い足していませんか？",
}

# よく出るジャンルは、ジャンルそのものの悩みにする（区分の悩みだと「電池なのに紙もの」のようにずれる）
PAIN_SLUG = {
    "dolce-gusto-capsule": "ドルチェグストのカプセル、1杯いくらか計算したこと、ありますか？",
    "nespresso-capsule": "ネスプレッソのカプセル、毎日飲むと1か月でいくらになるか、気になりませんか？",
    "brita-cartridge": "ブリタのカートリッジ、交換の時期が来るたびに値段を見て迷うこと、ありませんか？",
    "gillette-blades": "ジレットの替刃、高くてつい長く使いすぎること、ありませんか？",
    "schick-blades": "シックの替刃、高くてつい長く使いすぎること、ありませんか？",
    "hana-celeb": "鼻セレブ、好きだけど高くて少しずつ使っていませんか？",
    "pampers": "パンパース、同じサイズでもお店で1枚の値段が違うこと、知っていますか？",
    "merries": "メリーズ、同じサイズでもお店で1枚の値段が違うこと、知っていますか？",
    "royal-canin-cat": "ロイヤルカナン、前より高くなったなと感じること、ありませんか？",
    "royal-canin-dog": "ロイヤルカナン、前より高くなったなと感じること、ありませんか？",
    "savas": "ザバス、袋の大きさで100gの値段がけっこう違うこと、知っていますか？",
    "coffee-beans": "コーヒー豆、毎回なんとなく選んで、100gあたりいくらか見ていないこと、ありませんか？",
    "pack-rice": "ごはんを炊き忘れた日、近所で割高なパックご飯を買うこと、ありませんか？",
    "bath-salt": "寒い日のお風呂、入浴剤を毎日使うと高くつきそう…と思うこと、ありませんか？",
    "beer-350ml": "ビールのケース、お店から持ち帰るのが重くて大変じゃないですか？",
    "chuhai-350ml": "チューハイを1本ずつ買っていて、けっこうな出費になっていませんか？",
    "cat-food-wet": "猫缶、毎日あげると、まとめ買いの値段が気になりませんか？",
    "adult-diaper-pants": "大人用おむつ、毎月の出費になるから、少しでも抑えたいと思いませんか？",
    "cat-churu": "ちゅ〜るの買い置き、気づいたら残り数本だったこと、ありませんか？",
    "aa-battery": "リモコンや時計の電池が切れたとき、家に買い置きがなくて困ったこと、ありませんか？",
    "kairo": "寒い朝、カイロを切らしていて「今日に限って…」となること、ありませんか？",
    "kairo-mini": "寒い朝、カイロを切らしていて「今日に限って…」となること、ありませんか？",
    "furusato-ikura": "ふるさと納税のいくら、寄付額と量がバラバラで、どれがお得か分かりにくくないですか？",
    "furusato-hotate": "ふるさと納税のホタテ、1kgでいくらの寄付なのか比べにくくないですか？",
    "furusato-pork": "毎日のおかずの豚肉、ふるさと納税でまとめてもらうならどれが多いか迷いませんか？",
    "furusato-hamburg": "忙しい日の夕飯、冷凍ハンバーグのストックがあったら…と思うことありませんか？",
    "kani": "年末のカニ、どれが本当に安いのか重さがバラバラで比べにくくないですか？",
    "furusato-kani": "ふるさと納税のカニ、寄付額と重さがバラバラで、どれがお得か分かりにくくないですか？",
    "osechi": "おせち、何人前でいくらなのか、商品ごとに比べにくくないですか？",
    "honetori-saba": "焼き魚は食べたいけれど、骨を取るのが面倒で買わない日、ありませんか？",
    "honetori-sake": "お弁当の鮭、朝に骨を抜くのが手間に感じること、ありませんか？",
    "rice": "お米の重い袋、スーパーから持ち帰るのがつらくないですか？",
    "water-2l": "2Lの水、ケースで持ち帰るのは重すぎませんか？",
    "tea-500ml": "毎日のペットボトルのお茶、コンビニで買うと地味に高くないですか？",
    "toilet-paper-double": "トイレットペーパー、かさばって持ち帰るのが面倒じゃないですか？",
    "toilet-paper-single": "トイレットペーパー、かさばって持ち帰るのが面倒じゃないですか？",
    "tissue": "ティッシュの箱、家じゅうで使うとすぐなくなりませんか？",
    "garbage-bag-45l": "ゴミの日の朝に「袋がない」と焦ること、ありませんか？",
    "dishwasher-tablet": "食洗機の洗剤、毎回なんとなく同じ箱を買っていませんか？",
    "mask": "マスク、気づくと箱が空になっていませんか？",
    "baby-formula": "ミルク缶、思ったより早く空になりませんか？",
    "cat-litter": "猫砂の重い袋、持ち帰るのがひと苦労じゃないですか？",
    "pet-sheet": "ペットシーツ、すぐなくなるのにかさばって買いに行くのが面倒じゃないですか？",
    "pet-sheet-wide": "ペットシーツ、すぐなくなるのにかさばって買いに行くのが面倒じゃないですか？",
}


def future(c):
    """③ 相場（ページと同じ真ん中の値段。2027-01-02 まで平均を使っていて「浮く」割合が大きく出ていた）と比べて、どれだけ浮くか。数字が出せないときは空"""
    avg = c.get("med") or 0
    if c["furusato"] or c["kind"] == "manga" or c.get("manga") or not avg or avg <= c["unit_price"]:
        return ""
    pct = (1 - c["unit_price"] / avg) * 100
    if pct < 10:
        return ""
    s = f"このジャンルの相場（真ん中の値段）は{avg:,.1f}円/{c['unit']}。これなら同じ量でも約{pct:.0f}%浮きます。"
    if c.get("slug") in ("osechi", "kani"):  # 買い置きしない食べ物にストックの話は合わない（2026-12-17）
        return s
    return s + f"{amt(c['count'])}{c['base']}入りなので、しばらく買い足しを気にしなくていいのもラク。"


def comment(c):
    """ROOMの紹介文（本人の言葉に直してもらう前提の下書き）。悩み→ラクな未来→商品の順"""
    tags = "#楽天ROOM #コスパ " + ("#キッチン #家事楽" if c.get("slug") in KITCHEN else TAGS.get(c["group"], "#まとめ買い"))
    key = "manga" if c["kind"] == "manga" or c.get("manga") else "furusato" if c["furusato"] else c["group"]
    pain = PAIN_SLUG.get(c.get("slug", "")) or PAIN.get(key, "毎回なんとなく買っている日用品、1回あたりいくらか気にしたことありますか？")
    if c.get("manga"):
        item = f"全巻セットなら1冊あたり{c['unit_price']:,.0f}円。まとめて買うならこのセットがいちばん安かったです。"
    elif c["furusato"]:
        item = f"寄付{c['price']:,}円で{amt(c['count'])}{c['base']}。寄付額あたりの量で比べるとこれが多くもらえます。"
    else:
        genre = re.sub("（[^）]*）", "", c["genre"])  # 「（互換含む）」はページ名の言い方なので、商品の紹介では外す
        item = f"{genre}、{amt(c['count'])}{c['base']}入りで{c['unit_price']:,.1f}円/{c['unit']}" + ("（送料込み）。" if c.get("fs") else "（送料は別）。")
        if c["kind"] == "cospa":
            item += f"★{c['rating']:.1f}（レビュー{c['reviews']:,}件）です。"
    if c["kind"] == "sold":  # 夜の売れ筋枠（実際にTANKAから買われたジャンル。商品そのものが売れたとは書かない）
        rank = "いまの最安です。" if c["rank"] == 0 else f"安い順で{c['rank'] + 1}番目です。"
        return (f"{pain}{future(c)}【売れ筋：{c['genre']}】比較サイトTANKAから実際に買われたことのあるジャンル。"
                f"{item}毎日値段をチェックしていて、{rank} {tags} #売れ筋")
    if c["kind"] == "rateup":  # 料率アップ中の商品（最安とは限らないので順位をそのまま書く）
        rank = "いまの最安です。" if c["rank"] == 0 else f"安い順で{c['rank'] + 1}番目です。"
        return f"{pain}{future(c)}{item}毎日値段をチェックしていて、{rank} {tags}"
    if c["kind"] == "cospa":  # 評価で選んだ枠は相場の1.3倍まで入るので「最安」とは書かない（2026-12-15）
        return f"{pain}{future(c)}{item}毎日値段をチェックしていて、評価の高い商品の中から選びました。 {tags}"
    return f"{pain}{future(c)}{item}毎日値段をチェックしていて、いまの最安クラスです。 {tags}"


def render_room(picks, updated):
    e = html.escape
    cards = ""
    for i, c in enumerate(picks, 1):
        txt = comment(c)
        when = "🌙 夜の1件（売れ筋）" if c["kind"] == "sold" else "☀ 朝の1件（コスパ）"
        cards += (f"<li class=c data-id='{e(c['code'])}'><img src='{e(c['img'])}' alt='' loading=lazy>"
                  f"<div><p class=w>{when}{'・料率アップ中 ' + format(c['rateup']['rate'], 'g') + '%（通常' + format(c['rateup']['base'], 'g') + '%）' if c.get('rateup') else ''}</p><b>{e(c['genre'])}</b><p class=n>{e(c['name'][:70])}</p>"
                  f"<textarea readonly rows=4>{e(txt)}</textarea>"
                  f"<p class=b><button type=button class=go data-u='https://room.rakuten.co.jp/mix?itemcode={e(c['code'])}&amp;scid=we_room_upc60'>コピーしてROOMの投稿画面を開く</button>"
                  f"<button type=button class=cp>紹介文だけコピー</button>"
                  f"<a href='{e(c['item_url'])}' target=_blank rel=noopener>商品ページ</a>"
                  f"<label><input type=checkbox class=dn> 投稿した</label></p></div></li>")
    return f"""<!doctype html><html lang=ja><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>ROOMネタ帳（非公開）｜TANKA</title><meta name=robots content="noindex,nofollow">
<style>:root{{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--card:#f5f5f7;--line:#e3e3e8;--acc:#bf0000}}
@media(prefers-color-scheme:dark){{:root{{--bg:#111;--fg:#f2f2f7;--mut:#a1a1a6;--card:#1c1c1e;--line:#333;--acc:#ff6b6b}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,sans-serif}}
main{{max-width:760px;margin:auto;padding:16px}}h1{{font-size:1.3rem;margin:.2em 0}}.mut{{color:var(--mut);font-size:.85rem}}
ol{{list-style:none;padding:0;display:grid;gap:12px}}.c{{display:flex;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px}}
.c img{{width:72px;height:72px;object-fit:contain;background:#fff;border-radius:8px;flex:none}}.c div{{min-width:0;flex:1}}
.n{{margin:2px 0;font-size:.82rem;color:var(--mut)}}textarea{{width:100%;font:inherit;font-size:.85rem;border:1px solid var(--line);border-radius:8px;padding:6px;background:var(--bg);color:var(--fg)}}
.b{{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:6px 0 0;font-size:.9rem}}
.go{{font:inherit;font-weight:700;padding:8px 14px;border:0;border-radius:8px;background:var(--acc);color:#fff;cursor:pointer}}
.cp{{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);cursor:pointer}}
.w{{margin:0;font-size:.8rem;font-weight:700;color:var(--acc)}}.c.done{{opacity:.5}}a{{color:var(--acc);font-weight:600}}</style></head><body><main>
<h1>楽天ROOM ネタ帳</h1>
<p class=mut>あなた専用のページです（検索エンジンには載せていません）。毎朝2商品が入れ替わります。<b>朝に☀の1件、夜に🌙の1件</b>を投稿してください（🌙はTANKAから実際に買われたジャンルの商品です）。値段も毎日更新されます（最終更新 {e(updated)}）。</p>
<p class=mut>使い方：①「コピーしてROOMの投稿画面を開く」を押す ② 開いた投稿画面のコメント欄に貼り付け（Ctrl＋V／スマホは長押し→ペースト）③「投稿」④ この画面に戻って「投稿した」にチェック。投稿画面が開かないときは「紹介文だけコピー」→「商品ページ」→</p><p class=mut> 商品ページの「ROOMに投稿」を押して貼り付けて投稿（最後のひとことも自動で入っています。実際に使っている商品なら、自分の感想に変えるとさらに良いです）。商品ページのリンクはアフィリエイトではないので、押しても問題ありません。</p>
<ol>{cards}</ol></main>
<script>
(function(){{
  var KEY='tanka_room_done'; var done={{}}; try{{done=JSON.parse(localStorage.getItem(KEY)||'{{}}')}}catch(e){{}}
  [].forEach.call(document.querySelectorAll('.c'),function(li){{
    var id=li.dataset.id, cb=li.querySelector('.dn'), ta=li.querySelector('textarea');
    if(done[id]){{cb.checked=true;li.classList.add('done')}}
    cb.addEventListener('change',function(){{done[id]=cb.checked;li.classList.toggle('done',cb.checked);try{{localStorage.setItem(KEY,JSON.stringify(done))}}catch(e){{}}}});
    function copy(){{return (navigator.clipboard?navigator.clipboard.writeText(ta.value):Promise.reject()).catch(function(){{ta.select();document.execCommand('copy')}})}}
    li.querySelector('.cp').addEventListener('click',function(){{var b=this;copy().then(function(){{b.textContent='コピーしました';setTimeout(function(){{b.textContent='紹介文だけコピー'}},1500)}})}});
    var go=li.querySelector('.go');
    go.addEventListener('click',function(){{var w=window.open(go.dataset.u,'_blank','noopener');copy().then(function(){{go.textContent='コピー済み・投稿画面で貼り付け';}});}});
  }});
}})();
</script></body></html>"""
