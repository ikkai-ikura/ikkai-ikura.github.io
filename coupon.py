"""お店が商品名・宣伝文に書いているクーポンから「使ったあとの値段」を計算する（2027-01-02 本人「初売りはクーポンも含めて」）。
確かめられない物は計算しない: 2個以上・レビューやLINE登録が条件・「7がつく日」・「最大○%」「最安」・期限切れ・まだ始まっていない物。
クーポンが残っているかは楽天にログインしないと見られない（2027-01-02 確認。「15%OFFクーポン★」とあるのに商品ページに受け取り場所が見つからない店もあった）。
そこで、①割引後の値段まで書いてあり、今の値段と計算が合う物 ②期限が書いてあり、まだ切れていない物 だけを載せる"""
import html
import re
import unicodedata
from datetime import date, timedelta

SHOW_N = 20
MIN_N = 3  # これより少ない日は表を出さない
_USE = r"クーポン(?:の?(?:利用|使用|適用|獲得|ご利用|ご使用))?"
# 人によって使えない・手間の条件がある
COND = re.compile(r"レビュー|LINE|メルマガ|会員|初回|初めて|はじめて|フォロー|お気に入り|アプリ|次回|条件|購入者|リピーター|[つ付]く日|の倍数|倍数日|毎月|毎週|曜日|エントリー|対象者|抽選", re.I)
# 割引の直前にこれがあれば、1個では使えないか、上限だけの表示
PRE = re.compile(r"最大(?!\s*\d+倍)|最安|よりどり|まとめ買い|以上|\d\s*(?:個|箱|袋|点|本|枚|セット|パック|つ|ケース|kg)\s*(?:以上|同時|ご?購入|セット|買う|買い)?\s*(?:で|から|が|なら)")
PAT = [
    ("yen", re.compile(_USE + r"で?[^\d%円個]{0,6}[\d,]{3,7}円\s*(?:→|⇒|➡|->|>)\s*([\d,]{3,7})円")),  # クーポン利用で9,720円→4,400円
    ("pct", re.compile(_USE + r"で?[^\d%円]{0,6}(\d{1,2})%\s*(?:OFF|オフ|引)", re.I)),  # クーポンで50%OFF
    ("pct", re.compile(r"(\d{1,2})%\s*(?:OFF|オフ|引き?)の?\s*クーポン", re.I)),  # 39%OFFクーポン
    ("half", re.compile(r"半額の?クーポン|" + _USE + r"で?[^\d%円]{0,4}半額")),
    ("yen", re.compile(_USE + r"で[^\d%円]{0,4}([\d,]{3,7})円(?!\s*(?:OFF|オフ|引|~|から|相当))", re.I)),  # クーポンで6280円
    ("off", re.compile(r"([\d,]{2,6})円\s*(?:OFF|オフ|引き?)の?\s*クーポン|" + _USE + r"で?[^\d%円]{0,3}([\d,]{2,6})円\s*(?:OFF|オフ|引)", re.I)),
]


def _near(m, d, today):
    """年の書いていない月日を、今日にいちばん近い年の日付に直す（年末年始をまたぐため）"""
    out = []
    for y in (today.year - 1, today.year, today.year + 1):
        try:
            out.append(date(y, m, d))
        except ValueError:
            pass
    return min(out, key=lambda x: abs((x - today).days), default=None)


def period(text, today):
    """(始まり, 終わり)。書いていなければ None。「12/30 0:00-1/5 23:59」「1/3まで」「12/30限定」「1日~3日まで」「1月1日0時~」"""
    t = re.sub(r"(\d{1,2})月(\d{1,2})日", r"\1/\2", text)
    t = re.sub(r"\((?:[月火水木金土日]|祝)\)", "", t)
    tm = r"(?:\s*\d{1,2}(?::\d{2}|時))?"
    dt = r"(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])" + tm
    st, en = [], []
    for m in re.finditer(dt + r"\s*[~\-]\s*" + dt, t):
        st.append(_near(int(m[1]), int(m[2]), today))
        en.append(_near(int(m[3]), int(m[4]), today))
    for m in re.finditer(dt + r"\s*(?:まで|迄|限定|締切|終了)", t):
        en.append(_near(int(m[1]), int(m[2]), today))
    for m in re.finditer(dt + r"\s*(?:~|から|より|スタート|開始)(?!\s*\d)", t):
        st.append(_near(int(m[1]), int(m[2]), today))
    for m in re.finditer(r"(?<![\d/月])(\d{1,2})日" + tm + r"\s*(?:まで|迄)", t):  # 月のない「3日まで」
        en.append(next((x for x in (today + timedelta(days=i) for i in range(-15, 16)) if x.day == int(m[1])), None))
    st, en = [x for x in st if x], [x for x in en if x]
    return (max(st) if st else None), (min(en) if en else None)


def after(text, price, day):
    """(使ったあとの値段, 割引の表示, 終わりの日 or None, 枚数限定か)。計算できなければ None"""
    if "クーポン" not in text:
        return None
    today = date.fromisoformat(day)
    # 【】＼／ の区切りごとに読む（正規化すると日付の / と区別できなくなるので、先に全角のまま分ける）
    segs = [unicodedata.normalize("NFKC", s).replace("〜", "~") for s in re.split(r"[【】＼／\\《》〔〕\[\]［］|｜]", text)]
    st, en = period(" ｜ ".join(segs), today)
    if (en and en < today) or (st and st > today):
        return None
    for s in segs:
        if "クーポン" not in s or COND.search(s):
            continue
        for kind, pat in PAT:
            for m in pat.finditer(s):
                if PRE.search(s[max(0, m.start() - 14):m.start()]) or re.search("最大|最安", m[0]):
                    continue
                v = next((int(g.replace(",", "")) for g in m.groups() if g and g.strip(",")), 0) if m.groups() else 0
                if kind == "off" and f"{price - v:,}円" not in s.replace(" ", "") and f"{price - v}円" not in s:
                    continue  # ○円OFFは「合計○円以上で」の条件が多いので、割引後の値段も書いてある物だけ
                new = {"yen": v, "off": price - v, "half": price // 2, "pct": price - price * v // 100}[kind]
                if not price * 0.3 <= new < price * 0.98:
                    continue
                seen = [int(x.replace(",", "")) for x in re.findall(r"([\d,]{3,7})\s*円", s) if x.strip(",")]
                if kind == "yen":  # 「50%OFFクーポンで2,499円」「9,720円→4,400円」: 割引率か元の値段が、今の値段と合うか
                    pc = re.search(r"(\d{1,2})%", s)
                    fits = price in seen or (bool(pc) and abs(price * (1 - int(pc[1]) / 100) - v) <= max(2, price * 0.01)) or ("半額" in s and abs(price / 2 - v) <= 2)
                else:  # 「30%OFFクーポンで1,876円」: 計算した値段が書いてあるか
                    fits = any(abs(x - new) <= max(2, new * 0.01) for x in seen)
                if not fits and not en:
                    continue
                lb = {"yen": "割引後の値段を表示", "off": f"{v:,}円OFF", "half": "半額", "pct": f"{v}%OFF"}[kind]
                return new, lb, en, bool(re.search(r"\d\s*枚限定|枚数限定|先着", s))
    return None


class Coupons:
    """n=クーポンの案内がある商品、ok=割引後の値段を計算できた商品、rows=割引後の単価が相場より安い商品"""

    def __init__(self):
        self.seen, self.n, self.ok, self.rows = set(), 0, 0, []

    def add(self, slug, r, day, name, med, best):
        text = f"{r['name']} ｜ {r.get('copy', '')}"
        if "クーポン" not in text or "中古" in text or r["code"] in self.seen:
            return
        self.seen.add(r["code"])
        self.n += 1
        got = after(text, r["price"], day)
        if not got:
            return
        self.ok += 1
        new, lb, end, few = got
        up = r["unit_price"] * new / r["price"]
        if up < med * 0.98:
            self.rows.append({"slug": slug, "name": name, "url": r["url"], "img": r["img"], "price": r["price"], "new": new, "lb": lb, "end": end,
                              "few": few, "up": up, "med": med, "best": up < best, "fs": r["free_ship"]})


def section(day, cp, by_slug, short, per_text_of):
    """「クーポンを使うと相場より安い日用品」の表"""
    if not cp or len(cp.rows) < MIN_N:
        return ""
    e, rows = html.escape, sorted(cp.rows, key=lambda r: r["up"] / r["med"])
    lis = ""
    for r in rows[:SHOW_N]:
        c, d = by_slug[r["slug"]], 0 if r["up"] >= 100 else 1
        tag = "・".join([r["lb"]] + ([f"{r['end'].month}/{r['end'].day}まで"] if r["end"] else []) + (["枚数限定"] if r["few"] else []))
        lis += (f"<li class=pi><img src='{e(r['img'])}' alt='' loading=lazy width=64 height=64><div>"
                f"<a href='{e(r['url'])}' rel='sponsored noopener' target=_blank>{e(r['name'])}</a>"
                f"<p>{r['price']:,}円 → <b>お店の表示ではクーポンで約{r['new']:,}円</b>{'（送料込み）' if r['fs'] else '（送料別）'}・{e(tag)}</p>"
                f"<p>{e(per_text_of(c))} 約{r['up']:,.{d}f}円。相場{r['med']:,.{d}f}円より{(1 - r['up'] / r['med']) * 100:.0f}%安い"
                f"{'（今日のいちばん安い商品よりも安い）' if r['best'] else ''} <a href='{r['slug']}.html'>{e(short(c))}の安い順を見る</a></p></div></li>")
    more = f"<p class=why>相場との差が大きい順に{SHOW_N}件を出しています。</p>" if len(rows) > SHOW_N else ""
    return ("<section id=coupon><h2>お店の表示では、クーポンで相場より安くなる日用品<small>毎朝更新</small></h2>"
            f"<p>値段を下げずに、クーポンで割り引く店もあります。商品名にクーポンの案内がある{cp.n:,}商品のうち、1個の買い物で使えて、割引後の値段か期限まで書いてあるのは{cp.ok:,}商品、"
            f"そのうち相場（真ん中の値段）より安くなるのは<b>{len(rows):,}商品</b>でした。</p><ol class=list>{lis}</ol>{more}"
            "<p class=why>お店が商品名に書いている割引から計算した目安で、<b>クーポンがまだ残っているかまでは、TANKAでは確かめられません</b>。商品ページで受け取ってから使い、注文の前に割引後の値段を必ず確かめてください。"
            "2個以上で使える物、レビューやLINE登録が条件の物、「最大○%」とだけ書いてある物、割引後の値段も期限も書いていない物は入れていません。</p></section>")
