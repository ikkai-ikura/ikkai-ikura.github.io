"""楽天ROOM用のネタ帳ページ（本人だけが使う。検索エンジンには載せない）。
毎日のビルドで、日替わりの2ジャンルから「コスパ最強（なければ最安）」の商品と紹介文を作る。
商品リンクはアフィリエイトではない普通の商品ページ（本人がクリックしても自己クリックにならないように）。"""
import html
import json
from datetime import datetime

# 紹介文のハッシュタグ（ジャンルの区分ごと）
TAGS = {
    "baby": "#赤ちゃん #育児グッズ", "pet": "#ペットのいる暮らし", "laundry": "#洗濯 #家事楽",
    "paper": "#日用品ストック", "care": "#バスタイム", "food": "#食費節約", "eye": "#コンタクト",
    "furusato": "#ふるさと納税 #返礼品", "manga": "#漫画 #全巻セット",
}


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
             "1枚あたりで比べると、ケース買いの安さがよく分かります。"],
    "pet": ["毎日使うものだから、1枚・1回あたりの差が月で大きく効いてきます。", "重い・かさばるものは玄関まで届くネット買いがラク。"],
    "": ["ストックが切れる前に買っておくと安心。", "楽天のセールやお買い物マラソンの日に買い足すとさらにお得。",
         "かさばるけど、この単価ならまとめ買いアリだと思います。", "毎回買うものだから、1回あたりの値段で選ぶのがいちばん。",
         "重いものはネットで玄関まで届くのがラク。", "置き場所があるなら、ケース買いがいちばん安く済みます。"],
}


def one_liner(c):
    """商品ごとに決まった1つを選ぶ（同じ日は同じ文。日が変わると入れ替わる）"""
    pool = ONE["manga"] if c["kind"] == "manga" or c.get("manga") else ONE["furusato"] if c["furusato"] else ONE.get(c["group"], ONE[""])
    h = sum(ord(ch) for ch in c["code"]) + datetime.now().toordinal()
    return pool[h % len(pool)]


def comment(c):
    """ROOMの紹介文（本人の言葉に直してもらう前提の下書き）"""
    tags = "#楽天ROOM #コスパ " + TAGS.get(c["group"], "#まとめ買い")
    if c["kind"] == "sold":  # 夜の売れ筋枠（実際にTANKAから買われたジャンル。商品そのものが売れたとは書かない）
        per = f"1冊あたり{c['unit_price']:,.0f}円" if c.get("manga") else (
            f"寄付{c['price']:,}円で{c['count']:,.0f}{c['base']}" if c["furusato"] else f"{c['unit_price']:,.1f}円/{c['unit']}")
        rank = "いまの最安です。" if c["rank"] == 0 else f"安い順で{c['rank'] + 1}番目です。"
        return (f"【売れ筋：{c['genre']}】比較サイトTANKAで、実際によく買われているジャンルです。{per}。"
                f"毎日値段をチェックしていて、{rank}" + one_liner(c) + " " + tags + " #売れ筋")
    if c["furusato"]:
        head = f"【{c['genre']}】寄付{c['price']:,}円で{c['count']:,.0f}{c['base']}。寄付額あたりの量で比べるとこれが多くもらえます。"
    elif c["kind"] == "cospa":
        head = (f"【{c['genre']}のコスパ最強】{c['unit_price']:,.1f}円/{c['unit']}。★{c['rating']:.1f}（レビュー{c['reviews']:,}件）で評価も高い定番。"
                f"{c['count']:,.0f}{c['base']}入り。")
    elif c["kind"] == "manga":
        head = f"【{c['genre']}】1冊あたり{c['unit_price']:,.0f}円。全巻まとめて買うならこのセットがいちばん安かったです。"
    else:
        head = f"【{c['genre']}の最安】{c['unit_price']:,.1f}円/{c['unit']}。{c['count']:,.0f}{c['base']}入りでまとめ買い向き。"
    return head + "毎日値段をチェックしていて、いまの最安クラスです。" + one_liner(c) + " " + tags


def render_room(picks, updated):
    e = html.escape
    cards = ""
    for i, c in enumerate(picks, 1):
        txt = comment(c)
        when = "🌙 夜の1件（売れ筋）" if c["kind"] == "sold" else "☀ 朝の1件（コスパ）"
        cards += (f"<li class=c data-id='{e(c['code'])}'><img src='{e(c['img'])}' alt='' loading=lazy>"
                  f"<div><p class=w>{when}</p><b>{e(c['genre'])}</b><p class=n>{e(c['name'][:70])}</p>"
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
