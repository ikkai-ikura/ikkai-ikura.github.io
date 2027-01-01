"""食品の消費税 8%→1%（2027-04-01〜2029-03-31）: 値段の保存と「今買う・4月まで待つ」ページ。
- snapshot(): 商品ごとの値段を週1回（月曜始まりの週ごと。3/25〜4/14は毎日）docs/tax2027/ に残す。items_history.json は14日分しか残らないため。
  食品だけでなく日用品も残すのは、減税の影響とふつうの値動きを分けて比べるため（日用品は税率が変わらない）。
- render_tax(): ページ本体。PUBLISHED が空の間は build.py がページを作らない（本人の確認待ち）。
根拠: 国税庁「飲食料品に係る２年間の消費税率引下げに関するQ&A」（令和8年9月版・成立前）。公開前に最新版を確認すること。"""
import html
import json
from datetime import date, timedelta

SLUG = "shokuhin-shouhizei-2027"
PUBLISHED = ""  # 例 "2027-01-04"。本人のOKが出たら入れる
FOOD = ["rice", "pack-rice", "water-2l", "tea-500ml", "sparkling-water-500ml", "coffee-beans", "stick-latte",
        "protein", "protein-soy", "canola-oil", "soy-sauce", "baby-formula", "liquid-milk", "kani", "honetori-saba", "honetori-sake"]
RATIO = 1.01 / 1.08
NTA_QA = "https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/pdf/0026008-127_qa.pdf"
NTA_SCOPE = "https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/pdf/qa/03-01.pdf"


def snap_key(today):
    """保存ファイルの名前。ふだんは週の月曜日、税率が変わる前後は毎日。2027年7月以降は保存しない"""
    d = date.fromisoformat(today)
    if d > date(2027, 6, 30):
        return None
    if date(2027, 3, 25) <= d <= date(2027, 4, 14):
        return today
    return (d - timedelta(days=d.weekday())).isoformat()


def snapshot(out, today, snaps):
    """snaps = {slug: rows}。同じ週にもう記録があるジャンルは触らず、取れていなかったジャンルだけ足す"""
    key = snap_key(today)
    if not key or not snaps:
        return 0
    path = out / "tax2027" / f"{key}.json"
    path.parent.mkdir(exist_ok=True)
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    added = 0
    for slug, rows in snaps.items():
        if slug in data or not rows:
            continue
        # [商品コード, 商品名, 価格(税込), 量, 単価, 送料無料, ポイント倍率]
        data[slug] = {"d": today, "rows": [[r["code"], r["name"][:60], r["price"], r["count"], round(r["unit_price"], 3),
                                            int(bool(r["free_ship"])), r.get("point", 1)] for r in rows]}
        added += 1
    if added:
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return added


def _best(s):
    """summary.json の1ジャンル分から、最安の商品（名前・価格・単価・リンク・送料無料か）"""
    t = next((x for x in s.get("top10", []) if x["u"] == s["url"]), None) or (s.get("top10") or [None])[0]
    return t


FAQ = [
    ("食品の消費税はいつから1%になる？", "2027年4月1日からです。2029年3月31日までの2年間、飲食料品の税率が8%から1%になります。"),
    ("何がどれくらい安くなる？", "本体の値段が同じなら、税込で約6.5%安くなります（1.08が1.01になるため）。税込5,000円の食品なら約4,676円で、差は約324円です。お店が本体の値段を変えれば、差はこれより大きくも小さくもなります。"),
    ("対象になる食品は？", "いま税率8%の飲食料品と同じ範囲です。お米・ペットボトルの水やお茶・コーヒー豆・食用油・しょうゆ・粉ミルクなどが入ります。お酒と外食は対象外です。"),
    ("トイレットペーパーや洗剤、ペットフードも安くなる？", "なりません。日用品とペットフードは飲食料品ではないので、税率は10%のままです。"),
    ("3月に注文して4月に届いたら何%？", "お店が2026年中から出している条件のまま3月までに注文を受けた通販は、届くのが4月でも8%のままになることがあります。1%で買いたいなら、4月1日以降に注文するのが確実です。"),
    ("ふるさと納税の寄付額も安くなる？", "ふるさと納税は買い物ではなく寄付なので、寄付額に消費税はかかりません。減税で寄付額が自動的に下がることはありません。"),
]


def render_tax(site, summary, cats, short, updated, ga=""):
    e = html.escape
    yen = lambda v: f"{v:,.0f}"
    up = lambda v: f"{v:,.0f}" if v >= 100 else f"{v:.1f}"
    rows = []
    for sl in FOOD:
        if sl not in summary or sl not in cats or sl == "kani":  # カニは3月には時期が終わる
            continue
        b = _best(summary[sl])
        if b:
            rows.append((sl, short(cats[sl]), cats[sl]["unit"], b, b["p"] * (1 - RATIO)))
    rows.sort(key=lambda r: -r[4])
    trs = "".join(
        f"<tr><th scope=row><a href='{sl}.html'>{e(nm.split('（')[0])}</a></th>"
        f"<td>{yen(b['p'])}円<small>{up(b['up'])}円/{e(un)}</small></td>"
        f"<td><b>{yen(b['p'] * RATIO)}円</b><small>{up(b['up'] * RATIO)}円/{e(un)}</small></td><td class=d>−{yen(df)}円</td></tr>"
        for sl, nm, un, b, df in rows)
    day = f"{int(updated[:4])}年{int(updated[5:7])}月{int(updated[8:10])}日"
    top = rows[0] if rows else None
    url = f"{site}{SLUG}.html"
    title = "食品の消費税1%はいつから？いくら安くなる？今買う・4月まで待つの目安｜TANKA"
    desc = "2027年4月1日から食品の消費税が8%から1%に。お米・水・コーヒー豆・粉ミルクなどが税込でいくら安くなるかを、楽天市場の今日の値段で計算。今買うか4月まで待つかの目安も。"
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": title.split("｜")[0], "description": desc,
           "datePublished": PUBLISHED or updated[:10], "dateModified": updated[:10], "mainEntityOfPage": url,
           "author": {"@type": "Organization", "name": "TANKA", "url": site}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    return f"""<!doctype html><html lang=ja><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
{ga}<title>{e(title)}</title><meta name=description content="{e(desc)}"><link rel=canonical href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content=article>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>:root{{--bg:#f5f5f7;--card:#fff;--fg:#1d1d1f;--mut:#6e6e73;--line:#e5e5ea;--acc:#bf0000}}
@media(prefers-color-scheme:dark){{:root{{--bg:#111;--card:#1c1c1e;--fg:#f2f2f7;--mut:#a1a1a6;--line:#333;--acc:#ff6b6b}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 system-ui,sans-serif}} main{{max-width:720px;margin:auto;padding:14px 16px 40px}}
a{{color:inherit}} .bc{{color:var(--mut);font-size:.8rem}} h1{{font-size:1.35rem;line-height:1.4;margin:.3em 0 .5em}} h2{{font-size:1.12rem;margin:1.7em 0 .5em}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}} .key{{border:2px solid var(--acc)}} .key p{{margin:.3em 0}}
.calc{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}} .calc input{{font:inherit;font-size:1.2rem;width:7.5em;padding:8px 10px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--fg)}}
.calc output b{{color:var(--acc);font-size:1.4rem}} table{{width:100%;border-collapse:collapse;font-size:.92rem;background:var(--card);border-radius:14px;overflow:hidden}}
th,td{{padding:9px 8px;border-bottom:1px solid var(--line);text-align:right;vertical-align:top;white-space:nowrap}} th[scope=row]{{text-align:left;white-space:normal;font-weight:600}}
thead th{{color:var(--mut);font-weight:500;font-size:.78rem}} thead th:first-child{{text-align:left}} small{{display:block;color:var(--mut);font-size:.74rem;font-weight:400;line-height:1.5}} .d{{color:var(--acc);font-weight:700}}
.three{{display:grid;gap:10px}} .three h3{{font-size:1rem;margin:0 0 .2em}} .three p{{margin:0;font-size:.94rem}} li{{margin:.35em 0}} ul{{padding-left:1.2em;margin:.4em 0}}
details{{border-top:1px solid var(--line);padding:10px 0}} summary{{cursor:pointer;font-weight:600}} details p{{margin:.4em 0 0}} .src{{color:var(--mut);font-size:.8rem}}</style></head><body><main>
<div class=bc><a href="./">TANKA</a> › PR：楽天アフィリエイトを利用しています</div>
<h1>食品の消費税が1%に。今買う？4月まで待つ？</h1>
<div class="box key"><p><b>2027年4月1日から2年間、食品の消費税が8%から1%になります。</b>本体の値段が同じなら、税込で<b>約6.5%</b>安くなります。</p>
<p>3月までに使う分は今買い、<b>4月以降に使う買い置きだけ待つ</b>のが目安です。</p></div>
<h2>いくら安くなる？</h2>
<div class="box calc"><label for=p>今の税込価格</label><input id=p type=number inputmode=numeric value=5000 min=0><span>円</span><output id=o for=p>4月は約<b>4,676円</b>（−324円）</output></div>
<h2>楽天の今日の最安で計算すると</h2>
<table><thead><tr><th>食品</th><th>今（8%）</th><th>4月の目安</th><th>差</th></tr></thead><tbody>{trs}</tbody></table>
<p class=src>{day}時点のTANKAの最安の商品で計算。4月の目安は、本体の値段が変わらない場合です。実際の4月の値段は、お店が決めます。</p>
<h2>今買うもの・待つもの</h2>
<div class=three><div class=box><h3>今買っていい</h3><p>3月までに食べたり飲んだりする分。粉ミルクや液体ミルクのように、切らすと困るもの。セールやポイントで6.5%より得になるときも、待つ理由はありません。</p></div>
<div class=box><h3>4月まで待つと得しやすい</h3><p>4月以降に使う買い置き。{f"今日の最安だと、{e(top[1])}の{yen(top[3]['p'])}円の商品で約{yen(top[4])}円の差です。" if top else ""}日持ちする水・お茶・コーヒー豆・油などのまとめ買いは、3月は少なめにして4月に回せます。</p></div>
<div class=box><h3>待っても変わらない</h3><p>トイレットペーパー・洗剤・おむつなどの日用品、ペットフード、お酒。税率は10%のままなので、<a href="./">安いときに買って</a>大丈夫です。</p></div></div>
<h2>気をつけること</h2><ul>
<li><b>必ず6.5%下がるとは限りません。</b>減税の前後に本体の値段を上げるお店やメーカーもありえます。</li>
<li><b>2〜5月は値段の見方に注意。</b>2〜3月に「1%の税込価格」、4〜5月に「8%の税込価格」を、断り書きつきで表示してもよい決まりです。買い物かごの支払額で確かめてください。</li>
<li><b>1%で買うなら注文は4月1日以降に。</b>3月までに注文した分は、届くのが4月でも8%のままのことがあります。</li></ul>
<h2>本当に安くなったか、TANKAが記録します</h2>
<p>TANKAは楽天市場の同じ商品の値段を毎週保存しています。4月に、減税の前と後で実際にいくら変わったかをこのページで発表します。</p>
<h2>よくある質問</h2><div class=box>{faq}</div>
<p class=src>出典：国税庁「<a href="{NTA_QA}" rel=noopener>飲食料品に係る２年間の消費税率引下げに関するQ&amp;A</a>」「<a href="{NTA_SCOPE}" rel=noopener>軽減税率制度に関するQ&amp;A（個別事例編）</a>」。このページは一般的な説明です。</p>
<p class=src><a href="./">トップへ戻る</a></p></main>
<script>(function(){{var p=document.getElementById('p'),o=document.getElementById('o');p.addEventListener('input',function(){{var v=Math.max(0,+p.value||0),a=Math.round(v*1.01/1.08);
o.innerHTML='4月は約<b>'+a.toLocaleString('ja-JP')+'円</b>（−'+(v-a).toLocaleString('ja-JP')+'円）'}})}})()</script></body></html>"""
