"""単価計算ツールのページ（calc.html）。「1枚あたりの値段 計算」「100gあたり 計算」などの検索向け。
入力したその場で計算し、ボタンは無い。下に TANKA の毎日更新ランキングへの導線を置く。"""
import html
import json
import re

FAQ = [
    ("1個あたり・1枚あたりの値段はどう計算する？",
     "「価格 ÷ 個数（枚数）」で計算します。例えば 1,980円で 3袋×60枚 なら、1,980 ÷ 180 = 1枚あたり 11.0円です。セット数がある時は、1袋の量にセット数を掛けた合計で割ります。"),
    ("楽天市場の商品の1個あたりの単価は？",
     "商品名にある入り数とセット数を掛けた合計で、送料込みの価格を割ります。例えば「83個×4セット 8,200円」なら 8,200 ÷ 332 = 1個あたり 約24.7円です。TANKAでは楽天市場の日用品をこの方法で毎朝計算し、1個・1枚・100gあたりの安い順に並べています。"),
    ("本体価格（税抜き）から1個あたりの税込の値段を出すには？",
     "「本体価格 × 1.10 ÷ 個数」です（日用品＝消費税10%の場合）。例えば本体価格 980円で 10個入りなら、980 × 1.10 ÷ 10 = 1個あたり 107.8円です。食品は軽減税率なので、値札の税込価格を個数で割るのが確実です。税抜きと税込みを混ぜて比べると結果が変わるので、どちらかにそろえてください。"),
    ("100gあたり・100mlあたりの値段は？",
     "「価格 ÷ 内容量 × 100」で計算します。例えば 2kg（2,000g）で 1,580円なら、1,580 ÷ 2,000 × 100 = 100gあたり 79.0円です。"),
    ("トイレットペーパーはどう比べる？",
     "ロール数ではなく長さで比べます。「1ロールの長さ（m）× ロール数」の合計で割ると、巻きの長さが違う商品も同じ基準で比べられます。シングルとダブルは別々に比べるのが基本です。"),
    ("ポイント還元は計算に入れるべき？",
     "楽天などでポイントが付く場合は、実際に戻ってくる分を差し引いた「実質価格」で比べると正確です。このツールではポイント倍率（%）を入れると実質単価も表示します。"),
    ("送料はどうする？",
     "送料がかかる商品は、価格に送料を足してから計算してください。送料込みで比べないと、表示価格が安くても実際には高くなることがあります。"),
]


# 2026-12-20 本人了承: Bingで実際にクリックされた検索語「１枚あたりの値段を求める」に答える節
HOWTO = """<h2 id=howto>1枚あたりの値段の求め方</h2>
<p><b>1枚あたりの値段 ＝ 値段 ÷ 全部の枚数</b></p>
<ol><li>全部の枚数を出す（1袋の枚数 × 袋の数）</li><li>送料がかかるなら、値段に足す</li><li>値段を全部の枚数で割る</li></ol>
<table class=ht><caption>計算の例</caption><thead><tr><th>買うもの</th><th>計算</th><th>1つあたり</th></tr></thead><tbody>
<tr><td>おしりふき 80枚×12袋 1,920円</td><td>1,920 ÷ 960枚</td><td><b>1枚 2.0円</b></td></tr>
<tr><td>おむつ 58枚×3袋 4,350円</td><td>4,350 ÷ 174枚</td><td><b>1枚 25.0円</b></td></tr>
<tr><td>マスク 50枚 600円＋送料400円</td><td>1,000 ÷ 50枚</td><td><b>1枚 20.0円</b></td></tr>
<tr><td>歯ブラシ 5本 本体価格 700円（税抜き）</td><td>700 × 1.10 ÷ 5本</td><td><b>1本 154.0円</b></td></tr>
<tr><td>洗剤 1.5kg 900円</td><td>900 ÷ 1,500g × 100</td><td><b>100g 60.0円</b></td></tr>
<tr><td>トイレットペーパー 50m×12ロール 720円</td><td>720 ÷ 600m × 100</td><td><b>100m 120.0円</b></td></tr>
</tbody></table>
<p class=mut>値段は計算のための例です。「何枚で1円か」を知りたいときは逆に、枚数 ÷ 値段 で出せます（960枚 ÷ 1,920円 ＝ 1円で0.5枚）。比べるときは、1枚あたりの値段が小さいほうが安い商品です。</p>"""


def market_list(groups, by_slug, summary, short, per_text_of, skip=lambda c: False):
    """「相場と比べる」用の一覧 [グループ名, [[slug, 名前, 単位, 基準の書き方, 掛ける数, 相場, 最安, 最安が送料無料か, 楽天のURL]…]]。
    寄付額のふるさと納税・漫画と、5件未満（相場と言えない）・季節外れのジャンルは入れない（2026-12-28 本人了承）"""
    out = []
    for gid, label, slugs in groups:
        items = []
        for s in slugs:
            c, v = by_slug.get(s), summary.get(s)
            if not c or not v or c.get("manga") or c.get("furusato") or v["count"] < 5 or not v.get("med") or skip(c):
                continue
            m = re.match(r"(\d+)(.+?)あたり$", per_text_of(c))
            if not m:
                continue
            free = next((t["fs"] for t in v.get("top10", []) if t["u"] == v.get("url")), False)
            items.append([s, short(c), "回" if m[2] == "回分" else m[2], m[1] + m[2], int(m[1]), v["med"], round(v["unit_price"], 2), free, v.get("url") or ""])
        if items:
            out.append([label, items])
    return out


# 本文に出す相場の表。選ぶ前でも（検索エンジンやAIにも）読めるように、よく買う物だけ並べる
NOW_SLUGS = ["diaper-pants-m", "baby-wipes", "mask", "tissue", "toilet-paper-double", "laundry-gelball", "liquid-laundry-refill", "dishwasher-tablet",
             "garbage-bag-45l", "aa-battery", "pet-sheet", "water-2l", "rice", "coffee-beans"]


def now_table(market, updated):
    """「1枚あたりいくらなら安い？」に、その日の楽天の相場と最安で答える表。3行未満なら出さない"""
    by = {i[0]: i for _, items in market for i in items}
    y = lambda v: f"{v:,.0f}" if v >= 100 else f"{v:.2f}" if v < 10 else f"{v:.1f}"
    rows = "".join(f"<tr><td><a href='{html.escape(i[0])}.html'>{html.escape(i[1])}</a></td><td>{html.escape(i[3])}あたり</td><td>{y(i[5])}円</td>"
                   f"<td><b>{y(i[6])}円</b>{'' if i[7] else '（送料別）'}</td></tr>" for i in (by[s] for s in NOW_SLUGS if s in by))
    if rows.count("<tr>") < 3:
        return ""
    day = html.escape(updated[:10].replace("-", "/"))
    return (f"<h2 id=now>1枚・1個あたり、いくらなら安い？（楽天の相場）</h2><p>計算した値段が、この表の「相場」より小さければ、ふつうより安い買い物です。</p>"
            f"<table class=ht><caption>{day}時点の楽天市場。相場は掲載商品の真ん中の値（送料別の商品も含む）、最安は送料無料の商品</caption>"
            f"<thead><tr><th>商品</th><th>単位</th><th>相場</th><th>最安</th></tr></thead><tbody>{rows}</tbody></table>")


def render_calc(site, groups, by_slug, short, per_text_of, market=(), updated=""):
    e = html.escape
    url = f"{site}calc.html"
    links = ""
    for gid, label, slugs in groups:
        if gid == "manga":
            continue
        items = "".join(f"<a href='{e(s)}.html'>{e(short(by_slug[s]))}<small>{e(per_text_of(by_slug[s]))}</small></a>"
                        for s in slugs if s in by_slug)
        if items:
            links += f"<h3>{e(label)}</h3><div class=lk>{items}</div>"
    faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
        ensure_ascii=False)
    title = "単価計算ツール｜1個・1枚・100gあたりの値段を計算して比較【無料】｜TANKA"
    desc = "価格と内容量を入れるだけで、1個・1枚・100g・100mlあたりの値段を自動計算。最大4商品を並べて比べられ、楽天の相場より高いか安いかも分かります。1枚あたりの値段の求め方（式と計算例）つき。セット数・ポイント還元にも対応。"
    page = PAGE.replace("@@TITLE@@", e(title)).replace("@@DESC@@", e(desc)).replace("@@URL@@", e(url))
    opts = "".join(f"<optgroup label='{e(g)}'>" + "".join(f"<option value='{e(i[0])}'>{e(i[1])}</option>" for i in items) + "</optgroup>" for g, items in market)
    page = page.replace("@@MKT@@", f"""<div class=mk><label for=g>相場と比べる（任意）</label>
<select id=g><option value="">商品の種類を選ぶ</option>{opts}</select><div id=mkinfo hidden></div></div>""" if opts else "")
    page = page.replace("@@PR@@", " › PR：楽天アフィリエイトを利用しています" if opts else "")
    page = page.replace("@@MJS@@", json.dumps([i for _, items in market for i in items], ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("@@UPD@@", e(updated[5:10].replace("-", "/")))
    return page.replace("@@LINKS@@", links).replace("@@HOWTO@@", HOWTO + now_table(market, updated)).replace("@@FAQ@@", faq_html).replace("@@LD@@", ld)


PAGE = """<!doctype html><html lang=ja><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>@@TITLE@@</title>
<meta name=description content="@@DESC@@">
<link rel=canonical href="@@URL@@">
<meta property="og:title" content="@@TITLE@@"><meta property="og:description" content="@@DESC@@">
<meta property="og:url" content="@@URL@@"><meta property="og:type" content="website"><meta name="twitter:card" content="summary">
<script type="application/ld+json">@@LD@@</script>
<style>:root{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--card:#f5f5f7;--line:#e3e3e8;--acc:#0a7d4f;--accbg:#e6f6ee}
@media(prefers-color-scheme:dark){:root{--bg:#111;--fg:#f2f2f7;--mut:#a1a1a6;--card:#1c1c1e;--line:#333;--acc:#4cd38f;--accbg:#123222}a{color:#8ab4ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.7 system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:16px}h1{font-size:1.4rem;margin:.2em 0}h2{font-size:1.1rem;margin-top:1.8em}h3{font-size:.95rem;margin:1.2em 0 .4em}
.mut{color:var(--mut);font-size:.85rem}
.units{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.units button{border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:999px;padding:6px 12px;font:inherit;cursor:pointer}
.units button.on{background:var(--acc);border-color:var(--acc);color:#fff}
.row{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:8px 0;display:grid;grid-template-columns:repeat(4,1fr);gap:8px;align-items:end}
.row.best{border-color:var(--acc);background:var(--accbg)}
.row b.nm{grid-column:1/-1;font-size:.9rem}
label{font-size:.75rem;color:var(--mut);display:block}input{width:100%;font:16px system-ui;padding:7px 8px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}
.out{grid-column:1/-1;font-size:.95rem}.out strong{font-size:1.25rem}.tag{display:inline-block;background:var(--acc);color:#fff;border-radius:6px;padding:0 6px;font-size:.75rem;margin-left:6px}
.mk{margin:12px 0}.mk select{width:100%;max-width:420px;font:16px system-ui;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}
#mkinfo{margin-top:8px;font-size:.9rem;border-left:4px solid var(--acc);background:var(--card);border-radius:8px;padding:8px 12px}#mkinfo .go{display:inline-block;margin:6px 10px 2px 0;background:var(--acc);color:#fff;border-radius:8px;padding:7px 14px;text-decoration:none;font-weight:600}
@media(prefers-color-scheme:dark){#mkinfo .go{color:#06351f}}
.vd{display:block;font-weight:600;font-size:.92rem;margin-top:2px}
.lk{display:flex;flex-wrap:wrap;gap:6px}.lk a{border:1px solid var(--line);border-radius:10px;padding:6px 10px;text-decoration:none;color:var(--fg);background:var(--card);font-size:.88rem}
.lk a small{display:block;color:var(--mut);font-size:.72rem}
.ht{width:100%;border-collapse:collapse;font-size:.88rem}.ht th,.ht td{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left}.ht caption{text-align:left;color:var(--mut);font-size:.8rem}
details{border-bottom:1px solid var(--line);padding:8px 0}summary{cursor:pointer;font-weight:600}
@media(max-width:520px){.row{grid-template-columns:1fr 1fr}}</style></head><body><main>
<p class=mut><a href="./">TANKA</a> › 単価計算ツール@@PR@@</p>
<h1>単価計算ツール</h1>
<p>価格と内容量を入れると、<b>1個・1枚・100g・100mlあたりの値段</b>をその場で計算します。いちばん安い商品に印が付き、ほかより何%安いかも分かります。商品の種類を選ぶと、楽天の相場より高いか安いかも出ます。</p>
<div class=units id=units></div>
@@MKT@@
<div id=rows></div>
<p class=mut>送料がかかる商品は、価格に送料を足して入力してください。ポイント倍率は任意です（例: 5倍なら 5）。</p>
@@HOWTO@@
<h2>計算済みの最安ランキング（毎日更新）</h2>
<p>よく買う日用品は、TANKAが楽天市場の商品を毎日自動で単価計算しています。自分で計算しなくても、安い順にすぐ分かります。</p>
@@LINKS@@
<h2>よくある質問</h2>
@@FAQ@@
<p class=mut style="margin-top:20px"><a href="./">トップへ戻る</a> ・ <a href="sim.html">格安SIM料金比較</a> ・ <a href="about.html">このサイトについて</a></p>
</main>
<script>
(function(){
var U=[["個","1個",1],["枚","1枚",1],["g","100g",100],["ml","100ml",100],["m","100m",100],["回","1回",1],["kg","1kg",1]];
var M=@@MJS@@,g=null,G=document.getElementById("g"),I=document.getElementById("mkinfo");
function un(){return g?[g[2],g[3],g[4]]:U[u]}
function y(x){return x>=100?Math.round(x).toLocaleString("ja-JP"):x.toFixed(x<10?2:1)}
// 相場（掲載商品の真ん中の値）との差。5倍・5分の1を超えるときは入れ間違いの可能性が高いので、高い安いを言わない
function vd(per){if(!g)return"";var d=(per/g[5]-1)*100,t;
if(per>g[5]*5||per<g[5]/5)t="相場（"+y(g[5])+"円）と大きく違います。内容量とセット数の入れ方を確かめてください";
else if(per<g[6])t="今日の"+(g[7]?"送料無料の最安":"最安")+"（"+y(g[6])+"円）より安い値段です";
else if(Math.abs(d)<5)t="相場（"+y(g[5])+"円）とほぼ同じです";
else t="相場（"+y(g[5])+"円）より"+Math.abs(d).toFixed(0)+"%"+(d<0?"安い":"高い")+"です";
return"<span class=vd>"+t+"</span>"}
function mk(){if(!I)return;I.hidden=!g;I.textContent="";if(!g)return;
var p=document.createElement("div");p.innerHTML="楽天の相場 <b>"+g[3]+"あたり "+y(g[5])+"円</b>・最安"+(g[7]?"（送料無料）":"（送料別）")+" <b>"+y(g[6])+"円</b><br><span class=mut>@@UPD@@時点。相場は掲載商品の真ん中の値で、送料別の商品も含みます</span>";I.appendChild(p);
if(g[8]){var a=document.createElement("a");a.className="go";a.href=g[8];a.rel="sponsored noopener";a.target="_blank";a.textContent="最安の商品を楽天で見る";I.appendChild(a)}
var l=document.createElement("a");l.href=g[0]+".html";l.textContent="安い順に全部見る";I.appendChild(l)}
if(G)G.onchange=function(){g=M.filter(function(x){return x[0]===G.value})[0]||null;
if(g)U.forEach(function(x,i){if(x[0]===g[2]&&x[2]===g[4])u=i});draw();mk();calc();if(g&&window.gtag)gtag("event","calc_market",{genre:g[0]})};
var u=0,N=4,R=document.getElementById("rows"),B=document.getElementById("units");
U.forEach(function(x,i){var b=document.createElement("button");b.type="button";b.textContent=x[1]+"あたり";b.onclick=function(){u=i;if(g&&(g[2]!==x[0]||g[4]!==x[2])){g=null;G.value="";mk()}draw();calc()};B.appendChild(b)});
for(var i=0;i<N;i++){R.insertAdjacentHTML("beforeend","<div class=row id=r"+i+"><b class=nm>商品"+"ABCD"[i]+"</b>"+
"<div><label>価格（円）</label><input inputmode=decimal data-k=p></div>"+
"<div><label class=ql>内容量</label><input inputmode=decimal data-k=q></div>"+
"<div><label>セット数</label><input inputmode=decimal data-k=s placeholder=1></div>"+
"<div><label>ポイント倍率</label><input inputmode=decimal data-k=pt placeholder=1></div><div class=out></div></div>")}
R.addEventListener("input",calc);
function v(r,k){var x=parseFloat((r.querySelector("[data-k="+k+"]").value||"").replace(/[,，円]/g,""));return isFinite(x)?x:NaN}
function draw(){[].forEach.call(B.children,function(b,i){b.className=(g?U[i][0]===g[2]&&U[i][2]===g[4]:i==u)?"on":""});
[].forEach.call(document.querySelectorAll(".ql"),function(l){l.textContent="内容量（"+un()[0]+"）"})}
function calc(){var res=[];
for(var i=0;i<N;i++){var r=document.getElementById("r"+i),p=v(r,"p"),q=v(r,"q"),s=v(r,"s"),pt=v(r,"pt");
if(!(s>0))s=1;var o=r.querySelector(".out");r.classList.remove("best");
if(p>0&&q>0){var per=p/(q*s)*un()[2],eff=pt>1?per*(1-(pt-1)/100):per;res.push({i:i,per:per,eff:eff});
o.innerHTML=un()[1]+"あたり <strong>"+per.toFixed(per<10?2:1)+"円</strong>"+(pt>1?"（ポイント込み実質 "+eff.toFixed(eff<10?2:1)+"円）":"")+vd(per)}else o.textContent=""}
if(res.length>1){res.sort(function(a,b){return a.eff-b.eff});var b=res[0],r=document.getElementById("r"+b.i);r.classList.add("best");
var t=res.slice(1).map(function(x){return "商品"+"ABCD"[x.i]+"より"+((1-b.eff/x.eff)*100).toFixed(0)+"%安い"}).join("・");
r.querySelector(".out").insertAdjacentHTML("beforeend","<span class=tag>いちばん安い</span><br><span class=mut>"+t+"</span>")}}
draw();
})();
</script></body></html>"""
