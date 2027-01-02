"""調査記事: まとめ買いは本当に安い？（毎朝のランキングから集計し、毎日作り直す）。
2026-12-02 本人「検索流入はしっかり対策して」→ 独自データの調査記事を毎月1本の1本目。"""
import html
import json
import statistics as st

SLUG = "report-matomegai"
PUBLISHED = "2026-12-02"


def rank_corr(rows):
    """量の順位と単価の順位の関係（-1＝量が多いほど安い、+1＝量が多いほど高い）。±0.2に届かなければ0＝関係があるとは言えない"""
    def ranks(v):
        return [sum(x < a for x in v) + (sum(x == a for x in v) + 1) / 2 for a in v]
    a, b = ranks([r["count"] for r in rows]), ranks([r["unit_price"] for r in rows])
    ma, mb = st.mean(a), st.mean(b)
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    c = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (va * vb) ** 0.5 if va and vb else 0
    return c if abs(c) >= 0.2 else 0


def bulk_stat(rows, least=8):
    """内容量の少ない側と多い側で、1単位あたりの値段の「真ん中の値」を比べる。比べられないときは None。
    2027-01-02 平均で比べていたら、極端に高い1〜2商品のせいで逆の結論になっていた（キッチンペーパー 平均-25%・真ん中+26%）。
    真ん中の値で5%以上の差があり、平均、両端3分の1どうし、全商品の順位の関係でも同じ向きのときだけ「安い(cheap)」「割高(dear)」と言う。
    差が5%未満は same、向きがそろわないときは mixed"""
    if len(rows) < least:
        return None
    ns = sorted(r["count"] for r in rows)
    cuts = []  # 同じ量の商品が両側に分かれない切れ目のうち、いちばん半々に近い所
    for v in sorted(set(ns))[:-1]:
        k = sum(n <= v for n in ns)
        if min(k, len(ns) - k) >= 3:
            cuts.append((abs(len(ns) - 2 * k), v))
    if not cuts:
        return None
    cut = min(cuts)[1]
    small = [r["unit_price"] for r in rows if r["count"] <= cut]
    large = [r["unit_price"] for r in rows if r["count"] > cut]
    if min(small) <= 0:
        return None
    k = max(3, len(ns) // 3)
    lo = [r["unit_price"] for r in rows if r["count"] <= min(cut, ns[k - 1])]
    hi = [r["unit_price"] for r in rows if r["count"] >= ns[-k] and r["count"] > cut]
    d = st.median(large) / st.median(small) - 1
    others = (st.mean(large) / st.mean(small) - 1, st.median(hi) / st.median(lo) - 1, rank_corr(rows))
    kind = ("same" if abs(d) < 0.05 else "cheap" if d < 0 and max(others) < 0
            else "dear" if d > 0 and min(others) > 0 else "mixed")
    best = min(rows, key=lambda r: r["unit_price"])
    return {"small": st.median(small), "large": st.median(large), "diff": d, "kind": kind, "n": len(rows),
            "best_count": best["count"], "med_count": st.median(ns)}


def render_bulk(site, data, cats, short, per_text_of, updated):
    """data: {slug: bulk_stat}。ふるさと納税・漫画は呼び出し側で除く"""
    e = html.escape
    rows = sorted(((s, d) for s, d in data.items() if d and s in cats), key=lambda x: x[1]["diff"])
    if len(rows) < 10:
        return None
    url = f"{site}{SLUG}.html"
    n_g = len(rows)
    n_items = sum(d["n"] for _, d in rows)
    cheap = [x for x in rows if x[1]["kind"] == "cheap"]
    flat = [x for x in rows if x[1]["kind"] in ("same", "mixed")]
    dear = [x for x in rows if x[1]["kind"] == "dear"]
    med = st.median(d["diff"] for _, d in rows)
    big_best = sum(1 for _, d in rows if d["best_count"] >= d["med_count"])
    day = updated[:10].replace("-", "/")
    title = f"まとめ買いは本当に安い？楽天の日用品{n_g}ジャンル・{n_items:,}商品の「1回あたりの値段」で調べた"
    desc = (f"楽天市場の日用品{n_g}ジャンルで、内容量の多い商品と少ない商品の1回あたりの値段を比べました。"
            f"まとめ買いが5%以上安かったのは{len(cheap)}ジャンル、" + (f"逆に割高だったのは{len(dear)}ジャンル。" if dear else f"残りの{len(flat)}ジャンルは差が小さいか、はっきり言えませんでした。") + "毎日自動で更新しています。")
    name = lambda s: short(cats[s])
    li = lambda xs: "、".join(f'<a href="{s}.html">{e(name(s))}</a>' for s, _ in xs)
    dear_html = (f"<h2>まとめ買いのほうが割高なジャンル</h2><p>{li(dear)}</p><p class=mut>大容量のほうが割高になるのは、少量の商品に安い定番品が多い、大容量はギフト向け・業務向けで別の価格帯になっている、"
                 "などの理由が考えられます（ここは記録からの推測です）。</p>" if dear else "")
    table = "".join(
        f"<tr><td><a href=\"{s}.html\">{e(name(s))}</a></td><td>{d['small']:,.1f}円</td><td>{d['large']:,.1f}円</td>"
        f"<td class={'dn' if d['kind'] == 'cheap' else ('up' if d['kind'] == 'dear' else '')}>{d['diff'] * 100:+.0f}%</td>"
        f"<td>{e(per_text_of(cats[s]))}</td></tr>" for s, d in rows)
    faq = [("日用品はまとめ買いしたほうが安い？",
            f"TANKAが比べた{n_g}ジャンルでは、内容量の多い商品のほうが5%以上安かったのは{len(cheap)}ジャンルで、"
            f"1回あたりの値段の差の中央値は{med * 100:+.0f}%でした。" + (f"{len(dear)}ジャンルでは大容量のほうが割高でした。" if dear else "")
            + f"残りの{len(flat)}ジャンルは、差が小さいか、はっきり言えませんでした。買う前に1回あたりの値段で比べるのが確実です。"),
           ("まとめ買いで損をしやすいのはどんな物？",
            ("大容量のほうが割高になったジャンルや、" if dear else "") + "差が小さいジャンルでは、まとめ買いしても得になるとは限りません。"
            "置き場所を取る物や、使い切るまでに時間がかかる物は、無理に大容量を選ばず、1回あたりが安いサイズを選ぶのがおすすめです。")]
    ld = json.dumps([
        {"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": PUBLISHED,
         "dateModified": updated[:10], "author": {"@type": "Organization", "name": "TANKA"},
         "publisher": {"@type": "Organization", "name": "TANKA"}, "mainEntityOfPage": url},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    ], ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang=ja><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>{e(title)}｜TANKA</title>
<meta name=description content="{e(desc)}">
<link rel=canonical href="{url}"><meta property=og:type content=article><meta property=og:title content="{e(title)}">
<meta property=og:description content="{e(desc)}"><meta property=og:url content="{url}"><meta property=og:site_name content="TANKA">
<script type="application/ld+json">{ld}</script>
<style>
:root{{--bg:#f5f5f7;--card:#fff;--fg:#1d1d1f;--mut:#6e6e73;--line:#e5e5ea;--acc:#bf0000;--ok:#1a7f4b}}
@media(prefers-color-scheme:dark){{:root{{--bg:#111;--card:#1c1c1e;--fg:#f2f2f7;--mut:#a1a1a6;--line:#333;--acc:#ff6b6b;--ok:#4cd28a}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.8 system-ui,sans-serif}} main{{max-width:760px;margin:auto;padding:16px}}
h1{{font-size:1.4rem;line-height:1.5;margin:.3em 0}} h2{{font-size:1.12rem;margin:1.6em 0 .4em}} .pr,.bc,.mut{{color:var(--mut);font-size:.82rem}} .bc a{{color:inherit}}
.sum{{background:var(--card);border:2px solid var(--acc);border-radius:14px;padding:12px 16px}} .sum ul{{margin:.3em 0;padding-left:1.2em}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.88rem}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:right;white-space:nowrap}}
th:first-child,td:first-child{{text-align:left;white-space:normal}} td.dn{{color:var(--ok);font-weight:700}} td.up{{color:var(--acc);font-weight:700}}
a{{color:var(--acc)}} details{{border-top:1px solid var(--line);padding:8px 0}} summary{{cursor:pointer;font-weight:600}}
</style></head><body><main>
<p class=bc><a href="./">TANKA</a> › 調査レポート</p>
<h1>{e(title)}</h1>
<p class=mut>公開 {PUBLISHED}・{day} 更新（毎朝自動で集計し直しています）・TANKA（楽天の日用品を1回あたりの値段で毎日比較しているサイト）</p>
<section class=sum><b>結論</b><ul>
<li>まとめ買い（内容量の多い商品）が<b>5%以上安かったのは{n_g}ジャンル中{len(cheap)}ジャンル</b>。1回あたりの差の中央値は{med * 100:+.0f}%</li>
<li>差が小さいか、はっきり言えないのが{len(flat)}ジャンル{f"、<b>大容量のほうが割高だったのが{len(dear)}ジャンル</b>" if dear else ""}ありました</li>
<li>各ジャンルの最安の商品は、{n_g}ジャンル中{big_best}ジャンルで「内容量が真ん中以上」の商品でした</li></ul></section>

<h2>調べ方</h2>
<p>TANKAは楽天市場の日用品の値段と内容量を毎朝読み取り、1枚・1回・100mlなどあたりの値段に直して比べています。
今回は、掲載が8商品以上ある日用品{n_g}ジャンル（ふるさと納税・漫画の全巻セットは除く）について、商品を内容量の順に並べ、
<b>少ない側</b>と<b>多い側</b>の、1回あたりの値段の真ん中の値（中央値）を比べました。極端に高い商品に引っぱられないように、平均、両端の3分の1どうし、全商品の順位で見ても同じ向きになったジャンルだけを「安い」「割高」としています。同じ商品のショップ違いは、最安の出品1つにまとめています。</p>

<h2>まとめ買いが安いジャンル</h2>
<p>{li(cheap[:12]) or "なし"}{"など" if len(cheap) > 12 else ""}</p>

{dear_html}<h2>差が小さい、またははっきり言えないジャンル</h2>
<p>{li(flat) or "なし"}</p>

<h2>全ジャンルの結果</h2>
<div class="box tw"><table><thead><tr><th>ジャンル</th><th>量が少ない側</th><th>量が多い側</th><th>差</th><th>単位</th></tr></thead><tbody>{table}</tbody></table>
<p class=mut>「差」がマイナスなら、まとめ買いのほうが1回あたり安いという意味です。値段はポイント・送料を含まない商品価格です。</p></div>

<h2>どう使うか</h2>
<div class=box><ul>
<li>まとめ買いが安いジャンルは、楽天スーパーセールや買い回りの時期に大容量を選ぶと得をしやすい</li>
<li>差が小さいジャンルは、置き場所や使い切るまでの期間で選んでよい</li>
<li>どのジャンルでも、最後は<b>1回あたりの値段</b>で比べるのが確実です（<a href="calc.html">単価計算ツール</a>）</li></ul></div>

<section class=box><h2 style="margin-top:0">よくある質問</h2>{''.join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)}</section>
<p class=mut>注意: 毎朝1回の記録で、タイムセール・クーポン・ショップごとのポイントアップは含みません。対象はTANKAが掲載している商品だけです。</p>
<p class=pr style="margin-top:16px">PR：このサイトは楽天アフィリエイトなどの広告で運営しています。<a href="./">トップへ戻る</a>・<a href="report-blackfriday-2026.html">調査：楽天セールで日用品は安くなる？</a>・<a href="about.html">このサイトについて</a></p>
</main></body></html>"""
