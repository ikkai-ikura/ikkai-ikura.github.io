"""楽天の初売り2027: 「セールの買いだめ」特集（tokushu-supersale）を期間中だけ初売り版に替える（2026-12-31 本人了承）。
新しいページは作らない。12/31〜1/15 の更新で出て、1/16 の更新から自動で元の特集に戻る。
日程と条件は 2026-12-31 に公式で確認: event.rakuten.co.jp/newyear/ 、 /newyear/campaign/pointup/ 、 /newyear/campaign/wonderful/"""
import html

import coupon

SLUG = "tokushu-supersale"
SHOW = ("2026-12-31", "2027-01-15")  # 初売り版を出す更新日
START, POINT_END = "2027-01-01", "2027-01-03"
BASE = ("2026-12-28", "2026-12-31")  # くらべる年末の値段
KEEP_LONG = "2027-01-20"  # この日までは商品の値段の記録を20回分残す（14回だと1/14に年末の記録が消える。終わったあとの集計にも使う）
SHOW_N = 20
OFFICIAL = "https://event.rakuten.co.jp/newyear/"


def is_on(day):
    return SHOW[0] <= day <= SHOW[1]


def base_price(past, name):
    """年末の記録（12/28〜12/31）でいちばん安かった値段。2日以上の記録がある物だけ。中古は1点物なので対象外"""
    v = [p for d, p in past if BASE[0] <= d <= BASE[1]]
    return min(v) if len(v) >= 2 and "中古" not in name else 0


class Drops:
    """初売り前の値段と比べる。n=比べた商品数、rows=5%以上安い商品"""

    def __init__(self):
        self.seen, self.n, self.rows = set(), 0, []
        self.coupons = coupon.Coupons()

    def add(self, slug, r, past, name):
        was = base_price(past, r["name"])
        if not was or r["code"] in self.seen:
            return
        pct = (was - r["price"]) / was * 100
        if pct > 40:  # 中身の入れ替え（小さいサイズの追加など）で値段だけ変わった可能性が高い
            return
        self.seen.add(r["code"])
        self.n += 1
        if pct >= 5:
            self.rows.append({"slug": slug, "name": name, "url": r["url"], "img": r["img"], "was": was, "price": r["price"],
                              "pct": pct, "up": r["unit_price"], "fs": r["free_ship"]})


def live(f, day):
    """その日に出す特集の中身。初売り版は12/31〜1/15だけ。終わったあとは元の特集のQ&Aに「初売りはいつ？」を足す"""
    if f["slug"] != SLUG or day < SHOW[0]:
        return f
    if day > SHOW[1]:
        q = ("楽天の初売りはいつ？", "2027年は1月1日(金)0:00〜1月15日(金)9:59に開催されました（終了）。1月1日〜3日は、買った合計金額に応じてポイント倍率が上がる「新春ポイントアップ祭」（要エントリー）もありました。次回の日程は楽天市場のお知らせで確認してください。")
        return dict(f, faq=f["faq"] + [q])
    pt = day <= POINT_END
    guide = [("いつもの買い回りとの違い", "お買い物マラソンや楽天スーパーセールは、買ったショップの数でポイント倍率が上がります。新春ポイントアップ祭（1/1〜1/3）は、期間中に買った合計金額で倍率が決まるので、1つの店でまとめて買っても、店を分けても同じです。合計は税込で数え、送料は入りません。クーポンを使ったときは、使ったあとの金額で数えます。")] if pt else []
    guide += [f["guide"][1],
              ("この特集の使い方", "ページ上の「楽天ポイント倍率（SPU）」に自分の倍率を入れると、下のランキングが実質単価に切り替わります。" +
               ("1/3までに合計10,000円以上買う場合は、いつもの倍率に2を足した数字を選ぶと近い値になります。" if pt else ""))]
    faq = [
        ("楽天の初売り2027はいつからいつまで？", "2027年1月1日(金)0:00〜1月15日(金)9:59です。ポイントが増える新春ポイントアップ祭は1月1日0:00〜1月3日23:59で、エントリーが必要です。エントリー前の買い物は対象になりません。"),
        ("新春ポイントアップ祭は買い回り？", "いいえ。ショップの数ではなく、期間中に買った合計金額（税込）で倍率が決まります。5,000円以上で2倍、10,000円以上で3倍、30,000円以上で5倍、45,000円以上で7倍です。増える分のポイントは1人5,000ポイントまでで、期間限定ポイントでもらえます。"),
        ("ふるさと納税もポイントアップの対象？", "対象外です。2025年10月から、楽天ふるさと納税の寄付には原則として楽天ポイントが付きません。"),
        ("初売りの福袋はお得？", "中身が決まっていない福袋は、1回あたり・100gあたりの値段で比べられません。TANKAでは量がはっきりしているコーヒー豆の福袋だけ、福袋ではない豆と値段を比べています。"),
        f["faq"][0],
    ]
    return dict(
        f, short="楽天の初売り", card_title="年末より安くなった日用品だけを、毎朝の値段の記録から一覧に",
        title="楽天の初売り2027で安くなった日用品は？年末の値段と毎朝くらべる",
        desc="楽天の初売り（2027年1月1日0:00〜1月15日9:59）で、年末より5%以上安くなった日用品を毎朝の値段の記録から一覧に。" +
             ("新春ポイントアップ祭（1/3まで・要エントリー）の合計金額ごとの倍率も。" if pt else "買いだめ向きの日用品の安い順も。"),
        lead="楽天の初売りは、2027年1月1日(金)0:00から1月15日(金)9:59までです。TANKAは日用品の値段を毎朝記録しているので、年末（12/28〜12/31）の値段と比べて、本当に安くなった物だけを" +
             ("下にまとめています。" if day >= START else "1/1の朝から下にまとめます。") +
             ("1月3日までは、買った合計金額でポイントが2〜7倍になる企画もあります（要エントリー）。" if pt else ""),
        months=[1],  # 12/31のトップは、ふるさと納税の締め切りを先頭のままにする
        event={"name": "楽天の初売り", "s": "2027-01-01T00:00:00+09:00", "e": "2027-01-15T09:59:59+09:00",
               "pre": "1/1(金)0:00スタート", "on": "1/15(金)9:59まで", "link": "年末より安くなった日用品を見る →",
               "note": "1/3までは、合計5,000円以上の買い物でポイントが2〜7倍です（エントリーが必要・上限あり）。" if pt
                       else "TANKAは日用品の値段を毎朝記録して、年末とくらべています。"},
        guide=guide, faq=faq, items=f["items"] + [("coffee-beans", "福袋と、福袋ではない豆の値段の比較つき")], newyear=True)


def points_html(day):
    """新春ポイントアップ祭の表（1/3まで）"""
    if day > POINT_END:
        return ""
    trs = "".join(f"<tr><th>{t:,}円以上</th><td><b>{x}倍</b></td><td>約{t / 1.1 * (x - 1) / 100:,.0f}ポイント</td></tr>"
                  for t, x in ((5000, 2), (10000, 3), (30000, 5), (45000, 7)))
    one = "<p>1月1日だけは、合計3,000円以上でポイント3倍になる「ワンダフルデー」もあります（こちらも要エントリー・増える分は1,000ポイントまで）。</p>" if day <= START else ""
    return ("<section id=points><h2>1/3まで：合計いくらで何倍？<small>新春ポイントアップ祭</small></h2>"
            "<p>1/1(金)0:00〜1/3(日)23:59に買った合計金額（税込）で決まります。店を分けて買う必要はありません。<b>先にエントリーしないと対象になりません。</b></p>"
            f"<table class=cmp><thead><tr><th>3日間の合計</th><th>倍率</th><th>増える分のめやす</th></tr></thead><tbody>{trs}</tbody></table>"
            "<p class=why>めやすは、合計がちょうどその金額で、すべて消費税10%の商品だった場合。増える分は1人5,000ポイントまで（期間限定ポイント）。ふるさと納税は対象外です。</p>"
            f"{one}<p class=all><a href='{OFFICIAL}campaign/pointup/' target=_blank rel=noopener>楽天の会場ページでエントリーと条件を見る→</a></p></section>")


def drops_html(day, drops, by_slug, short, per_text_of):
    """年末より5%以上安くなった日用品"""
    e = html.escape
    rep = "<p class=all><a href='report-blackfriday-2026.html'>調査：11月・12月のセールで日用品は安くなった？→</a></p></section>"
    head = "<section id=down><h2>年末より安くなった日用品<small>5%以上・毎朝更新</small></h2>"
    if day < START:
        return head + "<p>1/1の朝の更新から、ここに出します。年末（12/28〜12/31）の記録でいちばん安かった値段と比べて、5%以上安くなった物だけを載せます。</p>" + rep
    if not drops or not drops.n:
        return head + "<p>集計中です。</p></section>" + (coupon.section(day, drops.coupons, by_slug, short, per_text_of) if drops else "")
    rows, k = sorted(drops.rows, key=lambda r: -r["pct"]), len(drops.rows)
    md = f"{int(day[5:7])}/{int(day[8:10])}"
    txt = (f"{md}の更新では、値段を比べられた{drops.n:,}商品のうち、5%以上安くなったのは<b>{k}商品（{k / drops.n * 100:.1f}%）</b>でした。" if k else
           f"{md}の更新では、値段を比べられた{drops.n:,}商品のうち、5%以上安くなった物はありませんでした。")
    lis = ""
    for r in rows[:SHOW_N]:
        c = by_slug[r["slug"]]
        d = 0 if r["up"] >= 1000 else 1
        lis += (f"<li class=pi><img src='{e(r['img'])}' alt='' loading=lazy width=64 height=64><div>"
                f"<a href='{e(r['url'])}' rel='sponsored noopener' target=_blank>{e(r['name'])}</a>"
                f"<p><b>{r['price']:,}円</b>{'（送料込み）' if r['fs'] else '（送料別）'} ← 年末 {r['was']:,}円・{r['pct']:.0f}%安い</p>"
                f"<p>{e(per_text_of(c))} {r['up']:,.{d}f}円 <a href='{r['slug']}.html'>{e(short(c))}の安い順を見る</a></p></div></li>")
    more = f"<p class=why>値下がりの大きい順に{SHOW_N}件を出しています。</p>" if k > SHOW_N else ""
    return (head + f"<p>{txt}値下がりしていても、同じ種類の中でいちばん安いとは限りません。「安い順を見る」で確かめてください。"
            + ("<a href='#coupon'>お店の表示ではクーポンで相場より安くなる物</a>も下にまとめています。" if len(drops.coupons.rows) >= coupon.MIN_N else "") + "</p>"
            f"<ol class=list>{lis}</ol>{more}"
            "<p class=why>年末（12/28〜12/31）の記録でいちばん安かった値段と、更新時点の値段を比べています。この表はクーポンとポイントを含みません。中古・漫画・ふるさと納税と、中身が入れ替わった可能性がある物（40%を超える値下がり）は除いています。</p>" + rep
            + coupon.section(day, drops.coupons, by_slug, short, per_text_of))
