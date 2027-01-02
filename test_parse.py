"""数量解析の回帰テスト: python test_parse.py"""
import re
import build
import guard

CW = ["個入り", "個入", "個", "錠", "粒", "枚入", "枚", "回"]
BW = ["本入り", "本入", "本"]
GW = {"g": 1, "kg": 1000}
MW = build.ML
KW = {"kg": 1, "キロ": 1}
CASES = [
    (CW, "150個入り 3袋セット", 450), (CW, "【3個セット】150個入り", 450), (CW, "60粒/箱×3箱", 180),
    (CW, "50個入×4セット(1個13g)", 200), (CW, "100錠 2個セット", 200), (CW, "112枚入×4袋セット", 448),
    (CW, "112枚 4袋", None), (CW, "1200枚（400枚×3袋）", 1200), (CW, "88枚 66枚 56枚", None),
    (CW, "ゴミ袋 45L 10枚×60冊", 600), (CW, "フィニッシュ 150個入り", 150),
    (BW, "保存水 2L 6本 / 2ケース ( 12本セット ) 長期", 12), (BW, "水 2リットル 9本 天然水", 9),
    (BW, "炭酸水 500ml 48本 (24本×2ケース)", 48), (BW, "40本入り 単3", 40),
    (GW, "500g 4個セット 2kg", 2000), (GW, "(500g×4袋) 2kg", 2000), (GW, "100g/200g/300g", None),
    (GW, "コーヒー豆 1kg", 1000),
    (["枚入り", "枚入", "枚", "シート"], "パンパース テープ Sサイズ 大容量 198枚(66枚×3個）", 198),
    (["枚入り", "枚入", "枚", "シート"], "メリーズ テープ Sサイズ 62枚×4個入", 248),
    (GW, "レーベンスミルク はいはい(2缶入×4セット(1缶810g))", 6480), (GW, "ほほえみらくらくキューブ(27g×120袋)", 3240),
    (CW, "50個入×4セット(1個13g)", 200), (BW, "40本セット 単3電池 LR6N/10S", 40),
    (GW, "オキシクリーン 5.26kg 大容量", 5260), (GW, "オキシクリーン 1500g×2個セット", 3000),
    (["個入り", "個入", "個", "枚入り", "枚入", "枚", "P入", "P"], "貼るカイロ 30個入×8箱", 240),
    (["個入り", "個入", "個", "枚入り", "枚入", "枚", "P入", "P"], "ホッカイロ 貼る 30P", 30),
    (BW, "伊右衛門 525ml×24本", 24),
    (BW, "伊賀の天然水 強炭酸水 500ml×2ケース 48本炭酸", 48), (BW, "強炭酸水 500ml 48本 送料無料 2ケース PET", 48),
    (BW, "おいしい水 富士山 2000ml 【2L×12本(2ケース)】", 12), (BW, "2L×6本入り 2ケース", 12), (BW, "お〜いお茶 600ml×24本×2ケース", 48),
    (GW, "ソイプロテイン 無添加 1kg／3kg(1kg×3袋)", None), (GW, "【4・6個セット】レノア 650g", None),
    (["枚入り", "枚入", "枚"], "【1個・2個・3個セット】ムーニー マシュマロ肌ごこち テープタイプおむつ Mサイズ 6〜11kg 54枚", None),  # 4,360円は1個の値段（2026-12-31）
    (GW, "【1本/2本/3本セット】 サンギ アパガード プレミオ 105g", None),
    (["枚入り", "枚入", "枚"], "【3個セット】ムーニー テープ Mサイズ 54枚", 162),
    (GW, "はいはい 810g 2缶パック", 1620), (GW, "ほほえみ 800g×2缶", 1600), (GW, "はぐくみ 800g×8缶 ケース", 6400),
    (MW, "ハンドソープ 詰め替え 770ml×3袋", 2310), (MW, "食器用洗剤 詰め替え 超特大 1.2L", 1200),
    (MW, "ボディソープ つめかえ 2000mL 2個セット", 4000), (MW, "柔軟剤 詰め替え 1250ml 380ml", None),
    (MW, "ソフラン 柔軟剤 詰め替え メガジャンボ 2100ml×6袋 4袋 2袋 大容量", None), (MW, "アタック 2380g×6袋 4袋 2袋", None), (MW, "ハミング 詰め替え 1190ml×6袋", 7140),
    (KW, "コシヒカリ 令和7年産 5kg×2袋", 10), (KW, "ブレンド米 20kg (10kg×2)", 20), (KW, "お米 2kg 5kg 10kg 選べる", None),
    (GW, "ロイヤルカナン インドア 4kg 単品 2個セット まとめ買い", None),
    ({"mAh": 1}, "Anker モバイルバッテリー 10000mAh 22.5W", 10000), ({"mAh": 1}, "モバイルバッテリー 5000mAh 10000mAh 選べる", None),
]

TI = {"size": r"(\d{2,3})\s*組", "pack": r"箱|個", "lo": 300, "hi": 100000}
PRODUCT_CASES = [
    (build.TP_PARSER, "トイレットペーパー ダブル 30m 12ロール×4パック", 1440),
    (build.TP_PARSER, "トイレットペーパー シングル 60m 48ロール(12ロール×4パック)", 2880),
    (build.TP_PARSER, "1.5倍巻 45m 12R 8パックセット", 4320),
    (build.TP_PARSER, "トイレットペーパー 114mm×27.5m ダブル 96ロール", 2640),
    (build.TP_PARSER, "シングル60m ダブル30m 12ロール", None),
    # 2026-12-14 ロール数と外袋の数が別に書かれた出品（×が無い）
    (build.TP_PARSER, "【送料無料】 アウトレットロール 60m シングル 12ロール 8パック 送料無料（一部地域除く）", 5760),
    (build.TP_PARSER, "再生紙 3倍巻き トイレットペーパー シングル 芯なし 170m 6ロール 170m×8袋 3倍", 8160),
    (build.TP_PARSER, "良い紙業務用コアレス108mm幅 150m巻 芯なし 6R 8パック 太穴", 7200),
    (build.TP_PARSER, "【8袋】 エルヴェール トイレットS 200m6R 21000693 エリエール", 9600),
    (build.TP_PARSER, "エリエールイーナ トイレットペーパー 12ロール シングル100m 1パック", 1200),
    (build.TP_PARSER, "トイレットペーパー ダブル シュシュピンク シュシュプリント 72ロール 64ロール 2倍巻き 50m巻 12ロール × 6パック 8ロール × 8パック", None),
    (TI, "ティッシュ 160組 5箱×12パック", 9600), (TI, "ティッシュペーパー 150組(300枚) 60箱(5箱×12パック)", 9000),
    (TI, "エリエール 180組 5箱 ×10セット", 9000), (TI, "鼻セレブ 200組 5箱", 1000),
    (TI, "【50・90個】ティッシュ 300枚（150組）", None), (TI, "ソフトパック 200組 大容量 80個 90個", None),
    (TI, "400枚 ( 200組 ) 80個 大容量 5個 × 16", 16000),
]

if __name__ == "__main__":
    bad = [(n, build.parse_count(n, w, 2, 10000), e) for w, n, e in CASES if build.parse_count(n, w, 2, 10000) != e]
    bad += [(n, build.parse_product(n, **p), e) for p, n, e in PRODUCT_CASES if build.parse_product(n, **p) != e]
    VOL_CASES = [("【中古】呪術廻戦 全巻セット 1-29巻 完結", 29), ("鬼滅の刃 全23巻 完結セット 新品", 23),
                 ("ワンピース 全巻セット 1～111巻", 111), ("進撃の巨人 全巻 34冊セット", 34), ("お好きな巻 1冊から 全巻対応", None)]
    bad += [(n, build.parse_volumes(n)[0], e) for n, e in VOL_CASES if build.parse_volumes(n)[0] != e]
    LIMIT_CASES = [  # 購入・同梱の上限は数量ではない
        (lambda n: build.parse_product(build.strip_limits(n), **build.CATEGORIES_BY_SLUG["food-wrap"]["parser"]), "【お一人様2個まで】旭化成 業務用サランラップ BOXタイプ 30cm×50m", 50),
        (lambda n: build.parse_product(build.strip_limits(n), **build.CATEGORIES_BY_SLUG["liquid-milk"]["parser"]), "明治ほほえみ らくらくミルク240ml 6本入り【0から1歳用】【2セットまで】", 1440),
        (lambda n: build.parse_volumes(build.strip_limits(n))[0], "【中古】HUNTER×HUNTER 37巻全巻セット150冊迄同梱ok 2k-0953", None),
    ]
    bad += [(n, f(n), e) for f, n, e in LIMIT_CASES if f(n) != e]
    OTHER_CASES = [  # 漫画: 別作品の名前が入った出品はそのページに載せない
        ("manga-kimetsu", "【中古】七つの大罪 1〜41巻 完結・おまけ 付き 鈴木央 講談社 レンタル落ち 鬼滅の刃 全巻", 0),
        ("manga-kimetsu", "【中古】鬼滅の刃 1〜23巻 漫画 全巻セット 完結 ジャンプコミックス 吾峠呼世晴 集英社", 1),
        ("manga-nanatsu", "【中古】七つの大罪 1〜41巻 漫画 全巻セット 完結 週マガKC 鈴木央 講談社", 1),
        ("manga-hunter", "HUNTER×HUNTER ハンターハンター ＜1〜39巻＞ 冨樫義博 全巻", 1),
        ("manga-slamdunk", "【中古】 送料無料 バガボンド 1-37巻 井上雄彦(スラムダンク著者) バカボンド 中古コミック 全巻セット", 0),
        ("mask", "マスク 子供 マスク 不織布 子供用 小学生 50枚 x 6箱 300枚", 0),
        ("mask", "【血色不織布マスク】マスク 子供 不織布マスク 50枚 ×20箱 カラーマスク快適 子供用 小さめ プリーツ", 0),
    ]
    def _n_rows(slug, name):
        it = {"itemName": name, "itemPrice": 5000, "reviewCount": 0}
        return len(build.rank([it], build.CATEGORIES_BY_SLUG[slug]))
    bad += [(n, _n_rows(s, n), e) for s, n, e in OTHER_CASES if _n_rows(s, n) != e]
    LIMIT_CASES = LIMIT_CASES + [(None, n, e) for s, n, e in OTHER_CASES]
    # マスク: 子供専用は除外、「大人・キッズ選べる」は残す（ng_unless）
    _MASK_KEEP = [("プリーツマスク 50枚 血色マスク 不織布マスク 大きい 大きめ キッズ 子供用 小さめ 小さい サイズ", 1),
                  ("マスク プリーツ 不織布 50枚 12箱 600枚セット 不織布マスク 子供 大人 立体", 1),
                  ("【血色不織布マスク】マスク 子供 不織布マスク 50枚 ×20箱 カラーマスク快適 子供用 小さめ プリーツ", 0)]
    def _n_mask(name):
        return len(build.rank([{"itemName": name, "itemPrice": 400, "reviewCount": 50, "itemCode": "m"}], build.CATEGORIES_BY_SLUG["mask"]))
    bad += [(n, _n_mask(n), e) for n, e in _MASK_KEEP if _n_mask(n) != e]
    LIMIT_CASES = LIMIT_CASES + [(None, n, e) for n, e in _MASK_KEEP]
    # 同じメーカー・同じ枚数・同じ値段の出品は1行に（テープS: メリーズ296枚が書き方違いで2行出ていた）
    _its = [{"itemName": "花王 メリーズさらさらエアスルー テープ Sサイズ (4~8kg)296枚 (74枚×4) 送料無料", "itemPrice": 7150, "reviewCount": 50, "itemCode": "a"},
            {"itemName": "メリーズ テープ Sサイズ 74シート×4個入り", "itemPrice": 7150, "reviewCount": 50, "itemCode": "b"},
            {"itemName": "ムーニー テープ Sサイズ 74枚×4 (4~8kg)", "itemPrice": 7150, "reviewCount": 50, "itemCode": "c"}]
    _n = len(build.rank(_its, build.CATEGORIES_BY_SLUG["diaper-tape-s"]))
    if _n != 2:
        bad.append(("同一出品のまとめ(テープS)", _n, 2))
    LIMIT_CASES = LIMIT_CASES + [(None, "same-listing", 2)]
    # 漫画: 系列店が同じ文面・同じ値段で出している全巻セットは1行に（スラムダンク・BLEACHで1位と2位が同じだった）
    _its = [{"itemName": "【漫画全巻セット】【中古】BLEACH（ブリーチ） ＜1〜74巻完結＞ 久保帯人", "itemPrice": 14600, "reviewCount": 0, "shopName": "A"},
            {"itemName": "【漫画】【中古】BLEACH（ブリーチ） ＜1〜74巻完結＞ 久保帯人 【全巻セット】", "itemPrice": 14600, "reviewCount": 0, "shopName": "B"},
            {"itemName": "【中古】BLEACH ブリーチ (1-74巻 全巻) 全巻セット", "itemPrice": 14600, "reviewCount": 0, "shopName": "C"}]
    _n = len(build.rank(_its, build.CATEGORIES_BY_SLUG["manga-bleach"]))
    if _n != 2:
        bad.append(("系列店の同じ出品のまとめ(漫画)", _n, 2))
    LIMIT_CASES = LIMIT_CASES + [(None, "same-manga-listing", 2)]
    # ラップ: 業務用（30本ケース・750mロール）は印を付けて「最安」に出さない。家庭用100mは対象外
    for _name, _e in [("まとめ買い 業務用 キッチニスタラップ 30cm×100m 外刃タイプ 30本入", True),
                      ("ポリマラップ R300 幅30cm×750m 2本", True), ("リケンラップ VS300 ラップ 30cm×500m 1本 塩ビラップ", True), ("リケンラップ たっぷり 30cm*100m(3本パック)", False),
                      ("宇部フィルム ポリラップ 30cm×50m", False)]:
        _r = build.rank([{"itemName": _name, "itemPrice": 3000, "reviewCount": 10}], build.CATEGORIES_BY_SLUG["food-wrap"])
        if not _r or _r[0]["biz"] != _e:
            bad.append(("ラップ業務用", _name, _e))
        LIMIT_CASES = LIMIT_CASES + [(None, _name, _e)]
    PICK_CASES = [  # ペットシーツのサイズ選択式: レギュラーの枚数だけ（最小）
        ("Air Ultra Lightシート ペットシーツ　レギュラー　800枚　(200枚×4袋)　ワイド　400枚　(100枚×4袋)", 800),
        ("ペットシーツ 薄型 レギュラー800枚 レギュラー1200枚 ワイド400枚 ワイド600枚 ダブルワイド 200枚", 800),
        ("ペットシーツ ワイド 200枚 レギュラー 400枚 スーパーワイド 100枚 大容量", 400),
        ("猛吸くん 4袋セット〔レギュラーサイズ(400枚)/ワイドサイズ(200枚)/スーパーワイドサイズ(100枚)〕", 400),
        ("ペットシーツ レギュラー ワイド 800枚 おしっこシート 400枚 薄型", None),
        ("ペットシーツ 中厚型 レギュラー ワイド スーパーワイド 1ケース", None),
        ("超薄型 ペットシーツ レギュラー 1200枚 800枚 ワイド 600枚 400枚 スーパーワイド 300枚 200枚", 800),
        ("超薄型 ペットシーツ レギュラー 1200枚（300枚×4袋） ワイド 600枚（150枚×4袋）", 1200),
    ]
    bad += [(n, build.size_pick_min(n, "レギュラー", 20, 3000), e) for n, e in PICK_CASES
            if build.size_pick_min(n, "レギュラー", 20, 3000) != e]
    WIDE = build.CATEGORIES_BY_SLUG["pet-sheet-wide"]["size_word"]
    WIDE_CASES = [(n, e) for (n, _), e in zip(PICK_CASES, [400, 400, 200, 200, None, None, 400, 600])]
    bad += [(n, build.size_pick_min(n, WIDE, 20, 3000), e) for n, e in WIDE_CASES
            if build.size_pick_min(n, WIDE, 20, 3000) != e]
    LIMIT_CASES = LIMIT_CASES + [(None, n, e) for n, e in PICK_CASES]
    # 漫画: 1冊3,000円超の全巻セット（透明カバー付きの高額出品）は載せない
    _ck = build.CATEGORIES_BY_SLUG["manga-chiikawa"]
    _r = build.rank([{"itemName": n, "itemPrice": p, "reviewCount": 0} for n, p in [
        ("[新品]ちいかわ なんか小さくてかわいいやつ (1-9巻 最新刊) 全巻セット", 12595),
        ("【中古】ちいかわ なんか小さくてかわいいやつ 1〜8巻 までの全巻セット ワイドKC ナガノ 講談社", 14300),
        ("【予約商品】ちいかわ なんか小さくてかわいいやつ コミック 全巻セット（1-8巻セット・以下続巻)ナガノ 「透明カバー付」", 64580)]], _ck)
    if len(_r) != 2 or any(r["price"] == 64580 for r in _r):
        bad.append(("漫画の高額外れ値", [r["price"] for r in _r], 2))
    LIMIT_CASES = LIMIT_CASES + [(None, "漫画の高額外れ値", 2)]
    # ふるさと納税: 回数が決まった定期便は載せない（1回分で割ると単価が回数倍になる）。選べる出品は残す
    _fw = build.CATEGORIES_BY_SLUG["furusato-water-2l"]
    _r = build.rank([{"itemName": n, "itemPrice": p, "reviewCount": 5, "itemCode": "f123456-x:1"} for n, p in [
        ("【ふるさと納税】 《定期便》 四万十の純天然水 (2L×6本)×2ケース 3回コース 水 天然水", 24000),
        ("【ふるさと納税】＜定期便＞ 水の王国 ミネラルウォーター 2L×6本 2ヶ月毎に1回 ＜全3回＞ 定期便", 27000),
        ("【ふるさと納税】水 ミネラルウォーター 2L 定期便《出荷時期をお選びください》 熊本イオン純天然水 1箱 10本 2箱 20本", 4700)]], _fw)
    if [r["price"] for r in _r] != [4700]:
        bad.append(("ふるさと納税の定期便", [r["price"] for r in _r], [4700]))
    LIMIT_CASES = LIMIT_CASES + [(None, "ふるさと納税の定期便", 1)]
    # 枚数の選択式（「30・40・60・90・150枚」）は最大の150枚で割らず、最小の30枚で割る（2026-11-23 マスク1位 798円が5.3円/枚と表示）
    _mk = build.CATEGORIES_BY_SLUG["mask"]
    _r = build.rank([{"itemName": "マスク 不織布 アイリスオーヤマ 立体 30・40・60・90・150枚 立体マスク バイカラー", "itemPrice": 798, "reviewCount": 50}], _mk)
    if [round(r["unit_price"], 2) for r in _r] not in ([], [26.6]):
        bad.append(("枚数の選択式", [round(r["unit_price"], 2) for r in _r], [26.6]))
    LIMIT_CASES = LIMIT_CASES + [(None, "枚数の選択式", 1)]
    # 表示名: 店の宣伝を外しても商品名は残す
    NAME_CASES = [
        ("【ポイント10倍！11/19-12/31迄】P&G アリエールジェルボール4D微香 83個×4個セット", "P&G アリエールジェルボール4D微香 83個×4個セット"),
        ("【ポイント5倍 要エントリー】アタック消臭ストロングジェル 4kg×4本／ケース 花王プロシリーズ", "アタック消臭ストロングジェル 4kg×4本／ケース 花王プロシリーズ"),
        ("[エントリーで最大ポイント10倍/スタンプラリー]【公式】水 2リットル 9本 天然水", "水 2リットル 9本 天然水"),
        ("ソニッケアー 替えブラシ/当店全商品P5倍!BLACKFRIDAY中！要エントリー/ HX6064 4本入", "ソニッケアー 替えブラシ HX6064 4本入"),
        ("【推しの子】 1〜16巻 漫画 全巻セット 完結", "推しの子 1〜16巻 漫画 全巻セット 完結"),
    ]
    bad += [(n, build.clean_name(n, 200), e) for n, e in NAME_CASES if build.clean_name(n, 200) != e]
    LIMIT_CASES = LIMIT_CASES + [(None, n, e) for n, e in NAME_CASES]
    VOL_CASES = VOL_CASES + LIMIT_CASES
    CASES = CASES + PRODUCT_CASES + VOL_CASES
    # 種類の表: 語の無い種類（その他）が無ければ、どれにも当たらない出品は表に入れない（歯磨き粉のジェルコートF表）
    _vc = {"slug": "_vt_test", "variants": [("ジェルコートF", ["ジェルコート"])]}
    _vr = [{"name": "クリニカ 130g", "count": 130, "unit_price": 400.0},
           {"name": "コンクール ジェルコートF 90g×6本", "count": 540, "unit_price": 1129.3},
           {"name": "ジェルコートF 90g", "count": 90, "unit_price": 1344.4}]
    _vt = [(lb, k) for lb, k, _ in build.variant_table(_vc, _vr)]
    if _vt != [("ジェルコートF", 90), ("ジェルコートF", 540)]:
        bad.append(("variant_table その他なし", _vt, "ジェルコートFの90と540だけ"))
    CASES = CASES + [None]
    # 「合計16本」と書いてあればそれが総数（2026-12-02 オーラルB互換「4本セット（4セット合計16本）」を64本と読んでいた）
    _oc = build.CATEGORIES_BY_SLUG["oralb-brush-head"]
    _on = "ブラウン オーラルB EB20 パーフェクトクリーン 対応 互換 電動歯ブラシ用 替えブラシ 4本セット Braun oral b オーラルb 交換 (4セット合計16本) 【M】"
    _got = build.parse_count(_on, _oc["words"])
    if _got != 16:
        bad.append((_on, _got, 16))
    CASES = CASES + [None]
    # 名前の「○円ぽっきり」と価格が合わない出品は除外（2026-12-02 オーラルB互換「12本1000円ぽっきり」が369円＝30.75円/本で2位）
    for _n, _p, _e in [("【12本1000円ぽっきり】ブラウン オーラルb 替えブラシ 互換", 369, True),
                       ("ブラウン オーラルB 替えブラシ 互換 EB25-X 【12本セット】 4本入×3セット 送料無料 1000円ポッキリ", 1000, False),
                       ("アタック 詰め替え 900g×9個", 3645, False)]:
        if build.price_mismatch(_n, _p) != _e:
            bad.append((_n, _p, _e))
    CASES = CASES + [None] * 3
    # 種類の表に当たる出品だけレビュー条件を外す（2026-12-03 ボディソープのボタニスト クリアクレンズ）
    _rc = {"slug": "_vmr_test", "keyword": "x", "words": {"ml": 1}, "range": (200, 20000), "per": 100, "min_reviews": 10,
           "variants": [("クリアクレンズ", ["クリアクレンズ"])], "variant_min_reviews": 0}
    _ri = [{"itemName": "ボタニスト クリアクレンズ つめかえ用 425ml", "itemPrice": 946, "reviewCount": 0, "itemCode": "a:1"},
           {"itemName": "無名ボディソープ 詰め替え 400ml", "itemPrice": 300, "reviewCount": 0, "itemCode": "b:1"}]
    _rn = [r["name"][:5] for r in build.VARIANT_ROWS.get("_vmr_test", [])] if build.rank(_ri, _rc) is not None else []
    if _rn != ["ボタニスト"]:
        bad.append(("variant_min_reviews", _rn, "クリアクレンズだけ残る"))
    CASES = CASES + [None]
    # 食洗機タブレット（2026-12-02 掲載9件の原因＝袋数・セット数の読み落とし）
    _dc = build.CATEGORIES_BY_SLUG["dishwasher-tablet"]
    for _n, _e in [("フィニッシュ タブレット洗剤 プレミアムパワーボールキューブ オールインワン L 58個入×3個", 174),
                   ("フィニッシュ オールインワンタブレット 94個入×2個 食洗機用洗剤", 188),
                   ("フィニッシュ オールインワンタブレット 94個入り 6袋 食洗器用洗剤 お徳用サイズ 99.9％除菌 大容量", 564),
                   ("【1袋94個入】finish フィニッシュ パワーボール オールインワン 94個 コストコ 大容量", 94),
                   ("フィニッシュ タブレット 5g×150粒 4袋 洗剤 食洗機用", None)]:  # 粒の後ろの袋数は1袋か合計か読めない＝載せない（従来どおり）
        _g = build.parse_count(build.strip_limits(_n), _dc["words"], *_dc.get("range", (5, 3000)))
        if _g != _e:
            bad.append((_n, _g, _e))
    CASES = CASES + [None] * 5
    # 食洗機タブレットのシリーズ判定は名前の先頭で（後ろの検索語・試供品でオールインワンにしない）
    for _n, _e in [("フィニッシュ タブレット 150個 コストコ 食洗機 洗剤 固形 大容量 業務用 酵素 漂白 除菌 使い方 送料無料 Finish レキットベンキーザー パワーボール 比較 食器洗い洗浄機", "フィニッシュ パワーキューブ"),
                   ("食洗機洗剤 フィニッシュ タブレット パワーキューブ 100個 ×2 (200回分) + 試供品付き(食洗機洗剤 オールインワン プレミアムパワーボールキューブ 3個)", "フィニッシュ パワーキューブ"),
                   ("フィニッシュ ウルトラタブレット M フィニッシュ ふぃにっしゅ タブレット 自動食洗器洗剤 食洗器 予洗い不要 粉末 ジェル パワーボール フィニッシュ", "フィニッシュ ウルトラ"),
                   ("【10個セット】 レキットベンキーザー フィニッシュ タブレット洗剤 プレミアムパワーボールキューブ オールインワン L(58個入)×10個セット【正規品】", "フィニッシュ オールインワン"),
                   ("フィニッシュ オールインワンタブレット 94個入り 6袋 食洗器用洗剤", "フィニッシュ オールインワン")]:
        _g = build.product_line(_n, _dc)
        if _g != _e:
            bad.append((_n, _g, _e))
    CASES = CASES + [None] * 5
    # キッチンペーパー（2026-12-05 ふるさと納税 4件の原因＝「4ロール … (12パック)」と「選べる回数」「定期便」で落ちていた）
    _kp = build.CATEGORIES_BY_SLUG["kitchen-paper"]["parser"]
    for _n, _e in [("ネピア激吸収キッチンタオル4ロール　2枚重ね　100カット　(12パック)_ 送料無料", 4800),
                   ("ネピア 激吸収 キッチンタオル 4ロール (2枚重ね 100カット)×12パック", 4800),
                   ("エリエール キッチンタオル 100カット 4ロール 70カット 2ロール", None),  # 長さ違いの羅列は従来どおり読まない
                   ("キッチンタオル 100カット 4ロール 6ロール", None)]:  # 同じ単位の個数違い＝選択式
        _g = build.parse_product(build.strip_limits(_n), **_kp)
        if _g != _e:
            bad.append((_n, _g, _e))
    _fk = build.CATEGORIES_BY_SLUG["furusato-kitchen-paper"]
    _base = {"itemCode": "f442011-oita:10000767", "itemPrice": 14000, "reviewCount": 164, "reviewAverage": 4.5,
             "postageFlag": 0, "affiliateRate": 30, "itemUrl": "https://item.rakuten.co.jp/f442011-oita/10000767/"}
    for _n, _e in [("【ふるさと納税】グッと吸い込むキッチンタオル100カット（4ロール×12パック）【選べる回数 1回/2回/3回/4回/6回】 日本製 定期便", 1),
                   ("【ふるさと納税】キッチンタオル100カット（4ロール×12パック）【選べる回数 2回/3回/6回】 定期便", 0),  # 1回が無い定期便は載せない
                   ("【ふるさと納税】キッチンタオル70カット【選べる内容量 32ロール or 48ロール】【選べる回数 1回/2回】", 0)]:  # 内容量の選択は載せない
        _g = len(build.rank([dict(_base, itemName=_n)], _fk))
        if _g != _e:
            bad.append((_n, _g, _e))
    CASES = CASES + [None] * 7
    # 貼るカイロ（2026-12-05 ミニ7件・レギュラー12件の原因＝大手メーカーの定番はレビュー0〜9件で落ちていた）
    _kc = build.CATEGORIES_BY_SLUG["kairo"]
    for _n, _e in [("【送料込・まとめ買い×6点セット】小林製薬 桐灰カイロ はる 30個入", 180),
                   ("【 まとめ買い2個セット 】 使いすて屋外専用貼るカイロ 快温くんプラス 鬼熱 レギュラー 30個入 【 送料無料 】", 60),
                   ("興和 ホッカイロ ぬくぬく日和 貼るレギュラー 30個入り x 8個セット", 240)]:
        _g = build.parse_count(build.strip_limits(_n), _kc["words"], *_kc.get("range", (5, 3000)))
        if _g != _e:
            bad.append((_n, _g, _e))
    _kb = {"itemCode": "shop:1", "itemPrice": 900, "reviewCount": 2, "reviewAverage": 4.5, "postageFlag": 0, "affiliateRate": 3,
           "itemUrl": "https://item.rakuten.co.jp/shop/1/"}
    for _n, _e in [("ぽかぽか家族　貼るミニ　60個入", 1),  # 大手の定番はレビューが少なくても載せる
                   ("カイロ 貼る 貼るカイロ ミニ 60枚 まとめ買い 使い捨て", 0)]:  # ノーブランドはレビュー10件以上のまま
        _g = len(build.rank([dict(_kb, itemName=_n)], build.CATEGORIES_BY_SLUG["kairo-mini"]))
        if _g != _e:
            bad.append((_n, _g, _e))
    CASES = CASES + [None] * 5
    # 入れ子の数（2026-12-15 パックご飯・入浴剤・ちゅ〜る）
    for _s, _n, _e in [
            ("pack-rice", "サトウのごはん 銀シャリ 5食パック (200g×5食)×8袋入 サトウ食品", 8000),
            ("pack-rice", "【80食】サトウのごはん 5食パック 200g 5食×16袋 80個 2ケース", 16000),
            ("pack-rice", "ふんわりごはん 計24食分 (200g ×3食パック ×8セット)", 4800),
            ("pack-rice", "低温製法米のおいしいごはん(10食入×4袋セット( 1食180g))", 7200),
            ("pack-rice", "パックご飯 【40食/48食セット】 180g アイリスオーヤマ", None),
            ("pack-rice", "米 パックご飯 200g ×10食 30食 40食 80食 ご飯パック", None),
            ("pack-rice", "パックご飯 120g 150g 180g 24食セット", None),
            ("bath-salt", "花王 バブ 入浴剤 4種類の香り 炭酸 80錠（4種類x20錠）", 80),
            ("bath-salt", "バブ クール 薬用入浴剤 80錠（4種類×各20錠）×2箱", 160),
            ("bath-salt", "温泡 入浴剤 炭酸 こだわりゆず( 5錠×4種)", 20),
            ("bath-salt", "美容入浴剤 重炭酸 2～30回分 入浴剤", None),
            ("bath-salt", "重炭酸 入浴剤 90錠", None),
            ("cat-churu", "チャオ ちゅ〜る まぐろバラエティ(20本入×6セット(1本14g))", 120),
            ("cat-churu", "チャオ ちゅ〜る いなば (14g×4本)×48個", 192),
            ("cat-churu", "猫 ちゅーる 4本入り 選べる 7袋 セット", None),
            ("beer-350ml", "アサヒ スーパードライ 350ml×2ケース/48本 YTR ビール", 48),
            ("beer-350ml", "ビール サントリー 金麦 350ml×48本 (24本×2ケース) 送料無料", 48),
            ("beer-350ml", "キリン 一番搾り生ビール(24本入×2箱セット(1本350ml))", 48),
            ("beer-350ml", "サッポロ 黒ラベル(350ml*24本)", 24),
            ("chuhai-350ml", "檸檬堂 定番レモン 350ml 缶 24本入り×3ケース", 72),
            ("cat-food-wet", "アイシア 黒缶 ささみ入りかつお 【160g×3缶×18個】 | 160g 3缶 18個", 8640),
            ("cat-food-wet", "キャットフード 銀のスプーン 缶 70g×48", 3360),
            ("adult-diaper-pants", "大人用紙おむつ パンツ ケース(合計80枚入[20枚×4袋])", 80),
            ("adult-diaper-pants", "ライフリー うす型軽快パンツ M 32枚×2袋 300ml", 64)]:
        _c = build.CATEGORIES_BY_SLUG[_s]
        _r = build.parse_nested(_n, lo=_c["range"][0], hi=_c["range"][1], **_c["nested"])
        _g = _r[0] if _r else None
        if _g != _e:
            bad.append((_n, _g, _e))
    CASES = CASES + [None] * 24
    # 「○個セット」とロール数（2026-12-17）、2weekのファインUVはシードの商品
    for _n, _e in [("【6個セット】トイレットペーパー ネピア ネピネピ トイレットロール 12ロール シングル 50m巻き 541354", 3600),
                   ("トイレットペーパー シングル 60m 12ロール 8個セット", 5760),
                   ("トイレットペーパー シングル 60m 12ロール", 720),
                   ("トイレットペーパー シングル 60m 12ロール×6パック 1セット", 4320)]:
        _g = build.parse_product(_n, **build.TP_PARSER)
        if _g != _e:
            bad.append((_n, _g, _e))
    _g = build.brand_of("2ウィークファインUV plus 4箱セット 両眼6ヶ月分(シード/2WEEK)", build.KYOKI_BRANDS["contact-2week"])
    if _g != "シード":
        bad.append(("ファインUV", _g, "シード"))
    CASES = CASES + [None] * 5
    # 同じ商品をまとめても、送料無料の最安は残る（2026-12-16 アリエール83個）
    _fb = {"reviewCount": 30, "reviewAverage": 4.9, "affiliateRate": 3}
    _fr = build.rank([dict(_fb, itemCode="a:1", itemUrl="https://item.rakuten.co.jp/a/1/", itemPrice=1986, postageFlag=1,
                           itemName="P&G アリエールジェルボール4D微香 つめかえメガジャンボサイズ 83個"),
                      dict(_fb, itemCode="a:2", itemUrl="https://item.rakuten.co.jp/a/2/", itemPrice=8200, postageFlag=0,
                           itemName="P&G アリエールジェルボール4D微香 つめかえメガジャンボサイズ 83個×4個セット"),
                      dict(_fb, itemCode="a:3", itemUrl="https://item.rakuten.co.jp/a/3/", itemPrice=8700, postageFlag=0,
                           itemName="P&G アリエールジェルボール4D微香 つめかえメガジャンボサイズ 83個×4個セット")],
                     build.CATEGORIES_BY_SLUG["laundry-gelball"])
    if [r["price"] for r in _fr] != [1986, 8200] or build.best_row(_fr)["price"] != 8200:
        bad.append(("送料無料の最安が消える", [r["price"] for r in _fr], [1986, 8200]))
    CASES = CASES + [None]
    # 2026-12-18 「×10セット」と「10箱」が同じ数の二重書き、ナプキンの「28個入×2 16個セット」
    for _n, _e in [("クリネックス ティッシュペーパー 至高3枚重ね480枚(160組)×10セット ティッシュボックス 10箱 消耗品", 1600),
                   ("ティッシュ 160組 5箱 3セット", 2400)]:
        _g = build.parse_product(_n, **build.CATEGORIES_BY_SLUG["tissue"]["parser"])
        if _g != _e:
            bad.append((_n, _g, _e))
    for _n, _e in [("花王 ロリエ肌きれいガード昼用羽なし28個入×2 16個セット | ロリエ 昼用 28枚 羽なし", 896),
                   ("花王 ロリエ肌きれいガード昼用羽なし28個入×2 | ロリエ 昼用 28枚 羽なし", 56),
                   ("【まとめ買い×12個セット】花王 ロリエ 昼用 羽なし 28個入×2個パック", 672),
                   ("ケース販売 12個セット(1ケース) ロリエ 昼用 28個入×2パック入り×12個セット(1ケース)", 672),
                   ("ソフィ はだおもい 多い昼用 羽なし 21cm(32枚入*7個セット)", 224)]:
        _g = build.parse_count(build.napkin_packs(_n), ["枚入り", "枚入", "枚"], 15, 2000)
        if _g != _e:
            bad.append((_n, _g, _e))
    CASES = CASES + [None] * 7
    # 2026-12-19 ペットシーツ「(各4パック)」、別の商品の混入
    _b = dict(postageFlag=0, reviewCount=50, reviewAverage=4.5, shopName="t", affiliateRate=2, itemUrl="https://item.rakuten.co.jp/x/1/")
    def _cnt(slug, name, code="x:1", price=3000):
        _r = build.rank([dict(_b, itemName=name, itemCode=code, itemPrice=price)], build.CATEGORIES_BY_SLUG[slug])
        return _r[0]["count"] if _r else None
    _F = "f123456-aa:1"
    _T19 = [
        ("furusato-pet-sheet", "【ふるさと納税】選べるサイズ/枚数 ネオシーツFX ホワイト レギュラー 148枚 / ワイドサイズ 74枚 (各4パック) ペットシーツ 薄型", _F, 592),
        ("furusato-pet-sheet", "【ふるさと納税】 ペットシート 「こまめだワン」 選べるサイズ レギュラー640枚 / ワイド320枚 / スーパーワイド128枚", _F, 640),
        ("furusato-pet-sheet", "【ふるさと納税】 システムトイレ用 各社共通 活性炭消臭シート ペットシーツ 20枚×8袋", _F, None),
        ("furusato-pet-sheet", "【ふるさと納税】 定期便 年3回 コーチョー ネオシーツ +カーボンDX レギュラー 88枚入×4パックペットシーツ", _F, None),
        ("furusato-pet-sheet-wide", "【ふるさと納税】ペットシーツ 超吸収 ダブルワイド20枚 CPS-20DW 超吸収ペットシーツ", _F, None),
        ("furusato-pet-sheet-wide", "【ふるさと納税】LOVEわんシート ペットシーツ ワイド 薄型 80枚×4袋 白色", _F, 320),
        ("body-soap-refill", "花王 ビオレu 角層まで浸透するバスミルクパウダリーの香り つめかえ用 480ml", "x:1", None),
        ("body-soap-refill", "花王｜Kao [指定医薬部外品] ビオレu 手指の消毒液 つめかえ用 420mL", "x:1", None),
        ("body-soap-refill", "ビオレuボディウォッシュつめかえ用(1320ml×4セット)", "x:1", 5280),
        ("disinfect-wipes", "ペット用ウェットティッシュ 犬 猫 大判 厚手 詰替用150枚 除菌", "x:1", None),
    ]
    for _s, _n, _c, _e in _T19:
        _g = _cnt(_s, _n, _c)
        if _g != _e:
            bad.append((_s, _n, _g, _e))
    CASES = CASES + [None] * len(_T19)
    # 2026-12-20 おせち「4人前×3食分」、除菌シートの三重の掛け算と混入、宣伝の日付で商品名が消える
    _T20 = [
        ("osechi", "ディズニー キャラクターおせち・三段重「ミッキー＆ミニー」≪ 4人前 ×3食分≫ 豪華 おせち", 4, 28200),
        ("osechi", "おせち 2027 和風 三段重 4〜5人前 冷蔵", 4, 20000),
        ("disinfect-wipes", "シルコット アルコール除菌ウェットティッシュ 詰替(40枚*8コ入*4コセット)", 1280, 4744),
        ("disinfect-wipes", "イータック抗菌化ウエットシート(60枚入*3袋セット) 除菌シート", 180, 1746),
        ("disinfect-wipes", "清潔習慣 アルコールタイプ 除菌ウェットティシュ 詰替用 100枚×36個セット", 3600, 5448),
        ("disinfect-wipes", "ライオン ペットキレイ 除菌できるウェットティッシュ 80枚", None, 278),
        ("dish-soap-refill", "ジョイペット 天然成分消臭剤 オシッコのニオイ・汚れ専用 消臭＆除菌 詰替用 240ml", None, 355),
    ]
    for _s, _n, _e, _p in _T20:
        _g = _cnt(_s, _n, "x:1", _p)
        if _g != _e:
            bad.append((_s, _n, _g, _e))
    _C20 = [
        ("12/19 20:00〜12/21 17:00までP2倍 【最強配送】【送料無料】キリン 本搾り レモン 350ml×2ケース/48本 YTR syn ssyn", "キリン 本搾り レモン 350ml×2ケース/48本"),
        ("P5倍キャンペーン！12/19の20時から※要エントリー※ エルコンワンデー 30枚入 2箱セット", "エルコンワンデー 30枚入 2箱セット"),
        ("大感謝祭期間中はエントリーで全品ポイント5倍! サンガリア あなたのお茶 500ml", "サンガリア あなたのお茶 500ml"),
        ("ライオン 4kg×4本／ケース", "ライオン 4kg×4本／ケース"),
        # 2026-12-22 終わりの時刻が無い宣伝で「12/21 20:00〜12 48本」になっていた
        ("12/21 20:00〜12/25までP2倍 【最強配送】【送料無料】サントリー こだわり酒場のレモンサワー 追い足しレモン 5％ 350ml×2ケース/48本 【一部地域送料無料対象外】 YTR ssyn",
         "サントリー こだわり酒場のレモンサワー 追い足しレモン 5％ 350ml×2ケース/48本"),
        ("【楽天1位】【送料無料】12/22 23:59迄 マスク 30枚", "マスク 30枚"),
        ("本日限りSALE 12/22 23:59迄 マスク 不織布 立体 20枚", "マスク 不織布 立体 20枚"),
        ("≪激アツ価格！24日10時まで≫ ロイヤルカナン 10kg", "ロイヤルカナン 10kg"),
        ("1/2サイズ 12/24本入 お茶", "1/2サイズ 12/24本入 お茶"),
    ]
    for _n, _e in _C20:
        if build.clean_name(_n) != _e:
            bad.append((_n, build.clean_name(_n), _e))
    # 2026-12-20 銘柄のページ（ドルチェグスト・ジレットなど11ジャンル）: (slug, 商品名, 数, 印の先頭)
    _B20 = [
        ("dolce-gusto-capsule", "ネスカフェ ドルチェグスト 専用カプセル カプチーノ 16P(8杯分)×3箱 (L1)", 48, "1杯に2個"),
        ("dolce-gusto-capsule", "ドルチェグスト 専用カプセル リッチブレンド 16個(16杯分)×3箱入", 48, "リッチ"),
        ("nespresso-capsule", "【公式】ネスプレッソ アルペジオ 5本セット（50カプセル） オリジナル（ORIGINAL）専用カプセル", 50, "ネスプレッソ公式"),
        ("brita-cartridge", "【並行輸入品】 ブリタ カートリッジ マクストラ プロ 6個入 交換用 BRITA 互換", 6, "並行輸入"),
        ("gillette-blades", "ジレット プログライド 替刃 8個 マニュアル 替え刃 5枚刃 Gillette 純正品", 8, "プログライド"),
        ("gillette-blades", "ジレット プログライド ホルダー 本体 1本 刃付き 5枚刃 替刃", None, ""),
        ("schick-blades", "シック 替刃 16個 シック ハイドロ5 替刃 5枚刃 ハイドロ5 カスタム プレミアム 極 シック ジャパン", 16, "ハイドロ5 カスタム"),
        ("schick-blades", "シック ハイドロ5 替刃 2ケース 8個 髭剃り カミソリ メンズ", 8, "ハイドロ5"),
        ("hana-celeb", "ネピア 鼻セレブ ティシュ 400枚(200組)×30箱(3箱×10パック)【ケース品】", 6000, ""),
        ("pampers", "P＆G (ケース販売)パンパースさらさらケア テープ / スーパ-ジャンボ S66枚(4-8kg)×4", 264, "テープ S"),
        ("pampers", "パンパース はじめての肌へのいちばんテープ ウルトラジャンボ M 6-11kg 56枚×3個 | 新生児 赤ちゃん", 168, "テープ M"),
        ("merries", "メリーズ ファーストプレミアム 新生児用3000gまで テープタイプ 40枚×6パック(1ケース)", 240, "テープ 新生児用 小さめ"),
        ("royal-canin-cat", "ロイヤルカナン　猫　インドア　7＋　3．5kg×2袋　お一人様2点限り　ジップ付", 7000, "シニア用"),
        ("royal-canin-cat", "ロイヤルカナン 食事療法食 猫用 ユリナリー S/O 2kg", None, ""),
        ("royal-canin-dog", "ロイヤルカナン　チワワ　成犬用　1．5kg　ジップ付", 1500, "チワワ"),
        ("savas", "ザバス ソイプロテイン100 ココア味( 900g×2袋セット)【ザバス(SAVAS)】", 1800, "ソイ"),
        ("savas", "ザバス ミルクプロテイン 200ml×24本 ドリンク", None, ""),
    ]
    for _s, _n, _q, _m in _B20:
        _r = build.rank([{"itemName": _n, "itemPrice": 5000, "itemCode": "t:1", "reviewCount": 999}], dict(build.CATEGORIES_BY_SLUG[_s], max_unit=None))
        if (round(_r[0]["count"]) if _r else None) != _q or (_r and not _r[0]["note"].startswith(_m)):
            bad.append((_s, _n, [(x["count"], x["note"]) for x in _r], _q, _m))
    CASES = CASES + [None] * (len(_T20) + len(_C20) + len(_B20))
    # 2026-12-21 キッチンペーパー: 「160シート」を読む・大手3社はレビュー3件から
    _K21 = [("【送料無料】カークランド ペーパータオル キッチンペーパー 24ロール 160シート コストコ", 50, 3840),
            ("日本製紙クレシア scottle fine 3倍巻きキッチンタオル 2ロール(150カット) 【日用消耗品】", 7, 300),
            ("ハロー キッチンタオル(100カット×4ロール)【ハロー】", 9, None)]
    for _n, _rv, _q in _K21:
        _r = build.rank([{"itemName": _n, "itemPrice": 600, "itemCode": "t:1", "reviewCount": _rv}], dict(build.CATEGORIES_BY_SLUG["kitchen-paper"], max_unit=None))
        if (round(_r[0]["count"]) if _r else None) != _q:
            bad.append(("kitchen-paper", _n, [x["count"] for x in _r], _q))
    CASES = CASES + [None] * len(_K21)
    # 2026-12-22 顔に貼る美容のシートマスクは不織布マスクに入れない
    _M22 = [("楽天1位★シートマスク 30枚 大容量 パック 個包装 VC200 ヒト幹細胞", None), ("不織布マスク 50枚入 ふつうサイズ", 50)]
    for _n, _q in _M22:
        _r = build.rank([{"itemName": _n, "itemPrice": 600, "itemCode": "t:1", "reviewCount": 999}], build.CATEGORIES_BY_SLUG["mask"])
        if (round(_r[0]["count"]) if _r else None) != _q:
            bad.append(("mask", _n, [x["count"] for x in _r], _q))
    CASES = CASES + [None] * (len(_M22) + 5)
    # 2026-12-22 検索に出す条件: 運営者が使っている2ページは3件から Bing だけ、ほかは5件から
    _I = [("cosrx-bha", 2, False, False), ("cosrx-bha", 4, True, False), ("cosrx-bha", 5, True, True), ("kiso-gg", 4, True, False),
          ("mask", 4, False, False), ("mask", 30, True, True), ("hana-celeb", 30, True, True), ("tissue", 30, True, False), ("manga-heroaca", 15, True, False)]
    for _s, _n, _b, _g in _I:
        _c = build.CATEGORIES_BY_SLUG[_s]
        _got = (build.indexable(_c, _n), build.indexable(_c, _n) and build.google_ok(_c, _n))
        if _got != (_b, _g):
            bad.append(("検索に出す条件", _s, _n, _got))
    CASES = CASES + [None] * len(_I)
    # 2026-12-23 宣伝の【】の中だけに「炭酸水」がある普通の水は入れない／「（詰替用）×3本」を読む／先頭の宣伝を消す
    _D23 = [("sparkling-water-500ml", "【New！炭酸水が1本49.5円！】国産 天然水 500ml 42本 水 送料無料 ナチュラルミネラルウォーター", None),
            ("sparkling-water-500ml", "【最安値挑戦中】炭酸水 500ml 送料無料 24本 強炭酸水", 24),
            ("dish-soap-refill", "ライオン　チャーミーグリーン　4L　業務用（詰替用）×3本／ケース", 12000),
            ("dish-soap-refill", "ライオン チャーミーグリーン 4L 業務用 大容量 詰め替え 詰替タイプ", 4000)]
    for _s, _n, _q in _D23:
        _r = build.rank([{"itemName": _n, "itemPrice": 2000, "itemCode": "t:1", "reviewCount": 999}], build.CATEGORIES_BY_SLUG[_s])
        if (round(_r[0]["count"]) if _r else None) != _q:
            bad.append((_s, _n, [x["count"] for x in _r], _q))
    _C23 = [("(1/1 09:59迄)コーヒー豆 粉 2kg", "コーヒー豆 粉 2kg"), ("15%OFFクーポン★モバイルバッテリー 軽量", "モバイルバッテリー 軽量"),
            ("枚数限定10％OFFクーポンあり【楽天オリジナル】炭酸水 500ml×48本", "炭酸水 500ml×48本")]
    for _n, _q in _C23:
        if build.clean_name(_n) != _q:
            bad.append(("clean_name", _n, build.clean_name(_n), _q))
    CASES = CASES + [None] * (len(_D23) + len(_C23))
    # 2026-12-24 先頭に続けて並ぶ宣伝を消す・商品名は残す／ペットの食器用は入れない／レビュー0件を「総合おすすめ」にしない
    _C24 = [("明日23:59迄P3倍★最大P12倍！最安値挑戦12,499円送料無料！メガ盛り3kg！ボイル 本ズワイガニ足", "メガ盛り3kg！ボイル 本ズワイガニ足"),
            ("12月19日20時〜エントリーしてポイント5倍★ネスレ ネスカフェ ドルチェグスト", "ネスレ ネスカフェ ドルチェグスト"),
            ("SS限定 最安で1780円 モバイルバッテリー 軽量", "モバイルバッテリー 軽量"),
            ("レビュー投稿で100円クーポン ネスプレッソ コーヒーカプセル 100個", "ネスプレッソ コーヒーカプセル 100個"),
            ("50％OFFクーポン おせち おせち料理 2027", "おせち おせち料理 2027"),
            ("P10倍★最大20倍！ 『新作 若狭』カニ・あわび", "『新作 若狭』カニ・あわび"),
            ("レビューキャンペーン目玉品◎激安2箱セット◎2箱合計10.52キロ", "激安2箱セット◎2箱合計10.52キロ"),
            ("P&G アリエールジェルボール4D微香 83個", "P&G アリエールジェルボール4D微香 83個"),
            ("トイレットペーパー ダブル 2倍巻き 12ロール", "トイレットペーパー ダブル 2倍巻き 12ロール")]
    for _n, _q in _C24:
        if build.clean_name(_n) != _q:
            bad.append(("clean_name", _n, build.clean_name(_n), _q))
    if build.rank([{"itemName": "わんにゃん食器の洗剤 詰替え用 1L", "itemPrice": 2000, "itemCode": "t:1", "reviewCount": 999}], build.CATEGORIES_BY_SLUG["dish-soap-refill"]):
        bad.append(("dish-soap-refill", "ペットの食器用が入った", None))
    _pr = [{"rating": 0, "reviews": 0, "unit_price": 49, "count": 30, "free_ship": False, "score": 90},
           {"rating": 4.0, "reviews": 15, "unit_price": 60, "count": 90, "free_ship": True, "score": 80}]
    if any("総合" in lb and r["reviews"] < 10 for lb, r in build.pick_rows(_pr, None)):
        bad.append(("pick_rows", "レビュー0件が総合おすすめ", None))
    CASES = CASES + [None] * (len(_C24) + 2)
    # 動いていない値段を「買い時」「最安値」と言わない。下がった時は言う。7日未満は出さない
    _h = lambda vs: [(f"2026-12-{i + 1:02d}", v) for i, v in enumerate(vs)]
    for _vs, _buy, _same in [([50.0] * 9, False, True), ([50.0] * 8 + [40.0], True, False), ([40.0] + [50.0] * 8, False, False), ([50.0] * 6, False, False)]:
        _v, _t = build.buy_verdict(_h(_vs), "個"), build.trend_html(_h(_vs), "個")
        if ("買い時" in _v, "変わっていません" in _v, "最安値" in _t, "変わっていません" in _t) != (_buy, _same, _buy, _same):
            bad.append(("buy_verdict", _vs, _v))
    CASES = CASES + [None] * 4
    # 2026-12-25 先頭の宣伝の追加分・商品名は残す／漫画に小説を入れない／ちゅ〜るの代替品を入れない／レビュー0件は★0.00と出さない
    _C25 = [("【12/25 限定★抽選で最大100％Pバック】ザバス ソイプロテイン100", "ザバス ソイプロテイン100"),
            ("12/25 限定★抽選で最大100％Pバック ザバス ソイプロテイン100", "ザバス ソイプロテイン100"),
            ("■生活応援キャンペーン実施中■ロイヤルカナン FHN センシブル", "ロイヤルカナン FHN センシブル"),
            ("特売SALE★7999円送料無料！ 特大3L 生ずわいがに", "特大3L 生ずわいがに"),
            ("12/31まで在庫限り！実質12,967円~｜超特大10Lタラバ2.2kg", "超特大10Lタラバ2.2kg"),
            ("「楽天2026上半期ランキング受賞」楽天1位！モバイルバッテリー 半固体", "モバイルバッテリー 半固体"),
            ("楽天ランキング受賞 米30kg 送料無料", "米30kg 送料無料"),
            ("101円OFF sale セール 値引 割引 限定 特別 お得 新米 米 白米 10kg", "新米 米 白米 10kg"),
            ("おしりナップ やわらか厚手仕上げ 限定デザイン", "おしりナップ やわらか厚手仕上げ 限定デザイン"),
            ("トイレットペーパー 5倍巻き 芯なし シングル", "トイレットペーパー 5倍巻き 芯なし シングル")]
    for _n, _q in _C25:
        if build.clean_name(_n) != _q:
            bad.append(("clean_name", _n, build.clean_name(_n), _q))
    for _s, _n, _in in [("manga-kusuriya", "薬屋のひとりごと ライトノベル版（1〜16巻 全巻セット）ヒーロー文庫", False),
                        ("manga-kusuriya", "薬屋のひとりごと コミック 1-17巻 全巻セット スクウェア・エニックス", True),
                        ("cat-churu", "ねこぴゅーれ 無添加ピュア 13g×4本 猫用おやつ チャオちゅ〜る代替に", False),
                        ("cat-churu", "チャオ ちゅ〜る まぐろバラエティ 14g×40本入 猫用おやつ", True)]:
        if bool(build.rank([{"itemName": _n, "itemPrice": 1543 if "churu" in _s else 9000, "itemCode": "t:1", "reviewCount": 999}], build.CATEGORIES_BY_SLUG[_s])) != _in:
            bad.append((_s, _n, not _in, _in))
    if build.stars({"rating": 0, "reviews": 0}) != "レビューなし" or build.stars({"rating": 4.5, "reviews": 1200}) != "★4.50（1,200件）":
        bad.append(("stars", "レビュー0件の表示", None))
    CASES = CASES + [None] * (len(_C25) + 5)
    # 2026-12-26 年末の宣伝（カニ2位「年内発送 間に合う！最安値挑戦…」など）。商品名は残す
    _C26 = [("本日23:59迄P5倍！年内発送 間に合う！最安値挑戦12,499円送料無料！メガ盛り3kg！ボイル 本ズワイガニ足", "メガ盛り3kg！ボイル 本ズワイガニ足"),
            ("年内配送まだ間に合う！値上げ前に！ 【クーポンあり】 カニ かに 600g", "カニ かに 600g"),
            ("年内配送まだ間に合う！＼無料クーポン有／5,900円OFFクーポンで11,800円～【刺身OK】元祖カット済生本ずわい蟹", "元祖カット済生本ずわい蟹"),
            ("年内お届け可 【お値引きクーポン配布中】 1kg 2kg 大型ボイルタラバガニ", "1kg 2kg 大型ボイルタラバガニ"),
            ("【年内配送間に合う！】 完売間近 おせち 2027 一人用", "おせち 2027 一人用"),
            ("【ふるさと納税】高評価★4.74 総合1位 いくら 醤油漬け 250g", "いくら 醤油漬け 250g"),
            ("【ふるさと納税】 年内配送 12月20日まで受付 ホタテ貝柱 2kg", "ホタテ貝柱 2kg"),
            ("数量限定目玉品◎最新 日本製 2袋セット", "最新 日本製 2袋セット"),
            ("数量限定 キレイキレイ 薬用 泡ハンドソープ", "数量限定 キレイキレイ 薬用 泡ハンドソープ")]
    for _n, _q in _C26:
        if build.clean_name(_n) != _q:
            bad.append(("clean_name", _n, build.clean_name(_n), _q))
    CASES = CASES + [None] * len(_C26)
    # 報酬リンクが取れない時（楽天のリンク作成機能の停止）を見分ける。1件だけの欠けでは止めない
    _ok, _ng = {"affiliateUrl": "https://hb.afl.rakuten.co.jp/hgc/x"}, {"affiliateUrl": "", "itemUrl": "https://item.rakuten.co.jp/a/b/"}
    for _it, _q in [([_ok] * 30, False), ([_ng] * 30, True), ([{"itemUrl": "x"}] * 3, True), ([_ok] * 29 + [_ng], False), ([], False),
                    ([{"affiliateUrl": "https://item.rakuten.co.jp/a/b/"}] * 30, True)]:
        if build.links_down(_it) != _q:
            bad.append(("links_down", len(_it), _q))
    CASES = CASES + [None] * 6
    # 2026-12-26 Googleに見せるページを日付で絞る（1/5から。冬の備えだけ3/1から）。ページ自体は消さない
    import tempfile
    from pathlib import Path
    _G = [("osechi", "2027-01-04", True), ("osechi", "2027-01-05", False), ("furusato-rice", "2027-01-05", True), ("furusato-ikura", "2027-01-05", False),
          ("cat-litter", "2027-01-05", True), ("furusato-water-2l", "2027-01-05", True), ("soy-sauce", "2027-01-04", True), ("soy-sauce", "2027-01-05", False), ("kairo", "2027-06-01", True)]
    for _s, _d, _q in _G:
        if bool(build.google_ok(build.CATEGORIES_BY_SLUG[_s], 30, _d)) != _q:
            bad.append(("google_ok", _s, _d, _q))
    with tempfile.TemporaryDirectory() as _td:
        _td = Path(_td)
        for _s in ("sim", "tokushu-winter", "calc"):
            (_td / f"{_s}.html").write_text("<html><head><link rel=canonical href='x'></head><body></body></html>", encoding="utf-8")
        for _d, _q in [("2027-01-04", []), ("2027-01-05", ["sim"]), ("2027-01-06", ["sim"]), ("2027-03-01", ["sim", "tokushu-winter"])]:
            build.mark_google_trimmed(_td, _d)
            _got = sorted(p.stem for p in _td.glob("*.html") if p.read_text(encoding="utf-8").count("noindex") == 1)
            if _got != _q:
                bad.append(("mark_google_trimmed", _d, _got, _q))
    _known = set(build.CATEGORIES_BY_SLUG) | {f["slug"] for f in build.FEATURES + build.HUBS + build.MONTHLY} | {"sim"}
    bad += [("GOOGLE_TRIM", s, "知らないページ名", None) for s in build.GOOGLE_TRIM if s not in _known]
    CASES = CASES + [None] * (len(_G) + 4 + len(build.GOOGLE_TRIM))
    # 2026-12-27 漫画: 送料別の中古を「新品・中古の表記なし」と出さない／同じ冊数のセットを「大容量」と比べない
    _mk = lambda note, up, free, n=14: {"name": "五等分の花嫁 全巻", "note": note, "unit_price": up, "free_ship": free, "count": n, "price": int(up * n),
                                        "rating": 0, "reviews": 0, "url": "u", "img": "i", "shop": "s"}
    _mc = build.CATEGORIES_BY_SLUG["manga-gotoubun"]
    _mr = [_mk("全14巻・中古", 72, False), _mk("1〜14巻・中古", 82, True), _mk("1〜14巻・新品", 596, False)]
    _nr = [_mk("全14巻", 60, False)] + _mr
    _L = [("中古", [x for x, _ in build.pick_rows(_mr, _mc)][-1], "表示価格がいちばん安い中古（送料別）"),
          ("表記なし", [x for x, _ in build.pick_rows(_nr, _mc)][-1], "新品・中古の表記なしで最安（送料別）"),
          ("漫画の大容量", any("大容量" in x or "まとめ買い" in x for x in build.data_insights(_mc, _mr * 3, [])), False),
          ("量が同じ", build.bulk_comparable({}, [_mk("", 100, True, n) for n in (100, 100, 100, 105)]), False),
          ("量が違う", build.bulk_comparable({}, [_mk("", 100, True, n) for n in (50, 100, 200, 400)]), True),
          ("本日P2倍", build.clean_name("本日P2倍！年内発送 間に合う！最安値挑戦12,499円送料無料！メガ盛り3kg！ボイル 本ズワイ"), "メガ盛り3kg！ボイル 本ズワイ")]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-28 漫画の「全巻の値段」: 途中までのセット・別の本を足したセットの値段を使わない／先頭の宣伝を消す
    _bl = build.CATEGORIES_BY_SLUG["manga-bluelock"]
    _br = [_mk("1〜40巻・中古", 400, True, 40), _mk("1〜41巻", 531, True, 41), _mk("1〜41巻・新品", 580, True, 41),
           _mk("1〜41巻・新品", 570, False, 41), _mk("42冊・新品", 300, True, 42)]
    _sb, _sg = build.set_price(_bl, _br), build.set_price(_mc, _mr)
    _bq = build.faq_items(_bl, _br, "2026-12-28 05:48")[0]
    _L = [("全巻の値段 途中まで", (_sb[0], _sb[2]["price"], _sb[3]), ("1〜41巻", 580 * 41, None)),
          ("全巻の値段 完結", (_sg[0], _sg[2]["price"], _sg[3]["price"]), ("全14巻", 596 * 14, 82 * 14)),
          ("全巻の値段 対象外", build.set_price(build.CATEGORIES_BY_SLUG["manga-frieren"], _mr), None),
          ("全巻の値段 かぐや様", build.set_price(build.CATEGORIES_BY_SLUG["manga-kaguya"], [_mk("1〜28巻・新品", 777, True, 28), _mk("全28巻・中古", 106, True, 28), _mk("1〜20巻・中古", 50, True, 20)])[1:2], (28,)),
          ("全巻の値段 質問", ("いくら" in _bq[0], "中古で41巻までそろったセットは" in _bq[1]), (True, True))]
    _L += [("宣伝", build.clean_name(a), b) for a, b in [
        ("12/31までの寄附でスピード配送 高評価★4.74 総合1位 いくら 醤油漬け 250g", "いくら 醤油漬け 250g"),
        ("最短翌日配送 訳あり 北海道 ほたて 貝柱 1kg", "訳あり 北海道 ほたて 貝柱 1kg"),
        ("P最大10倍！年内発送 『新作 若狭』カニ・あわび", "『新作 若狭』カニ・あわび"),
        ("ランキング1位獲得! _クラリスボックスティッシュ", "クラリスボックスティッシュ"),
        ("1週間以内発送 ハイキュー！！ 1-45巻", "ハイキュー！！ 1-45巻"),
        ("*当店1番人気* ティッシュ 箱なし", "ティッシュ 箱なし")]]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-28 計算ツールの「相場と比べる」: 寄付額・漫画・5件未満・季節外れを入れない／単位の読み取り
    _sv = lambda n: {"count": n, "med": 100.0, "unit_price": 50.0, "url": "https://x/?a=1&b=2", "top10": [{"u": "https://x/?a=1&b=2", "fs": True}]}
    _sm = {s: _sv(4 if s == "osechi" else 10) for s in build.CATEGORIES_BY_SLUG}
    _ml = lambda d: {i[0]: i for _, it in build.market_list(build.GROUPS, build.CATEGORIES_BY_SLUG, _sm, build.short, build.per_text_of,
                                                          lambda c: build.off_season(c, d)) for i in it}
    _m1, _m2 = _ml("2026-12-28 05:00"), _ml("2027-01-05 05:00")
    _want = [c["slug"] for c in build.CATEGORIES if not c.get("manga") and not c.get("furusato") and c["slug"] != "osechi"]
    _cp = build.render_calc("https://x/", build.GROUPS, build.CATEGORIES_BY_SLUG, build.short, build.per_text_of,
                            build.market_list(build.GROUPS, build.CATEGORIES_BY_SLUG, _sm, build.short, build.per_text_of), "2026-12-28 05:00")
    _L = [("相場の一覧", sorted(_m1), sorted(_want)), ("カニは1/5から外す", ("kani" in _m1, "kani" in _m2), (True, False)),
          ("相場の単位", [_m1[s][2:5] for s in ("mask", "coffee-beans", "mobile-battery", "bath-salt", "cat-litter")],
           [["枚", "1枚", 1], ["g", "100g", 100], ["mAh", "1000mAh", 1000], ["回", "1回分", 1], ["L", "1L", 1]]),
          ("計算ツールの置き換え残し", "@@" in _cp, False), ("計算ツールのPR表記", "PR：楽天アフィリエイト" in _cp, True)]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-28 本人了承: おせちの冒頭は1/1から「注文は終わり・今年の相場」。12月・10月以降・ほかのジャンルは変えない
    _os, _ka = build.CATEGORIES_BY_SLUG["osechi"], build.CATEGORIES_BY_SLUG["kani"]
    _row = {"name": "おせち 三段重 4人前", "price": 20000, "count": 4, "unit_price": 5000.0, "eff_unit": 4950.0, "free_ship": True, "url": "https://x/", "item_url": "https://x/",
            "img": "", "note": "", "others": 0, "point": 1, "rate": 4.0, "rating": 4.5, "reviews": 50, "score": 50, "shop": "店", "code": "a:1", "biz": False, "vx": None}
    _pg = lambda c, d, rows: build.render(c, rows, d, [])
    _new, _old = "<h2>2027年分の注文は終わり・今年の相場</h2>", "はこれが安い</h2>"
    _L = [("おせち見出し " + d, (_new in _pg(_os, d + " 05:00", [_row] * n), _old in _pg(_os, d + " 05:00", [_row] * n)), w)
          for d, n, w in (("2026-12-31", 3, (False, True)), ("2027-01-01", 3, (True, False)), ("2027-01-01", 0, (True, False)), ("2027-09-30", 3, (True, False)),
                          ("2027-10-01", 3, (False, True)))]
    _L += [("カニは変えない", _old in _pg(_ka, "2027-01-06 05:00", [dict(_row, name="ズワイガニ 1kg")] * 3), True),
           ("記録の無い年は数字を出さない", "真ん中の値段" in build.osechi_closed(_os, "2028-01-02 05:00"), False)]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-28 コーヒーの福袋の比較: 条件（送料無料・1〜2kg・カフェインレス以外）をそろえ、5件未満は出さない
    _co = build.CATEGORIES_BY_SLUG["coffee-beans"]
    _cr = lambda n, u, **k: dict(_row, name=n, unit_price=float(u), count=1000, price=u * 10, **k) if "count" not in k else dict(_row, name=n, unit_price=float(u), price=u * 10, **k)
    def _fk(f, o, extra=()):
        build.FUKU_ROWS["coffee-beans"] = [_cr("珈琲福袋 1kg", u) for u in f] + [_cr("コーヒー豆 1kg", u) for u in o] + list(extra)
        return build.fuku_section(_co)
    _o5 = [300, 340, 360, 380, 400]
    _x = [_cr("福袋 送料別", 100, free_ship=False), _cr("カフェインレス 福袋", 100), _cr("福袋 4kg", 224, count=4000)]
    _L = [("福袋ほぼ同じ", "ほぼ同じ" in _fk([350, 360, 370, 380, 390], _o5), True), ("福袋が高い", "福袋のほうが25%高め" in _fk([450] * 5, _o5), True),
          ("福袋が安い", "福袋のほうが17%安め" in _fk([300] * 5, _o5), True), ("福袋4件は出さない", _fk([300] * 4, _o5), ""), ("ほか4件は出さない", _fk([300] * 5, _o5[:4], _x), ""),
          ("条件外は数えない", ("5件" in _fk([360] * 5, _o5, _x), "6件" in _fk([360] * 5, _o5, _x), "100gあたり224円" in _fk([360] * 5, _o5, _x)), (True, False, True)),
          ("ほかのジャンルには出さない", build.fuku_section(_ka), "")]
    build.FUKU_ROWS.clear()
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-29 「小箱」入りの業務用アタックは粉末（説明文に計量スプーン20g）。液体の1位に出ていた
    _r29 = build.rank([{"itemName": n, "itemPrice": p, "itemUrl": u, "reviewCount": 50, "reviewAverage": 4.5, "postageFlag": 1, "shopName": u, "itemCode": u} for n, p, u in [
        ("花王 アタック 業務用 2.5kg×6小箱／ケース 花王プロシリーズ【衣料用洗剤/詰替】", 7909, "a"),
        ("花王 アタック 消臭ストロングジェル 4kg×4本 業務用 衣料用洗剤 詰め替え", 8525, "b")]], build.CATEGORIES_BY_SLUG["liquid-laundry-refill"])
    from calc_page import now_table
    _nt = now_table(build.market_list(build.GROUPS, build.CATEGORIES_BY_SLUG, _sm, build.short, build.per_text_of), "2026-12-29 06:00")
    _L = [("粉末の小箱", [r["price"] for r in _r29], [8525]), ("相場の表", (_nt.count("<tr><td>"), "2026/12/29時点" in _nt, "送料別）" in _nt), (14, True, False)),
          ("相場が無ければ表を出さない", now_table((), ""), "")]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-30 本人了承: ふるさと納税の「今年の控除は12/31まで」は1/1から年明け用に替え、10/1に戻る。ワンストップの案内は1/10まで→締め切り後→3/16から出さない
    import features as _ft
    _fc = [c for c in build.CATEGORIES if c.get("furusato")]
    _tf = next(f for f in build.FEATURES if f["slug"] == "tokushu-furusato")
    _fs = {c["slug"]: {"count": 10, "med": 1.0, "unit_price": 1.0, "top3": [{"i": "", "u": "https://x/", "n": "品", "up": 1.0, "p": 10000}] * 3} for c in build.CATEGORIES}
    _ff = lambda f, d: _ft.render_feature(f, _fs, build.CATEGORIES_BY_SLUG, "https://x/", d + " 05:00", build.short, build.per_text_of)
    _all = lambda d: [_pg(c, d + " 05:00", [_row] * 3) for c in _fc] + [re.sub("<span class='evp'.*?</span>", "", _ff(_tf, d))]  # 締切の帯は実際の今日の日付で出る・消えるので除く
    _old30 = ("今年の控除", "今年の分になります", "年末の注意点")
    _L = [("ふるさと納税のページ数", len(_fc), 14)]
    for d, new, before, after in (("2026-12-31", False, False, False), ("2027-01-01", True, True, False), ("2027-01-10", True, True, False), ("2027-01-11", True, False, True),
                                  ("2027-03-15", True, False, True), ("2027-03-16", True, False, False), ("2027-09-30", True, False, False), ("2027-10-01", False, False, False)):
        ps = _all(d)
        _L += [("年明け用 " + d, [x for x in range(len(ps)) if ("2027年12月31日" in ps[x], any(o in ps[x] for o in _old30)) != (new, not new)], []),
               ("ワンストップ " + d, [x for x in range(len(ps)) if ("2026年分でワンストップ" in ps[x], "1月10日で締め切られました" in ps[x]) != (before, after)], [])]
    _of = next(f for f in build.FEATURES if f["slug"] == "tokushu-winter")
    _L += [("ほかの特集は変えない", _ft.by_season(_of, "2027-01-01 05:00") is _of, True),
           ("ほかの特集の一覧に自分を出さない", "href='tokushu-furusato.html'" in _ff(_tf, "2027-01-01"), False),
           ("ふつうのジャンルに出さない", "何年分の控除" in _pg(_ka, "2027-01-01 05:00", [_row] * 3), False)]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    _p = lambda *v: [[f"2026-12-{20 + i}", x] for i, x in enumerate(v)]
    _L = [("値下がり " + k, build.drop_from(a, b, n), w) for k, a, b, n, w in [
        ("ふつう", _p(600, 600, 600), 530, "マスク 50枚", 600), ("1日だけの高値", _p(33216), 15926, "コミック", 0),
        ("途中だけ高い", _p(500, 900, 900), 530, "マスク", 0), ("中古", _p(900, 900, 900), 500, "【中古コミック】ブルーロック", 0), ("同じ値段", _p(5, 5, 5), 5, "x", 0)]]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-30 「12/30限定P3倍 …2ケース/48本」の / と / の間が消えて「12 48本」になっていた
    _L = [("日付限定P倍", build.clean_name(a, 200), w) for a, w in [
        ("12/30限定P3倍 【最強配送】【送料無料】サッポロ 超・濃いめのレモンサワー 350ml×2ケース/48本 syn", "サッポロ 超・濃いめのレモンサワー 350ml×2ケース/48本"),
        ("1/5限定ポイント5倍 【送料無料】サントリー 新 金麦 350ml×2ケース/48本 新発売", "サントリー 新 金麦 350ml×2ケース/48本 新発売"),
        ("12/25 限定★ミルク 3kg", "ミルク 3kg")]]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-30 スラムダンクの版ごとの総額
    _r = lambda n, note, pr, fs: {"count": n, "note": note, "price": pr, "free_ship": fs, "unit_price": pr / n, "url": "u", "name": "x"}
    _rs = [_r(31, "1〜31巻・新品", 13299, True), _r(31, "全31巻・中古", 6000, False), _r(31, "1〜31巻・中古", 6350, True), _r(24, "全24巻・中古", 13000, True),
           _r(24, "1〜24巻・新品", 24624, True), _r(20, "全20巻・新品", 13255, True), _r(34, "34冊・新品", 100, True), _r(24, "24冊・新品", 100, True)]
    _sd = build.CATEGORIES_BY_SLUG["manga-slamdunk"]
    _L = [("版ごとの総額", [(a, n, x and x["price"], y and y["price"]) for a, n, x, y in build.edition_prices(_sd, _rs)],
           [("通常版", 31, 13299, 6350), ("完全版", 24, 24624, 13000), ("新装再編版", 20, 13255, None)]),
          ("版が1つだけなら出さない", build.edition_table(_sd, _rs[:3]), ""),
          ("ほかの作品に出さない", build.edition_table(build.CATEGORIES_BY_SLUG["manga-naruto"], _rs), ""),
          ("無い版の表示", "今日は無し" in build.edition_table(_sd, _rs), True)]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-31 ドラゴンボールの版（送料別でも送料込みの目安で安ければ出す）と、先頭のクーポン・評価の宣伝
    _db = build.CATEGORIES_BY_SLUG["manga-dragonball"]
    _rs = [_r(42, "1〜42巻・新品", 20328, True), _r(42, "全42巻・中古", 6819, True), _r(34, "1〜34巻・新品", 36652, True), _r(34, "全34巻・中古", 17900, False), _r(34, "全34巻・中古", 24980, True)]
    _L = [("版ごとの総額2", [(n, x["price"], y["price"]) for a, n, x, y in build.edition_prices(_db, _rs)], [(42, 20328, 6819), (34, 36652, 17900)])]
    _L += [("先頭の宣伝", build.clean_name(a, 200), w) for a, w in [
        ("最大1,000円OFFクーポン配布中 ライオン ソフラン 4L", "ライオン ソフラン 4L"), ("4.84の高評価★ サイズ 不揃い 北海道産 ほたて", "サイズ 不揃い 北海道産 ほたて"),
        ("年末年始大感謝クーポンで最安2280円「楽天2026上半期ランキング受賞」楽天1位！モバイルバッテリー 10000mAh", "モバイルバッテリー 10000mAh")]]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2026-12-31 楽天の初売り（tokushu-supersale を 12/31〜1/15 だけ初売り版に）
    import features, newyear
    _ss = next(f for f in features.FEATURES if f["slug"] == "tokushu-supersale")
    _wt = next(f for f in features.FEATURES if f["slug"] == "tokushu-winter")
    _by, _sm = build.CATEGORIES_BY_SLUG, {}
    _ps = [["2026-12-27", 700], ["2026-12-28", 1000], ["2026-12-30", 950], ["2027-01-01", 1200]]
    def _rw(code, price):
        return {"code": code, "name": "洗剤", "url": "u", "img": "i", "price": price, "unit_price": 10.0, "free_ship": True}
    _dr = newyear.Drops()
    for _c, _p, _h, _n in [("a", 900, _ps, "洗剤A"), ("b", 903, _ps, "洗剤B"), ("a", 800, _ps, "二重"), ("c", 500, _ps, "中身の入れ替え"), ("d", 100, _ps[:2], "記録1日"), ("e", 1200, _ps, "値上がり")]:
        _dr.add("toilet-paper-double", _rw(_c, _p), _h, _n)
    def _pg(day, d=None):
        return features.render_feature(_ss, _sm, _by, "https://x/", day + " 06:00", build.short, build.per_text_of, d)
    _p31, _p1, _p2, _p4, _p16 = _pg("2026-12-31"), _pg("2027-01-01", _dr), _pg("2027-01-02", _dr), _pg("2027-01-04", _dr), _pg("2027-01-16")
    # 特集の並びは実際の時計も見るので、12/31の朝に固定して確かめる（2027-01-01 年明けに必ず失敗するようになったため）
    import datetime as _dt
    _real = _dt.datetime
    class _At1231(_real):
        @classmethod
        def now(cls, tz=None):
            return _real(2026, 12, 31, 6, 0, tzinfo=_dt.timezone(_dt.timedelta(hours=9)))
    _dt.datetime = _At1231
    try:
        _top31 = [f["slug"] for f in features.active(12, "2026-12-31")]
    finally:
        _dt.datetime = _real
    _L = [("年末の値段（12/28〜31の最安）", newyear.base_price(_ps, "洗剤"), 950), ("年末の値段・中古", newyear.base_price(_ps, "全巻 中古"), 0),
          ("比べた数と値下がり", (_dr.n, [r["name"] for r in _dr.rows]), (3, ["洗剤A"])),
          ("12/30はもとの特集", newyear.live(_ss, "2026-12-30") is _ss, True), ("ほかの特集はそのまま", newyear.live(_wt, "2027-01-02") is _wt, True),
          ("12/31は予告", "1/1の朝の更新から" in _p31 and "id=points" in _p31 and "初売り2027" in _p31, True),
          ("1/1の文", "1/1の更新では、値段を比べられた3商品のうち、5%以上安くなったのは<b>1商品（33.3%）" in _p1 and "ワンダフルデー" in _p1 and "年末 950円・5%安い" in _p1, True),
          ("1/2はワンダフルデーなし", "ワンダフルデー" in _p2, False), ("1/2はポイントの表あり", "id=points" in _p2, True),
          ("1/4はポイントの表なし", "id=points" in _p4 or "1月3日までは" in _p4 or "合計10,000円以上買う場合" in _p4, False), ("1/4も値下がりあり", "洗剤A" in _p4, True),
          ("1/16は元に戻る", "id=down" in _p16 or "初売り2027" in _p16, False), ("1/16のQ&A", "楽天の初売りはいつ？" in _p16 and "（終了）" in _p16, True),
          ("ポイントの目安", [x in newyear.points_html("2027-01-01") for x in ("約45ポイント", "約182ポイント", "約1,091ポイント", "約2,455ポイント")], [True] * 4),
          ("12/31のトップはふるさとが先", _top31.index("tokushu-furusato") < _top31.index("tokushu-supersale"), True)]
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # 2027-01-01 時刻なしの日付宣伝・値下がり欄の割高品・西京漬け・ハイキューの全巻総額と送料の書き方
    _L = [("日付宣伝2", build.clean_name(a, 200), w) for a, w in [
        ("1/1〜1/3までP3倍 【送料無料】 サッポロ 麦とホップ 350ml×2ケース/48本 ビール ssyn", "サッポロ 麦とホップ 350ml×2ケース/48本 ビール"),
        ("1/1〜1/3までP5倍 【送料無料】サントリー 新 金麦 350ml×2ケース/48本 新発売", "サントリー 新 金麦 350ml×2ケース/48本 新発売"),
        ("1日から＼新春セール★P5倍／ 【最強配送】サッポロ 超 濃いめのレモンサワー 350ml×2ケース/48本", "サッポロ 超 濃いめのレモンサワー 350ml×2ケース/48本"),
        ("店内全品10%OFFクーポンあり 炭酸水 500ml×48本", "炭酸水 500ml×48本"), ("1日1本 青汁 30本", "1日1本 青汁 30本")]]
    _u = [{"unit_price": x} for x in (29, 40, 41, 45, 188)]
    _L += [("割高品", [build.pricey(x, _u) for x in _u], [False] * 4 + [True]), ("西京漬け", "西京" in build.CATEGORIES_BY_SLUG["furusato-hotate"]["ng"], True)]
    _hk = build.CATEGORIES_BY_SLUG["manga-haikyu"]
    _rs = [dict(_r(45, "全45巻・中古", 24900, False)), _r(45, "1〜45巻・新品", 25828, True), _r(45, "1〜45巻・中古", 27500, True)]
    _fq = dict(build.faq_items(_hk, _rs, "2027-01-01 06:00"))
    _L += [("ハイキュー総額", "新品が25,828円（送料無料）、中古が27,500円（送料無料）" in _fq.get("ハイキュー!!の漫画を全巻そろえると値段はいくら？", ""), True),
           ("送料の書き方", "553円（送料別）、新品の最安が574円（送料無料）です。送料別のセットは" in _fq["新品と中古、どちらが安い？"], True)]
    # 2027-01-02 骨取りさば・骨取り鮭: 量を選ぶ商品は「いちばん少ない量＝最低価格」。値段は 1/2 の楽天の商品ページと照合
    _fw = lambda n, p, mx: build.fish_weight(n, p, mx)[::2]
    _L += [("1kg・2kg", _fw("〈有塩〉 骨取りさば 北欧産 訳あり（選べる1kg・2kg）｜骨なし", 6980, 9980), (1000, 9980)),
           ("味でも値段が違う", _fw("無塩 骨取りさば1kg/2kg 脂の乗りが違います！", 3240, 17800), (1000, None)),
           ("1.5〜2.5kg", _fw("骨取りトロサバ山盛り1.5～2.5kg 切身", 8560, 12360), (1500, None)),
           ("800g〜3kg", _fw("骨取り 銀鮭 無塩 無添加 800g~3kg 藻塩付", 3990, 11780), (800, None)),
           ("600g×2袋/3袋", _fw("骨取り鯖 無塩 北欧産 600g×2袋/3袋 さば [1.2kg] [1.8kg]", 5980, 7980), (1200, None)),
           ("15切と15切x2", _fw("銀鮭 骨取り 切身 600g(15切) 1.2kg(15切x2) 薄塩", 3180, 4980), (600, None)),
           ("名前は1kgだけで値段に幅", _fw("お試し送料無料2,490円～ 骨取りサバ切身 1kg 無塩or有塩が選べる", 2490, 5490), (None, None)),
           ("合計2kg", _fw("国産 さば 1kg×2 合計2kg 骨取り", 4580, 4580), (2000, None)),
           ("40g 20切 800g", _fw("無塩 さば 鯖 切り身 40g 20切 800g 骨取り", 3199, 3199), (800, None)),
           ("30g×20切", _fw("無塩 骨取り 銀鮭 切身（30g×20切） 鮭", 3299, 3299), (600, None)),
           ("1切の重さは読まない", _fw("骨取り 鯖 さば フィレ 1Kg(1切約70g～140g) 冷凍", 4998, 4998), (1000, None)),
           ("重さなし", _fw("骨取り さば 切身（選べる36切・72切・100切）", 2590, 5980), (None, None))]
    _L += [("頭の宣伝", build.clean_name("最大30%OFF【3日間だけの】新春初売り！\\\\レビュー4.86// 大人気 大好評　 1kg 8~9切 さば"), "大人気 大好評 1kg 8~9切 さば"),
           ("初売りが後ろにある名前は変えない", build.clean_name("骨取り鮭 1kg 新春初売り"), "骨取り鮭 1kg 新春初売り")]
    # 2027-01-02 クーポンを使ったあとの値段（お店が商品名に書いている物だけ。条件つき・期限切れは計算しない）
    import coupon
    for _t, _p, _q in [("＼クーポンで49%OFF★4,960円⇒2,530円／さば", 4960, 2530), ("【300枚限定！39％OFFクーポン！】鮭フレーク", 1740, None), ("【1月1日0時～★半額クーポンで2,499円★】さば", 4998, 2499),
                       ("超得 1,599円！クーポン300円OFF！鮭", 1899, 1599), ("【1日〜3日まで 50％OFFクーポン】鮭", 6960, 3480), ("【年末年始限定】クーポン利用で9,720円→4,400円！", 9720, 4400),
                       ("【期間限定クーポンで50％OFF＆2個で55％OFF！】", 5798, None), ("＼30%OFFクーポンで1,876円！／", 2680, 1876), ("＼30%OFFクーポンで1,876円！／", 2980, None), ("【7がつく日7％OFFクーポン利用で￥6980円→￥6492円】", 6980, None), ("15%OFFクーポン★モバイルバッテリー", 1950, None), ("【5%OFFクーポン／1月4日まで】米", 5880, 5586), ("クーポンで6280円 鮭", 9980, None), ("【★50%OFFクーポン 12/30 0:00-1/5 23:59】", 3000, 1500),
                       ("／2個で500円OFFクーポン有！ 骨取りさば", 3180, None), ("よりどり2個で55%OFFクーポンあり！", 4980, None), ("【最大50％オフクーポン★決算セール】", 2000, None),
                       ("【レビューで300円OFFクーポン】猫砂", 2000, None), ("＼12/30限定 クーポンで50%OFF／", 2000, None), ("【クーポンで45％OFF】＼1/10 20:00〜スタート／", 2000, None),
                       ("【先着限定クーポンで最安93円】マスク", 500, None), ("300円OFFクーポンあり 洗剤", 2000, None), ("★クーポンで8960円〜送料無料", 12000, None),
                       ("【3箱で1箱無料！5,790円OFFクーポンあり】", 17190, None), ("洗剤 大容量", 2000, None)]:
        _g = coupon.after(_t, _p, "2027-01-02")
        _L.append(("クーポン " + _t[:24], _g and _g[0], _q))
    _cp = coupon.Coupons()
    for _i, (_n, _u) in enumerate([("クーポンで50%OFF 500円 洗剤A", 40.0), ("クーポンで5%OFF 950円 洗剤B", 40.0), ("2個で50%OFFクーポン 洗剤C", 40.0), ("洗剤D", 10.0)]):
        _cp.add("tissue", {"name": _n, "code": f"c{_i}", "price": 1000, "unit_price": _u, "url": "u", "img": "i", "free_ship": True}, "2027-01-02", _n, 30.0, 25.0)
    _L += [("クーポンの集計", (_cp.n, _cp.ok, len(_cp.rows), _cp.rows[0]["new"], _cp.rows[0]["up"], _cp.rows[0]["best"]), (3, 2, 1, 500, 20.0, True))]
    # 2027-01-02 銘柄どうし・純正と互換の比較
    _sv, build.PEER = build.PEER, {"merries": {"vmin": {"テープ S": 25.0, "テープ M": 30.0, "パンツ M": 30.0, "パンツ L": 40.0, "パンツ S": 20.0}}}
    _pc = build.CATEGORIES_BY_SLUG["pampers"]
    _pr = [dict(name=f"パンパース {k} 60枚", unit_price=u, count=60) for k, u in (("テープ Sサイズ", 20.0), ("テープ Mサイズ", 30.5), ("パンツ Mサイズ", 33.0), ("パンツ Lサイズ", 44.0))]
    build.VARIANT_ROWS.pop("pampers", None)
    _rr = build.rival_rows(_pc, _pr)
    _L += [("同じサイズだけで比べる", sorted(x[0] for x in _rr), ["テープ M", "テープ S", "パンツ L", "パンツ M"]),
           ("1円未満の差は同じ", build.rival_text(_pc, _rr), "同じサイズの最安どうしで比べると、4サイズのうち2サイズでメリーズのほうが安いです（反対は1サイズ）。ほぼ同じは1サイズです。"),
           ("相手の値段が無い日は出さない", build.rival_rows(build.CATEGORIES_BY_SLUG["merries"], _pr), [])]
    build.PEER = _sv
    _mc = build.CATEGORIES_BY_SLUG["merries"]
    for _s, _n, _e in [("merries", "メリーズファーストプレミアムパンツ 花王 パンツ Mサイズ 46枚 メリーズ Mサイズ Lサイズ ビッグサイズ", "パンツ M"), ("merries", "【花王】メリーズ パンツ 素肌さらさらエアスルー ビッグ XL 12-22kg 138枚", "パンツ ビッグ"),
                       ("pampers", "P&G パンパース XLサイズ ビッグ パンツ XL 156枚", "パンツ ビッグ"), ("pampers", "パンパース さらさらケアパンツ ビッグより大きい 46枚", "パンツ ビッグより大きい"),
                       ("savas", "ザバス ソイプロテイン 100 ココア味 2000g SAVAS ソイ プロテイン 大豆プロテイン 大豆 タンパク質 植物性 置き換え 女性 ウエイトダウン", "ソイプロテイン100"), ("savas", "ザバス ウェイトダウン チョコレート風味 870g", "ウェイトダウン"),
                       ("dolce-gusto-capsule", "ドルチェ グスト カプセル リッチブレンド カフェインレス レギュラーブレンド アイスコーヒーブレンド カフェオレ カプチーノ", None),
                       ("schick-blades", "シック ハイドロ5 替刃 16個 替刃 本体 カミソリ 替え刃", "ハイドロ5"), ("schick-blades", "シック ハイドロ5 カスタム 本体+替刃17個", "ホルダー付きのセット")]:
        _L.append(("種類 " + _n[:26], build.variant_kind(build.CATEGORIES_BY_SLUG[_s], _n), _e))
    _rs2 = [dict(name=f"パンパース パンツ {k}サイズ 60枚", unit_price=u, count=60) for k, u in (("S", 187.5), ("M", 36.0), ("L", 40.0), ("M", 39.0))]
    build.VARIANT_ROWS.pop("pampers", None)
    _L.append(("転売の値段をサイズの最安にしない", [x[0] for x in build.variant_table(_pc, _rs2)], ["パンツ M", "パンツ L"]))
    _nc = build.CATEGORIES_BY_SLUG["nespresso-capsule"]
    _nr = [dict(name=n, unit_price=u, count=50) for n, u in (("ネスプレッソ 互換 カプセル", 42), ("互換カプセル A", 50), ("互換カプセル B", 60), ("ネスプレッソ公式 50個", 100), ("公式 ネスプレッソ 30個", 104), ("公式 10個", 110))]
    build.VARIANT_ROWS.pop("nespresso-capsule", None)
    _L += [("純正と互換", build.fish_kinds_text(build.fish_kinds(_nc, _nr), "1個あたり"), "真ん中の値段で比べると、互換品のほうが52%安めです（1個あたり50.0円と104円）。")]
    _it = lambda n, p, mx, rv=10, c="a:1": {"itemName": n, "itemPrice": p, "itemPriceMax3": mx, "reviewCount": rv, "reviewAverage": 4.5, "itemCode": c,
                                           "shopName": c, "postageFlag": 0, "affiliateUrl": "https://example.com/" + c, "affiliateRate": 4}
    _sb = build.CATEGORIES_BY_SLUG["honetori-saba"]
    _rs = build.rank([_it("〈無塩〉骨取りさば 北欧産（選べる1kg・2kg）", 6980, 9980, 39960, "a:1"), _it("〈無塩〉骨取りさば 銚子産（選べる1kg・2kg）", 5980, 9980, 1417, "a:2"),
                      _it("国産 骨取りさば 1kg 2kg", 2880, 4580, 109, "b:1"), _it("グラムと骨取り・骨ありが選べる！さば 約1kg or 約2kg", 2998, 5998, 115, "c:1"),
                      _it("骨取り 銀鮭 1kg", 3000, 3000, 50, "d:1")], _sb)
    _L += [("産地違いをまとめない・骨ありと鮭は除く", [(r["price"], r["count"], r.get("pair")) for r in _rs], [(2880, 1000, 4580), (5980, 1000, 9980), (6980, 1000, 9980)]),
           ("1kgと2kgの差", dict(build.fish_qa(_sb, _rs)).get("骨取りさばは1kgと2kgのどちらを買うほうが安い？", "")[:36], "同じ商品なら、2kgのほうが100gあたり約20%安くなります。たとえばレビ"[:36])]
    for _n, _e in [("【法人・企業様限定販売】 ネピア 鼻セレブ 30箱", True), ("鼻セレブ 30箱【法人限定】【送料無料】", True), ("【新商品お試しモニター価格】ノニオ 130g ※初めて購入のお客様限定！", True), ("【初回限定】洗剤", True), ("【個人様購入可能】 ネピア 鼻セレブ 30箱", False),
                   ("コンタクト 初心者 初めて 1日使い捨て", False), ("コーヒー豆 お試し 400g", False), ("＼初回限定クーポン配布中／ 洗剤", False), ("数量限定 業務用 キッチンペーパー", False), ("サロン専売品 シャンプー", False)]:
        _L.append(("だれでも買えない出品 " + _n[:22], bool(build.NOT_FOR_ALL.search(_n)), _e))
    for _n, _e in [("【訳あり】エンリッチ ソフトパックティッシュ 150組 60個", "（訳あり）エンリッチ ソフトパックティッシュ 150組 60個"), ("【賞味期限:2027/10/5】[ 正規品 送料無料 ] ロイヤルカナン 10kg", "（賞味期限 2027/10/5）ロイヤルカナン 10kg"),
                   ("訳ありボイルオオズワイガニ姿 2kg", "訳ありボイルオオズワイガニ姿 2kg"), ("【送料無料】ティッシュ 5箱", "ティッシュ 5箱"),
                   ("るろうに剣心 明治剣客浪漫譚 全 28巻完結 セット 和月 伸宏 集英社【全巻セット コミック 漫画 中古】レンタル落ち　ジャンプコミックス　少年漫画　送料無料　まとめ買い", "るろうに剣心 明治剣客浪漫譚 全 28巻完結 セット 和月 伸宏 集英社 レンタル落ち ジャンプコミックス 少年漫画 送…")]:
        _L.append(("買う前に知るべき語を残す " + _n[:16], build.clean_name(_n), _e))
    # 一番上の答え: 少しだけ → 送料込みで少なめ → いちばん安い（2027-01-02 本人「すぐにわかる。すぐに買える」）
    _w = lambda n, p, c, f=True, v=50, t=4.5: {"name": n, "url": n, "img": "", "shop": "", "price": p, "count": c, "unit_price": p / c * 100, "free_ship": f, "reviews": v, "rating": t, "score": 0, "biz": False}
    _bw = sorted([_w("大箱", 3278, 9000), _w("中箱", 2480, 6000), _w("5箱", 469, 1000, False), _w("10個", 710, 1500, False), _w("高い5箱", 980, 1000)], key=lambda r: r["unit_price"])
    _bc = {"slug": "_buy_test", "unit": "100組", "base": "組"}
    _L += [("一番上の答え", [(lb[:4], r["name"], b) for lb, r, b in build.buy_rows(_bw, _bc)], [("少しだけ", "5箱", False), ("送料込み", "中箱", False), ("送料込み", "大箱", True)]),
           ("少しだけ: 1番が安い物なら出さない", build.small_row([_w("小", 400, 1000), _w("中", 900, 2000)]), None),
           ("少しだけ: 割高品しかない額は飛ばす", build.small_row(sorted([_w("大", 5000, 10000), _w("中", 5200, 10000), _w("割高", 900, 500), _w("3000", 2900, 5000)], key=lambda r: r["unit_price"]))[1]["name"], "3000"),
           ("少しだけが送料無料なら少なめは重ねない", [lb[:4] for lb, _, _ in build.buy_rows(sorted([_w("大箱", 3278, 9000), _w("5箱", 469, 1000)], key=lambda r: r["unit_price"]), _bc)], ["少しだけ", "送料込み"])]
    _mc2 = build.CATEGORIES_BY_SLUG["merries"]
    _mr2 = sorted([dict(_w(n, p, c, f), unit_price=p / c) for n, p, c, f in [("花王 メリーズ パンツ Mサイズ 46枚", 1698, 46, False), ("花王 メリーズ パンツ Mサイズ 372枚", 10597, 372, True), ("花王 メリーズ テープ 新生児用5000gまで 68枚", 1487, 68, False),
                                                                           ("花王 メリーズ テープ 新生児用3000gまで 40枚", 1279, 40, True), ("花王 メリーズ パンツ Sサイズ 186枚", 4463, 186, True)]], key=lambda r: r["unit_price"])
    _keep = build.VARIANT_ROWS.pop("merries", None)
    _vg = build.variant_groups(_mc2, _mr2)
    _L += [("サイズのボタンの並び", [(g, [tx for tx, _, _ in xs]) for g, xs in _vg], [("テープ", ["新生児小さめ", "新生児"]), ("パンツ", ["S", "M"])]),
           ("Mの答えはMだけ", all("Mサイズ" in r["name"] for _, xs in _vg for _, lb, rs in xs if lb == "パンツ M" for r in rs), True)]
    _h = build.render(_mc2, _mr2, "2027-01-02 09:00", [])
    _pm = _h[_h.index('<div class=vp data-v="パンツ M"'):]
    _pm = _pm[:_pm.index("</div></div>")]
    _sh = build.render(_bc | {"title": "t", "keyword": "k"}, [dict(r, name="ケース販売 送料無料 3個セット ティッシュ") if r["name"] == "5箱" else r for r in _bw], "2027-01-02 09:00", [])
    _L += [("送料別なのに名前が送料無料なら店で確認", "送料は店で確認" in _sh and "<span class=pn>ケース販売 3個セット ティッシュ</span>" in _sh, True)]
    _nf = [dict(_w("送料不明", 5727, 162, False), unit_price=35.4), dict(_w("送料無料", 5980, 162), unit_price=36.9), dict(_w("高い", 6900, 162), unit_price=42.6)]
    _L += [("種類別: 差が小さければ送料無料が先", build.near_free(_nf)["name"], "送料無料"), ("種類別: 差が大きければ表示価格の最安", build.near_free([_nf[0], dict(_nf[0], name="b", unit_price=36), dict(_nf[1], unit_price=60)])["name"], "送料不明")]
    _pd = sorted([_w("安い送料別", 910, 1600, False), _w("普通の送料別", 1000, 1600, False), _w("送料込み", 1600, 2000)], key=lambda r: r["unit_price"])
    _L += [("最安が送料別なら送料込みの答えも出す", [(lb, r["name"]) for lb, r, _ in build.buy_rows(_pd, _bc)][1:2], [("送料込みでいちばん安い", "送料込み")])]
    _fd = sorted([_w("送料別1.5kg", 2992, 1500, False), _w("送料込み1.5kg", 3009, 1500), _w("送料込み3.5kg", 5750, 3500)], key=lambda r: r["unit_price"])
    _L += [("同じ量でほぼ同じ値段なら送料込みだけ", [r["name"] for _, r, _ in build.buy_rows(_fd, None)], ["送料込み1.5kg", "送料込み3.5kg"])]
    _L += [("Mの画面下ボタンはMの最安", re.search(r'data-bu="([^"]*)" data-bh="([^"]*)"', _pm).groups(), ("28.5円", "花王 メリーズ パンツ Mサイズ 372枚")), ("Mの枠は最初は隠す", " hidden" in _pm[:60], True),
           ("一覧にも種類を付ける", _h.count('data-v="パンツ M"') >= 3, True)]
    if _keep:
        build.VARIANT_ROWS["merries"] = _keep
    _L.append(("種類別の表にも量の数え直し", len(guard.sure({"slug": "x", "unit": "枚", "base": "枚"}, [{"name": "おむつ 62枚×3", "count": 186}] * 9 + [{"name": "おむつ 62枚×3", "count": 50}])), 9))
    for _n, _want in [("【ふるさと納税】高評価★4.88 野付産 ジャンボ ホタテ 500g ( ふるさと納税 ほたて ふるさと納税 帆立 貝柱 ふるさと納税 訳あり ふるさと ホタテ貝柱 )", None),
                      ("【ふるさと納税】高評価★4.78 ホタテ貝柱 250g～2kg （ ふるさと納税 ホタテ 訳あり 帆立 ）", None),
                      ("【送料無料】骨取り 銀鮭 無塩 無添加 1kg 切り身 冷凍 鮭 ギフト 贈り物 プレミアム バラ凍結 ウロコ取り 訳あり 骨なし さけ サケ", None),
                      ("【ふるさと納税】北海道雄武町産　ほたて貝柱(冷凍)　Bフレーク 1kg[訳あり品] ｜ ほたて 帆立", "訳あり品"),
                      ("【レビュー特典あり】【訳アリ】公式 浄水器のブリタ 交換用カートリッジ", "訳アリ"),
                      ("【新春 1月5日より順次出荷】【ズワイシュリンク2k】限定数量のみ　訳有　ズワイ足 2kg前後", "訳有"),
                      ("【送料無料】 備蓄水 2L × 12本 【賞味期限 2032年2月】 5年保存", "賞味期限 2032年2月"),
                      ("【賞味期限:2028/2/15】[ 正規品 ] ロイヤルカナン", "賞味期限:2028/2/15"), ("ロイヤルカナン 2kg 賞味期限2028.5", "賞味期限2028.5"), ("【賞味期限2027年1月29日】【特売】強炭酸水 500ml 48本", "賞味期限2027年1月29日"),
                      ("さば1kg 脂の乗りが違います！とても大きくて食べごたえのあるサイズです［サバ 鯖 無添加 訳あり 送料無料 急速冷凍 業務用 キズ 皮やぶれ］", "訳あり"),
                      ("ティッシュ 5箱", None)]:
        _m = build.keep_word(_n)
        _L.append(("訳ありは本当の物だけ: " + _n[:30], _m and _m[0], _want))
    _L.append(("短く切る時はレンタル落ちを頭に", build.clean_name("るろうに剣心 明治剣客浪漫譚 全 28巻完結 セット 和月 伸宏 集英社 レンタル落ち", 30), "（レンタル落ち）るろうに剣心 明治剣客浪漫譚 全 28巻完結…"))
    import room
    _rc = dict(furusato=False, code="x", group="", name="", slug="garbage-bag-45l", genre="ゴミ袋 45L", kind="sold", rank=1, unit_price=7.96, avg=19.7, med=16.0, count=50, base="枚", unit="枚", price=398, rating=4.9, reviews=16, fs=False)
    _L += [("ROOMの相場はページと同じ真ん中の値段", ("16.0円/枚" in room.comment(_rc), "約50%浮き" in room.comment(_rc), "送料は別" in room.comment(_rc)), (True, True, True)),
           ("ROOMの紹介で（互換含む）を外す", "互換含む" in room.comment(dict(_rc, genre="ブリタ カートリッジ（互換含む）", kind="cospa")), False)]
    # 2027-01-02 本人「間違いは致命的」「毎日のチェックも厳しく」: 量の検算・安い高いの裏取り・まとめ買いの結論
    import guard
    _txt = lambda c: (build.TIPS.get(c["slug"]) or c.get("tips", [])) + [b for _, b in build.GUIDE.get(c["slug"], []) + build.GUIDE_QA.get(c["slug"], [])]
    _day = [c for c in build.CATEGORIES if not c.get("manga")]
    _L += [("登録のない「安い・高い」の文", [(c["slug"], z) for c in _day for z in guard.unregistered(c, _txt(c))], []),
           ("裏取りの文がページに無い", [(s, p[0]) for s, v in guard.CLAIMS.items() for p in v if not any(p[0] in x for x in _txt(build.CATEGORIES_BY_SLUG[s]))], [])]
    for _n, _q, _b, _e in [("マスク 50枚 x 6箱", 300, "枚", True), ("マスク 50枚 x 6箱", 500, "枚", False), ("キャノーラ油 1000gx8本", 8000, "g", True),
                           ("お茶の砂 7Lx7個", 49, "L", True), ("骨取りサバ 1〜2kg", 1000, "g", True), ("骨取りサバ 1〜2kg", 3000, "g", False),
                           ("ロース 300g～1.2kg", 0.3, "kg", True), ("おせち 約3〜4人前", 3, "人前", True), ("サトウのごはん 200g 5食パック 8袋入", 8000, "g", True),
                           ("バッテリー 40000mAh 22.5W", 40000, "mAh", True), ("洗剤 詰め替え 720g", 1440, "g", False), ("ティッシュ 150組 300枚 60個", 9000, "組", True), ("ティッシュ 150組 300枚 60個", 18000, "組", False)]:
        _L.append((f"量の検算 {_n} {_q}", guard.qty_ok(_n, _q, _b), _e))
    _g = {"slug": "x", "unit": "枚"}
    _r1 = [{"name": f"マスク {n}枚", "count": n, "unit_price": 10, "price": n * 10} for n in range(10, 110, 10)]
    _r2 = _r1 + [{"name": "マスク 50枚", "count": 70, "unit_price": 7, "price": 490}]
    _L += [("量が合わない商品を外す", len(guard.recheck(_g, _r2)), 10), ("全部合えばそのまま", len(guard.recheck(_g, _r1)), 10),
           ("検算が読めないジャンルは外さない", len(guard.recheck(_g, [dict(r, name="名前だけ") for r in _r1])), 10)]
    guard.LOG.update({"dropped": [], "kept": [], "text": [], "watch": []})
    from report_bulk import bulk_stat
    _u = lambda ps: [{"count": n * 10, "unit_price": p, "name": ""} for n, p in enumerate(ps, 1)]
    _L += [("極端に高い1商品で結論を変えない", bulk_stat(_u([10, 10, 11, 10, 300, 13, 13, 14, 13, 13]))["kind"], "mixed"),
           ("量が多いほど安い", bulk_stat(_u([20, 19, 18, 17, 16, 15, 14, 13, 12, 11]))["kind"], "cheap"),
           ("量が多いほど高い", bulk_stat(_u([11, 12, 13, 14, 15, 16, 17, 18, 19, 20]))["kind"], "dear"),
           ("差がない", bulk_stat(_u([10, 11, 10, 11, 11, 11, 10, 11, 10, 11]))["kind"], "same"),
           ("同じ量ばかりなら比べない", bulk_stat([{"count": 24, "unit_price": p, "name": ""} for p in range(10, 20)]), None),
           ("互換品と純正が混ざるなら言わない", build.bulk_comparable({"slug": "x"}, [{"name": "互換" if n > 3 else "純正", "count": n} for n in range(1, 9)]), False),
           ("早見表の結論は3件以上・3%以上の差", (build.clear_best([([10, 10], "A"), ([20, 20, 20], "B"), ([30, 30, 30], "C")]), build.clear_best([([100] * 3, "A"), ([101] * 3, "B")])), ("B", None)),
           ("裏が取れた文はそのまま", guard.true_text({"slug": "dog-food-dry"}, _u([20, 19, 18, 17, 16, 15, 14, 13]), "大袋は割安だが、開封後は湿気と酸化に注意", {}), "大袋は割安だが、開封後は湿気と酸化に注意"),
           ("裏が取れない文は言い換える", guard.true_text({"slug": "dog-food-dry"}, _u([11, 12, 13, 14, 15, 16, 17, 18]), "大袋は割安だが、開封後は湿気と酸化に注意", {}), "開封後は湿気と酸化に注意")]
    guard.LOG["text"].clear()
    bad += [(k, g, q) for k, g, q in _L if g != q]
    CASES = CASES + [None] * len(_L)
    # KW_CHECK: 楽天の検索語は1文字の単語を含むとエラーになる
    bad += [(kw, "1文字の単語", None) for c in build.CATEGORIES for kw in (c.get("keywords") or [c["keyword"]])
            if any(len(t) == 1 for t in kw.split())]
    for b in bad:
        print("NG", *b)
    print(f"{len(CASES) - len(bad)}/{len(CASES)} OK")
    raise SystemExit(1 if bad else 0)
