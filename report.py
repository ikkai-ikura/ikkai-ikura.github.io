"""調査レポート: 楽天ブラックフライデー2026で日用品は安くなったか（TANKAの毎日の価格記録から集計）。
期間は固定なので、毎日のビルドで作り直しても数字は変わらない（記録ファイルが消えない限り）。"""
import html
import json
import statistics as st
from pathlib import Path

SLUG = "report-blackfriday-2026"
BEFORE = ("2026-11-15", "2026-11-18")   # セール前（毎朝の記録4日分）
DURING = ("2026-11-20", "2026-11-24")   # セール中 11/19 20:00〜11/25 1:59 の朝の記録
PUBLISHED = "2026-11-29"
SS_PUBLISHED = "2026-12-12"


def _low(points, a, b):
    v = [p for d, p in points if a <= d <= b]
    return min(v) if v else None


def stats(history, items_history):
    """商品ごとの値段と、ジャンルごとの最安単価を、セール前とセール中で比べる"""
    item = []
    for pts in items_history.values():
        a, b = _low(pts, *BEFORE), _low(pts, *DURING)
        if a and b:
            item.append(b / a - 1)
    genre = []
    for slug, pts in history.items():
        if slug.startswith("manga-"):
            continue
        a, b = _low(pts, *BEFORE), _low(pts, *DURING)
        if a and b:
            genre.append((slug, a, b, b / a - 1))
    n = len(item)
    return {
        "n": n,
        "same": sum(abs(x) < 0.01 for x in item),
        "down1": sum(x <= -0.01 for x in item),
        "down5": sum(x <= -0.05 for x in item),
        "up1": sum(x >= 0.01 for x in item),
        "med": st.median(item) if item else 0,
        "genre": genre,
        "g_down": [g for g in genre if g[3] <= -0.05],
        "g_up": [g for g in genre if g[3] >= 0.05],
        "g_med": st.median([g[3] for g in genre]) if genre else 0,
    }


def render_report(site, snap_path):
    """集計は report_bf2026.json に固定（items_history は14日分しか残らず、あとから再集計できないため）"""
    e = html.escape
    try:
        s = json.loads(open(snap_path, encoding="utf-8").read())
    except OSError:
        return None
    url = f"{site}{SLUG}.html"
    pct = lambda k: s[k] / s["n"] * 100
    ss_html, modified, ss = "", PUBLISHED, None
    try:  # 12月スーパーセールの結果（同じ方法で集計・固定値）
        ss = json.loads((Path(snap_path).parent / "report_ss202612.json").read_text(encoding="utf-8"))
        q = lambda k: ss[k] / ss["n"] * 100
        modified = SS_PUBLISHED
        ss_html = f"""<h2 id=supersale>追記：12月の楽天スーパーセールの結果（{SS_PUBLISHED}）</h2>
<p>同じ方法で、<b>セール前（12/1〜12/3）</b>と<b>セール中（12/5〜12/10）</b>の値段を比べました（楽天スーパーセールは12/4 20:00〜12/11 1:59）。対象は両方の期間に記録がある<b>{ss['n']:,}商品</b>です。</p>
<div class=box><ul>
<li><b>{q('same'):.0f}%の商品は値段が変わりませんでした</b>（ブラックフライデーは{pct('same'):.0f}%）</li>
<li>5%以上安くなったのは{ss['down5']:,}商品（{q('down5'):.1f}%）、1%以上高くなったのは{ss['up1']:,}商品（{q('up1'):.1f}%）。商品ごとの変化の中央値は{ss['med'] * 100:+.1f}%</li>
<li>ジャンルごとの最安単価は、{ss['g_n']}ジャンル中{ss['g_down']}ジャンルで5%以上下がりました。そのうち<b>{ss['g_back']}ジャンル（{'・'.join(ss['back_names'])}）はセールが終わった12/11〜12/12に元の値段へ戻りました</b>＝セール中だけの値段だったと考えられます</li>
<li>残りのジャンルはセール後も安いまま（セールと関係なく値下げ・出品の入れ替え・TANKA側の掲載条件の変更）でした</li></ul>
<p>結論はブラックフライデーと同じで、<b>日用品の値札はセールでもほとんど動きません</b>。ただ、水・トイレットペーパー・おむつのように、セール中だけ最安が下がるジャンルもいくつかありました。次のお買い物マラソンでは、これらのジャンルはセール中に買う価値がありそうです（ここは記録からの推測です）。</p></div>
"""
    except (OSError, ValueError, KeyError):
        pass

    bars = "".join(
        f"<div class=bar><span>{lb}</span><i style='width:{v:.1f}%' class={cl}></i><b>{v:.1f}%</b></div>"
        for lb, v, cl in (("変わらない（±1%未満）", pct("same"), "s"), ("1%以上安くなった", pct("down1"), "d"),
                          ("5%以上安くなった", pct("down5"), "d"), ("1%以上高くなった", pct("up1"), "u")))
    title = "楽天ブラックフライデー2026、日用品は本当に安くなった？1,800商品超の値段を毎日記録して調べた"
    title = title.replace("1,800商品超", f"{s['n']:,}商品")
    desc = (f"楽天ブラックフライデー（2026/11/19〜11/25）の前後で、日用品{s['n']:,}商品の値段を毎日記録して比べました。"
            f"セール中に値段が変わらなかった商品は{pct('same'):.0f}%。5%以上安くなったのは{pct('down5'):.0f}%だけでした。")
    faq = [("楽天ブラックフライデーで日用品は安くなる？",
            f"TANKAが毎日記録している{s['n']:,}商品では、セール中も{pct('same'):.0f}%の商品は値段が変わらず、5%以上安くなったのは{pct('down5'):.1f}%でした。"
            "日用品は、値段そのものよりも買い回りのポイント倍率で得をするセールだと言えます。"),
           ("12月の楽天スーパーセールまで日用品の買い物を待つべき？",
            "値段だけで見れば、多くの日用品はセールを待っても安くなりません。待つ価値があるのは、買い回りでポイント倍率を上げられる場合です。"
            "切らしそうな物は今買い、まとめ買いはセール期間にショップを分けて買うのがおすすめです。")]
    if ss:  # 2026-12-15 本人了承: スーパーセールの結果も入ったので、タイトルを「楽天セール全般」の記録に（URLは据え置き）
        title = f"楽天セールで日用品は安くなる？ブラックフライデー・スーパーセール2回の値段を毎日記録して調べた（2026年）"
        desc = (f"楽天ブラックフライデー（11月）とスーパーセール（12月）の前後で、日用品の値段を毎日記録して比べました。"
                f"値段が変わらなかった商品はブラックフライデーで{pct('same'):.0f}%、スーパーセールで{ss['same'] / ss['n'] * 100:.0f}%。"
                "セール中だけ最安が下がったジャンルも紹介します。")
        faq.insert(1, ("楽天スーパーセールで日用品は安くなる？",
                       f"12月のスーパーセールでは、記録している{ss['n']:,}商品のうち{ss['same'] / ss['n'] * 100:.0f}%は値段が変わらず、"
                       f"5%以上安くなったのは{ss['down5'] / ss['n'] * 100:.1f}%でした。水・トイレットペーパー・おむつなど、セール中だけ最安が下がるジャンルもありました。"))
    ld = json.dumps([
        {"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": PUBLISHED,
         "dateModified": modified, "author": {"@type": "Organization", "name": "TANKA"},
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
:root{{--bg:#f5f5f7;--card:#fff;--fg:#1d1d1f;--mut:#6e6e73;--line:#e5e5ea;--acc:#bf0000;--ok:#1a7f4b;--soft:#fdeceb}}
@media(prefers-color-scheme:dark){{:root{{--bg:#111;--card:#1c1c1e;--fg:#f2f2f7;--mut:#a1a1a6;--line:#333;--acc:#ff6b6b;--ok:#4cd28a;--soft:#3a1d1d}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.8 system-ui,sans-serif}} main{{max-width:760px;margin:auto;padding:16px}}
h1{{font-size:1.4rem;line-height:1.5;margin:.3em 0}} h2{{font-size:1.12rem;margin:1.6em 0 .4em}} .pr,.bc,.mut{{color:var(--mut);font-size:.82rem}} .bc a{{color:inherit}}
.sum{{background:var(--card);border:2px solid var(--acc);border-radius:14px;padding:12px 16px}} .sum ul{{margin:.3em 0;padding-left:1.2em}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:10px 0}}
.bar{{display:grid;grid-template-columns:11em minmax(0,1fr) 4em;gap:8px;align-items:center;font-size:.88rem;margin:6px 0}}
.bar i{{display:block;height:14px;border-radius:7px;min-width:2px}} .bar i.s{{background:var(--mut)}} .bar i.d{{background:var(--ok)}} .bar i.u{{background:var(--acc)}} .bar b{{text-align:right}}
@media(max-width:520px){{.bar{{grid-template-columns:1fr 3.5em}} .bar span{{grid-column:1/3}}}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.9rem}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:right;white-space:nowrap}}
th:first-child,td:first-child{{text-align:left;white-space:normal}} td.dn{{color:var(--ok);font-weight:700}} td.up{{color:var(--acc);font-weight:700}}
a{{color:var(--acc)}} details{{border-top:1px solid var(--line);padding:8px 0}} summary{{cursor:pointer;font-weight:600}}
.go{{display:inline-block;background:var(--acc);color:#fff;font-weight:700;border-radius:10px;padding:10px 16px;text-decoration:none}}
</style></head><body><main>
<p class=bc><a href="./">TANKA</a> › 調査レポート</p>
<h1>{e(title)}</h1>
<p class=mut>公開 {PUBLISHED}{"（12/12 スーパーセールの結果を<a href=#supersale>追記</a>）" if ss_html else ""}・TANKA（楽天の日用品を1回あたりの値段で毎日比較しているサイト）の価格記録から集計</p>
<section class=sum><b>結論</b><ul>
<li>セール中も、<b>{pct('same'):.0f}%の商品は値段がまったく変わりませんでした</b>（±1%未満）</li>
<li>5%以上安くなったのは<b>{s['down5']:,}商品（{pct('down5'):.1f}%）</b>だけ。逆に1%以上高くなった商品も{s['up1']:,}商品ありました</li>
<li>日用品は「値段が下がるセール」ではなく、<b>買い回りのポイント倍率で得をするセール</b>です</li></ul></section>

<h2>調べ方</h2>
<p>TANKAは楽天市場の日用品（洗剤・トイレットペーパー・おむつ・ペット用品・飲み物など）の値段を、毎朝自動で記録しています。
今回は、漫画の全巻セットを除いた日用品について、同じ商品の<b>セール前（11/15〜11/18）</b>と<b>セール中（11/20〜11/24）</b>の値段を比べました（楽天ブラックフライデーの期間は11/19 20:00〜11/25 1:59）。
対象は、両方の期間に記録がある<b>{s['n']:,}商品</b>です。それぞれの期間でいちばん安かった日の値段どうしを比べています。</p>

<h2>結果1：商品の値段はほとんど変わらなかった</h2>
<div class=box>{bars}<p class=mut>{s['n']:,}商品のうちの割合。中央値の変化は{s['med'] * 100:+.1f}%。</p></div>

<h2>結果2：ジャンルごとの「いちばん安い単価」も、多くは変わらず</h2>
<p>1枚・100mlなどあたりの最安単価で見ても、{s['g_n']}ジャンルの中央値の変化は{s['g_med'] * 100:+.0f}%でした。
5%以上下がったのは{s['g_down']}ジャンル、上がったのは{s['g_up']}ジャンルです。
ただし大きく動いたジャンルは、セール後もその値段のままだったり、安い出品が売り切れて次の出品に入れ替わっただけだったりと、セールとは関係のない動きでした。</p>

<h2>どう読むか</h2>
<p>日用品は、ふだんから値段の競争が激しく、セールだからといって値札を下げるショップは多くありません。
得をする仕組みは主に<b>ショップ買い回りのポイント倍率</b>（買ったショップの数に応じて最大10倍）と、エントリー・クーポンです。
つまり「セールまで待てば安くなる」のではなく、「どうせ買う日用品を、セール期間にショップを分けて買うとポイントが増える」というのが実態に近いと考えられます（ここは記録からの推測です）。</p>

<h2>12月の楽天スーパーセールでの使い方</h2>
<div class=box><ul>
<li>日程は<b>12/4(金)20:00〜12/11(金)1:59</b>（要エントリー）。12/5と12/10は「5と0のつく日」も重なります</li>
<li>切らしそうな物は、セールを待たずに今買ってOK。値段はほぼ変わりません</li>
<li>まとめ買いする物（トイレットペーパー・洗剤・ペット用品・カイロなど）は、セール中に<b>ショップを分けて</b>買うと倍率が上がります</li>
<li>買う前に、1回あたりの値段で比べておくと失敗しません</li></ul>
<p><a class=go href="tokushu-supersale.html">スーパーセールで買いだめする日用品の最安を見る</a></p></div>

{ss_html}
<h2>注意点</h2>
<p class=mut>値段は毎朝1回の記録で、短時間のタイムセール・クーポン・ショップごとのポイントアップは含みません。対象はTANKAが記録している商品だけで、楽天市場全体ではありません。{"12月のスーパーセールの結果は上に追記しました。" if ss_html else "12月のスーパーセールも同じ方法で記録し、結果をここに追記する予定です。"}</p>

<section class=box><h2 style="margin-top:0">よくある質問</h2>{''.join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)}</section>
<p class=pr style="margin-top:16px">PR：このサイトは楽天アフィリエイトなどの広告で運営しています。<a href="./">トップへ戻る</a>・<a href="about.html">このサイトについて</a></p>
</main></body></html>"""
