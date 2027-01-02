"""公開前の毎日のチェック（2027-01-02 本人「間違いは致命的」「毎日のチェックも厳しくしよう」）。
1) recheck: 商品名から、build.py とは別の方法で量を計算し直し、表示する量が作れない商品は載せない
2) true_text: 「大袋ほど安い」「互換品のほうが安い」などの文は、その日の掲載商品で確かめられたときだけ出す。違えば言い換える
3) 結果は docs/check.json に残し、朝の評価タスクが読む"""
import itertools
import re
import statistics as st
import unicodedata

LOG = {"dropped": [], "kept": [], "text": [], "watch": []}

SIZE_WORDS = {"g": r"kg|g|キロ|グラム", "kg": r"kg|g|キロ|グラム", "ml": r"ml|l|リットル|cc", "L": r"ml|l|リットル",
              "mAh": r"mah", "m": r"m|メートル", "mm": r"mm"}
COUNT_WORDS = (r"枚|個|本|入|箱|袋|パック|p|ロール|r|缶|ケース|セット|set|粒|錠|包|巻|カット|組|コ|ヶ|点|杯|カプセル|ポーション|シート|回|pcs|連|束|切れ|玉|"
               r"ピース|カートン|双|足|食|人前|皿|膳|台|冊|ヵ|カ|尾|房|丁|ボトル|ポケット|プッシュ|スティック|バッグ|片|合|俵|ブロック|シリーズ|種")


def quantities(name, base):
    """商品名にある「大きさ」と「数」を全部拾う"""
    n = unicodedata.normalize("NFKC", name).lower().replace("\u301c", "~").replace(",", "")
    n = re.sub(r"\d+\s*(?:位|倍|%|円|[ヶか]?月|歳|才|年|cm|mm(?!h)|日)", " ", n) if base != "mm" else n
    if base == "組" and re.search(r"\d\s*組", n):  # 「150組 300枚」: 枚の数は組の言いかえなので、数に入れない（入れると2倍の読み違いを見逃す）
        n = re.sub(r"\d+\s*枚", " ", n)
    size, words = [], SIZE_WORDS.get(base)
    if words:
        n = re.sub(rf"(\d+(?:\.\d+)?)\s*~\s*(\d+(?:\.\d+)?)\s*({words})(?![a-wyz])", r"\1\3 \2\3", n)  # 「1〜2kg」→「1kg 2kg」
        for v, u in re.findall(rf"(\d+(?:\.\d+)?)\s*({words})(?![a-wyz])", n):  # 「7Lx7個」の x は掛け算
            f = 1000 if base in ("g", "ml") and u in ("kg", "キロ", "l", "リットル") else 0.001 if base in ("kg", "L") and u in ("g", "グラム", "ml", "cc") else 1
            size.append(float(v) * f)
    cnt = {int(v) for v in re.findall(rf"(\d+)\s*(?:{COUNT_WORDS})", n)}
    for a, b in re.findall(rf"(\d+)\s*~\s*(\d+)\s*(?:{COUNT_WORDS})", n):  # 「3〜4人前」
        cnt |= {int(a), int(b)}
    cnt |= {int(a or b) for a, b in re.findall(r"[x×*✕]\s*(\d+)|(\d+)\s*[x×*✕]", n)}
    return size, sorted(c for c in cnt if c > 0)


def qty_ok(name, count, base):
    """表示する量 count が、商品名の数字の掛け算・足し算で作れるか"""
    size, cnt = quantities(name, base)
    for a in (size if SIZE_WORDS.get(base) else [1]):
        made = [a * x * y for x, y in itertools.combinations_with_replacement([1] + cnt, 2)]
        made += [a * x * y * z for x, y, z in itertools.combinations(cnt, 3)]
        made += [a * (x + y) for x, y in itertools.combinations(cnt, 2)]
        if any(abs(count - x) <= max(0.006, count * 0.006) for x in made):
            return True
    return False


def recheck(cat, rows):
    """量を計算し直して合わない商品を外す。外れが多すぎるジャンルは、こちらの検算が読めていないだけなので外さず記録する"""
    if cat.get("manga") or not rows:
        return rows
    base = cat.get("base", cat["unit"])
    bad = [r for r in rows if not qty_ok(r["name"], r["count"], base)]
    if bad:
        many = len(bad) > max(2, len(rows) * 0.15)
        LOG["kept" if many else "dropped"] += [{"slug": cat["slug"], "rank": rows.index(r) + 1, "count": r["count"], "price": r["price"],
                                                "name": r["name"][:120]} for r in bad[:5]]
        if not many:
            rows = [r for r in rows if not any(r is b for b in bad)]
    med = st.median(r["unit_price"] for r in rows) if rows else 0
    for i, r in enumerate(rows[:3]):  # 上位3つが相場の半額以下なら、朝のチェックで人の目を通す
        if r["unit_price"] < med * 0.5:
            LOG["watch"].append({"slug": cat["slug"], "rank": i + 1, "unit_price": round(r["unit_price"], 2), "med": round(med, 2), "count": r["count"],
                                 "price": r["price"], "name": r["name"][:120]})
    return rows


def sure(cat, rows):
    """種類・サイズ別の表とボタンに使う、まとめる前の出品にも同じ数え直しをかける（2027-01-02 表だけ数え直しを通っていなかった）"""
    base = cat.get("base", cat["unit"])
    ok = [r for r in rows if qty_ok(r["name"], r["count"], base)]
    return rows if len(rows) - len(ok) > max(2, len(rows) * 0.15) else ok


# --- その日のデータで確かめる文 ---
def size_cheap(rows, peer):
    """量の多い側のほうが安い（ページの「まとめ買いのほうが安い？」と同じ、4通りの比べ方がそろったときだけ）"""
    from report_bulk import bulk_stat
    d = bulk_stat(rows, 6)
    return bool(d) and d["kind"] == "cheap"


def big_best(rows, peer):
    """いちばん安い商品が、量の多い半分に入っている"""
    return len(rows) >= 6 and min(rows, key=lambda r: r["unit_price"])["count"] >= st.median(r["count"] for r in rows)


def word(pat, way, base=None):
    """名前に pat がある商品と、無い（または base がある）商品を、真ん中の値で比べて3%以上の差があるか。way は 安／高"""
    def test(rows, peer):
        a = [r["unit_price"] for r in rows if re.search(pat, r["name"])]
        b = [r["unit_price"] for r in rows if not re.search(pat, r["name"]) and (not base or re.search(base, r["name"]))]
        if min(len(a), len(b)) < 2:
            return False
        d = st.median(a) / st.median(b) - 1
        return d >= 0.03 if way == "高" else d <= -0.03
    return test


def versus(slug, way):
    """別のジャンルの相場（前回のまとめ）と比べる"""
    def test(rows, peer):
        m = (peer.get(slug) or {}).get("med")
        if not m or not rows:
            return False
        d = st.median(r["unit_price"] for r in rows) / m - 1
        return d >= 0.03 if way == "高" else d <= -0.03
    return test


SMALL = r"新生児|(?<![A-Za-z])S(?![A-Za-z])"
BIG = r"ビッグ|BIG|(?<![A-Za-z])L(?![A-Za-z])"
# slug → [(ページの文の一部, 確かめ方, 確かめられない日の言い方（None ならその項目ごと出さない）)]
CLAIMS = {
    "dishwasher-tablet": [("オールインワンやジェル入りは、すすぎ剤や油汚れ対策の成分が入るぶん単価が高め", word("オールインワン|ジェル|パワーボール", "高"), "オールインワンやジェル入りには、すすぎ剤や油汚れ対策の成分が入っている"),
                          ("大容量の袋ほど1回あたりが安くなりやすい", size_cheap, "大容量の袋がいつも安いとは限らないので、1回あたりで比べる")],
    "pet-sheet": [("薄型は安くて収納しやすいが、", word("薄", "安"), "薄型は収納しやすいが、")],
    "furusato-pet-sheet-wide": [("薄型は枚数が多くて寄付額あたりが安いが、", word("薄", "安"), "薄型は、")],
    "coffee-beans": [("大袋は安いが、開封後は", size_cheap, "大袋は、開封後に")],
    "sparkling-water-500ml": [("分別の手間が少なく、価格も安め", word("ラベルレス", "安"), "分別の手間が少ない")],
    "toothpaste": [("まとめ買い（3本・5本セット）が100gあたり安くなりやすい", size_cheap, "まとめ買い（3本・5本セット）がいつも安いとは限らないので、100gあたりで比べる")],
    "body-soap-refill": [("4L以上の業務用サイズは100mlあたりが安くなりやすい一方、重くて", size_cheap, "4L以上の業務用サイズは重くて")],
    "dolce-gusto-capsule": [("30個入りのマグナムパックが1個あたり安くなりやすい", word("マグナム|30個|30P|60P|30杯", "安"), "30個入りのマグナムパックも見比べる")],
    "garbage-bag-45l": [("が薄いほど安いが、生ゴミや", word(r"0\.01\d?\s*mm|0\.02\s*mm", "安", r"0\.02[5-9]|0\.0[3-9]"), "も確かめる。生ゴミや"),
                        ("くらいの薄手は安く、紙くずなど", word(r"0\.01\d?\s*mm|0\.02\s*mm", "安", r"0\.02[5-9]|0\.0[3-9]"), "くらいの薄手は、紙くずなど")],
    "mask": [("日本製や個包装は単価が高め。", word("日本製|国産|個包装", "高"), ""),
             ("同じ枚数なら、箱にまとめて入っている物のほうが安いことが多いです。", word("個包装", "高"), "日によって変わります。同じ枚数の商品どうしで、1枚あたりの値段を比べてください。")],
    "oralb-brush-head": [("互換品は純正よりかなり安いが、毛の硬さや品質には差がある", word("互換", "安"), "互換品は、毛の硬さや品質に差がある")],
    "laundry-gelball": [("つめかえ用の大袋ほど1回あたりが安い", size_cheap, "つめかえ用の大袋がいつも安いとは限らないので、1回あたりで比べる")],
    "cat-litter": [("1Lあたりがいちばん安くなりやすいのは木質ペレットです。", word("木質|ペレット", "安"), None)],
    "water-2l": [("1本あたりの安いふつうの水で足ります", word("保存", "高"), "ふつうの水で足ります"),
                 ("保存水は1本あたりが高めなので、値段と手間で選んでください", word("保存", "高"), "1本あたりの値段と手間で選んでください")],
    "hand-soap-refill": [("大容量の詰め替え（1L以上）ほど100mlあたりが安い", size_cheap, "大容量の詰め替えがいつも安いとは限らないので、100mlあたりで比べる")],
    "dish-soap-refill": [("超特大の詰め替えは1回の購入額は高いが、単価は最安になりやすい", big_best, "超特大の詰め替えがいつも安いとは限らないので、100mlあたりで比べる")],
    "kairo": [("、1枚あたりの値段はミニのほうが安い傾向です", versus("kairo-mini", "高"), "です")],
    "kairo-mini": [("1枚あたりはレギュラーより安いことが多いが、", versus("kairo", "安"), "")],
    "rice": [("ブレンド米は安いが産地や品種は混ざる", word("ブレンド|複数原料", "安"), "ブレンド米は産地や品種が混ざる"),
             ("10kg・20kgの大袋は1kgあたりが安いが、", size_cheap, ""),
             ("無洗米は研ぐ手間と水が省けるぶん、少し高めのことが多い", word("無洗米", "高"), "無洗米は研ぐ手間と水が省ける"),
             ("で、ブレンド米のほうが安い傾向です", word("ブレンド|複数原料", "安"), "です"),
             ("研ぐ手間と水が省けるぶん、1kgあたりは少し高めのことが多いです", word("無洗米", "高"), "日によって変わるので、1kgあたりの値段で比べてください")],
    "beer-350ml": [("送料無料の2ケース（48本）は、1本あたりで見ると割安になりやすいです", size_cheap, "送料無料の2ケース（48本）も、1本あたりの値段で比べてください")],
    "nespresso-capsule": [("互換品は純正より1個あたりが安いものが多いが、", word("互換", "安"), "互換品は、")],
    "schick-blades": [("、1個あたりは高めのことが多い", word("プレミアム", "高", "カスタム"), "")],
    "pampers": [("小さいサイズほど1枚は安い。", word(SMALL, "安", BIG), ""), ("大きいサイズほど1枚は高くなります。", word(SMALL, "安", BIG), "")],
    "merries": [("小さいサイズほど1枚は安い。", word(SMALL, "安", BIG), ""), ("大きいサイズほど1枚は高くなります。", word(SMALL, "安", BIG), "")],
    "royal-canin-dog": [("同じ小型犬でもミニのほうが100gあたり安いことが多いです", word("ミニ", "安", "プードル"), "同じ小型犬用でも、種類で100gあたりの値段が変わります")],
    "savas": [("同じザバスでも、ソイのほうがホエイより100gあたり安めです", word("ソイ", "安", "ホエイ"), "同じザバスでも、ホエイとソイで100gあたりの値段が変わります")],
    "dog-food-dry": [("大袋は割安だが、", size_cheap, "")],
    "liquid-laundry-refill": [("超特大の詰め替えほど100gあたりが安い", size_cheap, "超特大の詰め替えがいつも安いとは限らないので、100gあたりで比べる")],
    "toilet-paper-single": [("は1mあたりが安くなりやすい", word("倍|芯なし|長", "安"), "は、1mあたりの値段で比べる"),
                            ("再生紙（古紙）100%は安く、パルプ100%はやわらかい傾向", word("再生紙|古紙", "安"), "再生紙（古紙）100%より、パルプ100%のほうがやわらかい傾向")],
    "tissue": [("は単価が高いが、鼻を", word("保湿|鼻セレブ|ローション|カシミヤ", "高"), "は、鼻を"),
              ("5箱パック×数パックのケース買いが最安になりやすい", big_best, "5箱パック×数パックのケース買いも、100組あたりの値段で比べる")],
    "sanitary-napkin": [("多い日用や夜用は1枚あたりが高めなので、日によって使い分けると節約になる", word("多い日|夜", "高"), "多い日用とふつうの日用を、日によって使い分ける")],
    "sanitary-napkin-night": [("夜用は昼用より1枚あたりが高い。", versus("sanitary-napkin", "高"), "")],
    "baby-formula": [("同じ銘柄なら大缶やセットのほうが100gあたりが安い", size_cheap, "同じ銘柄でも、缶の大きさやセット数で100gあたりの値段が変わる"),
                     ("スティック・キューブは持ち運びに便利だが、100gあたりは缶より高い", word("スティック|キューブ", "高"), "スティック・キューブは持ち運びに便利")],
    "food-wrap": [("が長いほど10mあたりが安い", size_cheap, "で10mあたりの値段が変わる"), ("業務用の長巻きは安いが、", size_cheap, "業務用の長巻きは、")],
    "canola-oil": [("1000gクラスのボトルや業務用の大容量が100gあたり安い", size_cheap, "大容量がいつも安いとは限らないので、100gあたりで比べる")],
    "mobile-battery": [("容量（mAh）が大きいほど1000mAhあたりは安いが、重く大きくなる", size_cheap, "容量（mAh）が大きいほど、重く大きくなる")],
    "hana-celeb": [("ふつうのティッシュの2倍ほどするので、", versus("tissue", "高"), "")],
    "baby-wipes": [("ケース買い（12個入りなど）が1枚あたり最安になりやすい", big_best, "ケース買い（12個入りなど）も、1枚あたりの値段で比べる")],
    "disinfect-wipes": [("詰め替え用やまとめ買いが1枚あたり最安になりやすい", big_best, "詰め替え用やまとめ買いも、1枚あたりの値段で比べる")],
    "stick-latte": [("毎日飲むなら好みの甘さの大箱が1本あたり最安になりやすい", big_best, "大箱がいつも安いとは限らないので、1本あたりで比べる")],
    "furusato-tissue": [("60箱などの大口は1箱あたりが安いが、", size_cheap, "60箱などの大口は、")],
    "furusato-softener-refill": [("業務用サイズは1Lあたりが安いが、", size_cheap, "業務用サイズは、")],
    "furusato-pet-sheet": [("薄型は枚数が多くて寄付額あたりが安いが、", word("薄", "安"), "薄型は、")],
}


# 人が読んで確かめた文（その日の値段で変わらない計算・言い切っていない言い方・買い方の注意）。ここか CLAIMS に無い「安い・高い」の文はテストで止まる
REVIEWED = [
    "まとめ買いがいつも安いとは限らない", "割安な日もある", "毎日使う分は安い箱", "安いとも限らない", "液体洗剤のほうが安く済むことがあります", "高い置き場所",
    "がいつも安いとは限らない", "がいつも安いとは限りません", "安い大袋は20kgを超えるものもあります", "安くつくこともある", "送料が600円かかると", "安いことが多い",
    "表示上の単価より割安になることがある", "どの枚数が割安かは", "安いとは限らない", "送料のほうが高くつくことがあります", "送料無料のまとめ買いを選ぶと割安になりやすい",
    "普通の綿棒より高めのことがある", "大袋が安くても", "パックご飯は手間がかからないぶん割高", "送料無料の商品のほうが安くなることがある", "100gあたりは安めのことがあります",
    "クーポンで安くなる店がある", "多い量を選ぶと100gあたりは安くなることが多い", "割安とは限らない", "送料無料の最安」も見て", "度数の高いもの", "少し高くても小さい缶", "1個あたりが安いことがある", "いちばん安い行", "安いからと急に変えず",
    "ザバスより100gあたりが安い商品があります", "割高に見えることがある", "昼は1枚あたりの安いもの", "ショーツ型（はくタイプ）は1枚あたりがさらに高い", "粉ミルクより100mlあたりはかなり高い",
    "表示価格が少し高くても", "公式より高いものがある", "公式店の割引で1本あたりが安くなる",
]


def unregistered(cat, texts):
    """裏取りの登録（CLAIMS）も、人の確認（REVIEWED）も無い「安い・高い」の文"""
    out = []
    for x in texts:
        for z in re.split(r"(?<=。)", x):
            if (re.search(r"安い|割安|安め|安く|高め|高い|割高|高く|最安", z) and not any(w in z for w in REVIEWED)
                    and not any(p[0] in x and (p[0] in z or z in p[0]) for p in CLAIMS.get(cat["slug"], []))):
                out.append(z)
    return out


def true_text(cat, rows, text, peer):
    """text の中の「安い・高い」を今日のデータで確かめ、違えば言い換える。None なら項目ごと出さない"""
    for phrase, test, alt in CLAIMS.get(cat["slug"], []):
        if phrase in text and not test(rows, peer):
            LOG["text"].append({"slug": cat["slug"], "phrase": phrase, "now": alt})
            if alt is None:
                return None
            text = text.replace(phrase, alt)
    return text
