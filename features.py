"""特集ページ（季節・イベントごとのまとめ）。各ジャンルの単価上位3件を summary.json の top3 から並べる。
months に今月が入っている特集をトップで先に出す。ジャンルの中身は毎朝の更新でそのまま入れ替わる。"""
import html
import json

import newyear

FEATURES = [
    {
        "slug": "tokushu-osouji",
        "short": "大掃除",
        "title": "大掃除の洗剤・消耗品 まとめ買い最安ガイド",
        "desc": "オキシクリーン・除菌シート・キッチンペーパー・45Lゴミ袋・食器用洗剤など、大掃除で使う消耗品を楽天市場の1回・1枚あたりの安い順で比較。使う量の目安、掃除を始める順番、漂白剤の注意点もまとめました。毎朝更新。",
        "lead": "大掃除はオキシクリーンや除菌シート、ゴミ袋をたくさん使います。量が多いぶん、1回あたりの単価で選ぶと差がはっきり出ます。毎日自動で、楽天市場の最安上位3件へ入れ替わります。",
        "months": [11, 12],
        "guide": [
            ("使う量の目安", "オキシクリーンのつけ置きは、40〜60℃のお湯4Lに付属スプーン1杯が目安です（商品の表示を確認してください）。換気扇・五徳・浴室の小物をまとめて漬けると、家1軒の大掃除で500g〜1kgほど使います。ゴミ袋は不用品の処分で普段の2〜3倍、キッチンペーパーや除菌シートも普段の倍くらい減ります。"),
            ("始める順番", "上から下へ（照明・換気扇→棚→床）、奥から手前へ進めると、落ちたホコリをもう一度拭かずにすみます。油汚れは気温が高いほうがゆるむので、寒くなりきる前の11月〜12月上旬に台所から始めるのがおすすめです。"),
            ("注意すること", "酸素系漂白剤（オキシクリーン）は、塩素系漂白剤と同時に使わないでください。アルミ・銅・木製品・漆器・ウールや絹は変色や傷みの原因になるので、つけ置きに向きません。作業中はゴム手袋をつけ、換気をしてください。"),
        ],
        "faq": [
            ("オキシクリーンと過炭酸ナトリウムは何が違う？", "主成分はどちらも過炭酸ナトリウムです。日本で売られている版は界面活性剤なし、アメリカ版（コストコなど）は界面活性剤入りで泡立ちます。ブランドにこだわらなければ、「過炭酸ナトリウム」の名前で売られている大袋とも値段を見比べてください。"),
            ("大掃除の洗剤はどれくらい買っておけばいい？", "オキシクリーンなら1.5kg〜2kg、ゴミ袋は45Lを50枚、除菌シートは詰め替え2〜3個が一般的な家庭の目安です。使い切れなくても、どれも普段の掃除や洗濯で使えるので無駄になりにくい消耗品です。"),
        ],
        "items": [
            ("oxygen-bleach", "換気扇・五徳のつけ置き、浴室の小物に。お湯で溶かすと効きやすい"),
            ("disinfect-wipes", "ドアノブ・スイッチ・冷蔵庫の取っ手の拭き掃除に"),
            ("kitchen-paper", "油汚れの拭き取りに。大掃除では普段の倍くらい使う"),
            ("garbage-bag-45l", "不用品の処分で一気に減る。年末の収集日に合わせて多めに"),
            ("dish-soap-refill", "つけ置き洗いに大量に使うなら詰め替えの大容量が得"),
            ("dishwasher-tablet", "庫内の掃除のついでに買い足し"),
        ],
    },
    {
        # 2026-12-22 本人OK: 2〜4月だけトップに出す（冬の備えより先）。ページは先に公開しておく
        "slug": "tokushu-kafun",
        "short": "花粉の季節",
        "title": "花粉の季節の買い置き 最安まとめ（マスク・鼻セレブ・ティッシュ）",
        "desc": "花粉の季節に減りが早い不織布マスク・鼻セレブ・ティッシュを、楽天市場の1枚・100組あたりの安い順で比較。2か月でどれくらい使うかの計算例と、ふつうのティッシュと保湿ティッシュの使い分けもまとめました。毎朝更新。",
        "lead": "花粉の季節は、マスクとティッシュがふだんより早く減ります。どちらも長くもつ消耗品なので、始まる前に使う量を見積もって、1枚・1組あたりで比べて買うと無駄が出にくいです。",
        "months": [2, 3, 4],
        "only_months": True,
        "guide": [
            ("2か月で使う量の計算例", "マスクを1人1日1枚使うと、2か月（60日）で60枚。4人家族なら240枚です。ティッシュは、1日20回・1回1組で計算すると60日で1,200組。1箱200組なら6箱、150組なら8箱にあたります。使う回数は人によって違うので、ご自身の回数に置きかえて計算してください。"),
            ("鼻セレブとふつうのティッシュの使い分け", "保湿タイプの鼻セレブは、ふつうのティッシュより1組あたりの値段が高めです。鼻をかむときは保湿タイプ、テーブルを拭くときなどはふつうのティッシュ、と分けると減り方を抑えられます。どちらも箱によって組数が違うので、箱の値段ではなく100組あたりで比べてください。"),
            ("買う時期の目安", "スギの花粉は、関東から西では2月ごろから飛び始め、3月ごろに多くなる年が多いです。地域や年によって時期が変わるので、お住まいの地域の飛散情報を見て、始まる前にそろえておくと慌てません。"),
        ],
        "faq": [
            ("マスクは何枚入りを買えばいい？", "1人で2か月使うなら60枚前後が目安です。枚数の多い箱がいつも1枚あたり安いとは限らないので、このページの1枚あたりの値段で比べてください。初めての商品は、大きさやつけ心地を小さい箱で確かめてからのほうが無駄になりません。"),
            ("ティッシュの「組」は何枚のこと？", "2枚重ねのティッシュは、2枚で1組です。「400枚（200組）」と書かれていれば、使える回数は200回分です。枚数だけで比べると見誤りやすいので、このページでは100組あたりの値段にそろえています。"),
        ],
        "items": [
            ("mask", "1人1日1枚で2か月60枚。1枚あたりの差が合計に効く"),
            ("hana-celeb", "鼻をかむ回数が多い人に。ふつうのティッシュより高めなので100組あたりで比べて"),
            ("tissue", "鼻をかむ以外の用途はこちらに回すと、保湿タイプが長もちする"),
        ],
    },
    {
        "slug": "tokushu-winter",
        "short": "冬の備え",
        "title": "冬の備え 消耗品の最安まとめ（カイロ・マスク・ティッシュ）",
        "desc": "貼るカイロ（レギュラー・ミニ）・不織布マスク・ティッシュ・水2L・乾電池など、冬に買い置きしたい消耗品を楽天市場の1枚・1本あたりの安い順で比較。ひと冬に使う量の目安と、買い置きのコツもまとめました。毎朝更新。",
        "lead": "寒さと風邪のシーズンは、カイロ・マスク・ティッシュの減りが早くなります。どれも未開封なら長くもつので、安いときの箱買いが向いています。",
        "months": [11, 12, 1, 2],
        # 2026-12-21 本人OK: 1〜2月はトップのカードの題名を「乾燥・かぜの季節の買い置き」に（ページ本体の題名は変えない）
        "card_title_months": ([1, 2], "冬の乾燥・かぜの季節の買い置き（マスク・ティッシュ・鼻セレブ・ハンドソープ）"),
        "guide": [
            ("買い置きの目安", "マスクは1人1日1枚として、4人家族なら1か月で約120枚。カイロは通勤・通学で1日1〜2枚使うと、冬のあいだ（約3か月）で1人100〜180枚ほどです。どちらも未開封なら長く保管できるので、安いときの箱買いが向いています。"),
            ("水と電池の備え", "飲み水は1人1日3Lが目安で、最低3日分、できれば1週間分の備蓄がすすめられています。4人家族の3日分なら2Lペットボトルで18本です。停電に備えるライトやラジオは単3電池を使うものが多いので、40本パックを1つ置いておくと安心です。"),
            ("カイロの注意", "貼るカイロは衣類の上から貼り、肌に直接貼らないでください。体温より少し高い温度（44℃前後）でも、同じ場所に数時間当て続けると低温やけどになります。寝るときは使わず、糖尿病などで感覚が鈍くなっている人や、子ども・高齢者は特に注意してください。"),
        ],
        "faq": [
            ("カイロに使用期限はある？", "あります。外袋に使用期限が書かれていて、多くは製造から数年です。期限を過ぎると温かさが弱くなることがあるので、箱買いしたら古いものから使ってください。"),
            ("ミニとレギュラーはどちらが得？", "1枚あたりの値段はミニのほうが安いことが多いですが、温かい時間と面積はレギュラーのほうが上です。腰や背中にはレギュラー、ポケットや首元にはミニ、と使い分けるのが無駄がありません。"),
        ],
        "items": [
            ("kairo", "未開封なら数年もつ。枚数ごとに1枚あたりで比べて"),
            ("kairo-mini", "首・肩・お腹など狙って貼るならミニ。1枚あたりはレギュラーより安いことが多い"),
            ("mask", "風邪・インフルエンザの季節に。1枚あたりで見ると差が大きい"),
            ("tissue", "鼻かぜの時期は消費が倍に。5箱パックのまとめ買いで"),
            ("hana-celeb", "鼻をかむ回数が多い時期に。1組あたりはふつうのティッシュより高めなので、箱数で比べて"),
            ("hand-soap-refill", "手洗いの回数が増える季節に。詰め替えの大容量ほど100mlあたりが下がる"),
            ("water-2l", "雪や停電の備えにも。1人1日3Lが目安"),
            ("aa-battery", "停電時のライト・ラジオ用に"),
            ("tea-500ml", "乾燥する季節の水分補給に。箱買いで1本あたりが下がる"),
        ],
    },
    {
        "slug": "tokushu-supersale",
        "short": "セールの買いだめ",
        "card_title": "楽天のセールで買いだめする日用品 最安ガイド",  # トップのカードだけに出す題名（開催中のイベントに合わせて変える）
        "title": "楽天のセールで買いだめする日用品 最安ガイド（大感謝祭・スーパーセール）",
        "desc": "楽天スーパーセールやお買い物マラソンで買いだめ向きの日用品を、1回・1枚あたりの安い順で比較。12月のスーパーセールで5%以上安くなったのは3.8%だけという集計結果つき。毎朝更新。",
        "lead": "楽天の大感謝祭・スーパーセール・お買い物マラソンは、値段が下がるというより、ショップの買い回りでポイント倍率が上がるセールです。TANKAが2026年12月のスーパーセール（12/4〜12/11）の価格を毎朝集計したところ、5%以上安くなった日用品は3.8%だけで、92%は値段が変わりませんでした。下のポイント倍率を選ぶと実質価格で表示されます。腐らない・かさばっても使い切る日用品が買いだめ向きです。",
        "report": ("report-blackfriday-2026", "調査：12月スーパーセールで日用品は安くなった？（結果）"),
        "months": [3, 6, 9, 11, 12],
        # 開催期間（JST）。期間前は「まもなく開始」、期間中は「開催中」の帯をトップと特集ページに出し、終わったら消える
        # 2026-12-20 本人了承: 大感謝祭（公式 event.rakuten.co.jp/campaign/thanks/ で日程と条件を確認）。次は3月のスーパーセール
        "event": {"name": "楽天大感謝祭", "s": "2026-12-19T20:00:00+09:00", "e": "2026-12-24T01:59:59+09:00",
                  "pre": "12/19(土)20:00スタート", "on": "12/24(木)1:59まで",
                  "note": "税込1,000円以上買ったショップの数に応じて、ポイント倍率が上がります（楽天の会場ページでエントリーが必要）。"},
        "guide": [
            ("ポイントが増えるしくみ", "楽天スーパーセールやお買い物マラソンでは、期間中に買ったショップの数に応じてポイント倍率が上がります（1ショップ1,000円以上の買い物が条件のことが多い）。ふだんのSPU倍率に上乗せされるので、日用品をショップごとに分けて買うと実質価格が大きく下がります。ポイントには上限があるので、高額の買い物は条件を確認してください。"),
            ("買いだめに向くもの", "腐らない・必ず使い切る・かさばっても置ける、の3つがそろうものが買いだめ向きです。トイレットペーパー・洗剤・ペットシーツは向いていて、お米は精米日から1か月くらいで食べ切れる量まで、おむつはサイズアウトするので1〜2か月分までにしておくと失敗がありません。"),
            ("この特集の使い方", "ページ上の「楽天ポイント倍率（SPU）」に自分の倍率を入れると、買い回りの倍率を除いた実質単価に切り替わります。セール中はショップのポイントアップも重なるので、ランキングの順位が入れ替わることがあります。"),
        ],
        "faq": [
            ("楽天スーパーセールはいつ？", "2026年12月は12月4日(金)20:00〜12月11日(金)1:59に開催されました（終了）。例年3月・6月・9月・12月の上旬〜中旬に開催されています。お買い物マラソンはそれ以外の月にほぼ毎月あります。日程は楽天市場のお知らせで確認してください。"),
            ("楽天大感謝祭はいつ？", "2026年は12月19日(土)20:00〜12月24日(木)1:59に開催されました（終了）。1ショップで税込1,000円以上買うと、買ったショップの数に応じてポイント倍率が上がるセールです。2026年は会場ページでのエントリーが必要で、買いまわり分の上限は7,000ポイントでした。次回の条件は楽天市場のお知らせで確認してください。"),
            ("楽天ブラックフライデーはいつ？", "2026年は11月19日(木)20:00〜11月25日(水)1:59に開催されました（終了）。例年11月下旬に開催され、スーパーセールと同じくショップの買い回りでポイント倍率が上がります。"),
            ("買い回りは何ショップすればいい？", "上限の10ショップまで回ると倍率が最大になります。日用品は1つ1,000円を超えやすいので、洗剤・トイレットペーパー・ペット用品などをショップを分けて買うと、無理なく数をそろえられます。"),
        ],
        "items": [
            ("kairo", "冬のあいだ毎日使うなら、大箱も1枚あたりで比べて"),
            ("toilet-paper-double", "かさばるけれど必ず使い切る。長さ（m）あたりで比べる"),
            ("laundry-gelball", "大容量パックも1個あたりの値段で比べて"),
            ("diaper-pants-m", "サイズアウトに注意。今のサイズは1〜2か月分まで"),
            ("rice", "精米日から1か月くらいでおいしく食べ切れる量を"),
            ("dog-food-dry", "開封後は1か月が目安。大袋より小分けの多いものが安心"),
            ("cat-litter", "重くてかさばるので、送料込みで比べる"),
            ("protein", "賞味期限が長いので、まとめ買いに向いている"),
        ],
    },
    {
        "slug": "tokushu-furusato",
        "short": "ふるさと納税 日用品",
        "title": "楽天ふるさと納税のコスパ比較（トイレットペーパー・ティッシュ・お米・豚肉・ホタテ）",
        "desc": "楽天ふるさと納税のトイレットペーパー・ティッシュ・お米・水・洗濯洗剤・キッチンペーパーの返礼品を、寄付額あたりの量で比較。寄付1万円でどれだけもらえるかを毎日更新。",
        "lead": "ふるさと納税の日用品は、寄付額あたりの量で比べると返礼品ごとの差が大きく出ます。ここでは楽天ふるさと納税の返礼品を「寄付額÷量」で並べています。今年の控除に入るのは12月31日までの寄付です。",
        "months": [10, 11, 12],
        "event": {"name": "ふるさと納税", "s": "2026-12-01T00:00:00+09:00", "e": "2026-12-31T23:59:59+09:00",
                  "pre": "今年の控除は12/31の寄付まで", "on": "12/31まで（年末は発送が遅れやすいので早めに）"},
        "guide": [
            ("日用品を選ぶ人が多い理由", "トイレットペーパーやティッシュ、お米は毎日必ず使うので、ふるさと納税でもらえば家計の支出がそのまま減ります。寄付額あたりの量が多く、届いたあとに余らせる心配も少ない返礼品です。"),
            ("このページの見方", "金額はすべて寄付額です。単価は「寄付額÷量」なので、小さいほど同じ寄付でたくさんもらえます。容量を選べる返礼品は、いちばん少ない量と寄付額で計算しています。"),
            ("年末の注意点", "控除の対象になるのは12月31日までに決済が終わった寄付です。返礼品が届くのが年明けでも、今年の分になります。年末は申し込みが集中して発送が1〜2か月先になる返礼品もあるので、届く時期と置き場所を確認してから申し込んでください。控除の上限額は年収や家族構成で変わるので、楽天ふるさと納税のシミュレーターなどで確認してください。"),
        ],
        "faq": [
            ("ふるさと納税の自己負担はいくら？", "控除の上限額の範囲内なら、自己負担は年2,000円です。上限を超えた分は控除されないので、先に上限額の目安を確認してください。"),
            ("ワンストップ特例と確定申告の違いは？", "寄付先が1年で5自治体以内で、確定申告をしない会社員などはワンストップ特例の申請書を出せば確定申告がいりません。6自治体以上に寄付した場合や、医療費控除などで確定申告をする場合は、確定申告で寄付金控除を申告します。"),
        ],
        "items": [
            ("furusato-toilet-paper-double", "寄付額の割に量が多い定番。72〜96ロールは段ボールが大きいので置き場所を確認"),
            ("furusato-tissue", "60箱などの大口ほどお得。ソフトパック（箱なし）はかさばりにくい"),
            ("furusato-rice", "10kg・20kgが寄付額あたり多い。精米後は早めに食べきれる量を"),
            ("furusato-water-2l", "重い水を玄関まで届けてもらえる。備蓄用なら保存期間も確認"),
            ("furusato-liquid-laundry-refill", "使い慣れた銘柄の詰め替えまとめが定番"),
            ("furusato-kitchen-paper", "大口ほどお得。かさばるので置き場所を確認"),
            ("furusato-softener-refill", "洗濯洗剤と合わせて頼むと、日用品の買い足しがまとめて減る"),
            ("furusato-pet-sheet", "毎日使うので減りが早い。4袋まとめなどが定番"),
            ("furusato-pork", "切り落とし・小分けが寄付額あたり多い。冷凍庫の空きを先に確認"),
            ("furusato-hamburg", "1個ずつ焼くだけで、平日の夕食に使いやすい。個数と1個の重さを確認"),
            ("furusato-hotate", "貝柱（玉冷）で比較。刺身用か加熱用か、訳ありかを確認"),
            ("furusato-ikura", "醤油漬けの重さで比較。小分けパックは使いやすいぶん寄付額が上がりやすい"),
            ("furusato-kani", "殻の重さ込みの量。年末年始に届くかは返礼品ページで確認"),
        ],
    },
    {
        "slug": "tokushu-baby",
        "short": "赤ちゃん",
        "title": "出産準備・新生児の消耗品 最安まとめ（おむつ・おしりふき・ミルク）",
        "desc": "新生児用おむつ・Sサイズのおむつ・おしりふき・粉ミルク・液体ミルクを、楽天市場の1枚・100gあたりの安い順で比較。出産準備にどれくらい必要かの目安つきで、買いすぎを防げます。送料込みかどうかも表示。毎朝更新。",
        "lead": "新生児のころは、おむつを1日10〜12枚、おしりふきは1日20〜30枚くらい使います。すぐサイズが変わるので、おむつは買いすぎないのがコツです。",
        "months": [],
        "guide": [
            ("おむつの枚数の目安", "新生児のころは1日10〜12枚、1か月で300枚以上使います。Sサイズのころは1日8〜10枚、Mサイズで7〜8枚くらいに減っていきます。新生児用は体重の増え方によって1か月ほどでサイズアウトする子も多いので、出産前は1〜2パックにして、合うメーカーが分かってから箱買いするのがおすすめです。"),
            ("ミルクの量の目安", "ミルクだけで育てる場合、800gの缶は月齢によって約1〜2週間でなくなります。母乳と混合なら、その半分くらいのペースです。詰め替え用（袋）なら空き缶を使い回せます。100gあたりの値段は缶と比べてから選んでください。"),
            ("調乳と保存の注意", "粉ミルクは、一度沸かして70℃以上に保ったお湯で溶かし、人肌に冷ましてから飲ませます。作ったミルクは2時間以内に飲み切り、残りは捨ててください。液体ミルクは常温で保存でき、開封したらすぐに使い切ります。体重の増え方やミルクの量で気になることがあれば、健診や小児科で相談してください。"),
        ],
        "faq": [
            ("出産前に用意するおむつは？", "新生児用のテープタイプを1〜2パック（60〜140枚ほど）が目安です。メーカーによって肌に合う・合わないがあるので、最初から箱買いしないほうが安心です。"),
            ("粉ミルクと液体ミルクはどちらが安い？", "100mlあたりで比べると粉ミルクのほうがかなり安いです。液体ミルクは調乳がいらず、外出や夜中、災害時の備えに便利なので、ふだんは粉ミルク、いざという時用に液体ミルクを少し置いておく使い分けが多いです。"),
        ],
        "items": [
            ("diaper-tape-nb", "新生児用は1か月ほどでサイズアウトする子も多い。1〜2パックから"),
            ("diaper-tape-s", "体重5kg前後から。新生児用の次に使う"),
            ("baby-wipes", "サイズに関係なく長く使えるので、箱買いしても無駄になりにくい"),
            ("baby-formula", "缶の大きさで100gあたりが変わる。詰め替え用（袋）も安い"),
            ("liquid-milk", "外出や夜中に便利。常温保存できるので備えにも"),
        ],
    },
]


HUBS = [
    {
        "slug": "diaper", "hub": True,
        "short": "紙おむつ サイズ別",
        "title": "紙おむつの最安値 サイズ別比較（新生児〜BIGより大・テープ／パンツ）",
        "desc": "楽天市場の紙おむつを、新生児・S・M（テープ）とM・L・BIG・BIGより大（パンツ）のサイズ別に1枚あたり単価で比較。メリーズ・パンパース・ムーニー・グーン・マミーポコをまとめて毎日更新。",
        "lead": "紙おむつはメーカーより「サイズ」と「入数」で1枚あたりの値段が大きく変わります。今のサイズの最安を確認して、次のサイズはサイズアウトが近づいてからまとめ買いするのが無駄のない買い方です。上の倍率を選ぶとポイント込みの実質価格で表示されます。",
        "months": [],
        "guide": [
            ("サイズの目安（体重）", "メーカーで少しずつ違いますが、テープは新生児用が5kgまで、Sが4〜8kg、Mが6〜11kgくらい。パンツはMが6〜12kg、Lが9〜14kg、BIGが12〜22kg、BIGより大が13〜15kg以上くらいが目安です。体重の範囲が重なるところは、太ももやおなかまわりがきつくなってきたら次のサイズに上げてください。"),
            ("テープからパンツに替える時期", "寝返りやはいはいで動くようになり、寝かせたままテープを留めにくくなったら替えどきです。生後6か月前後、Mサイズのころに切り替える家庭が多いです。夜だけテープ、昼はパンツという使い分けもあります。"),
            ("まとめ買いのコツ", "ケース（3〜4パック）がいつも安いとは限らないので、1枚あたりで比べてください。成長が早い時期はサイズアウトで余ることもあります。新生児用とSは1〜2パックずつ、M以降は1か月分くらいを目安にすると失敗が少なくなります。余った未開封のおむつは、フリマアプリや寄付で使ってもらえることもあります。"),
        ],
        "faq": [
            ("紙おむつは1か月に何枚使う？", "新生児のころは1日10〜12枚で月300枚以上、Sサイズで1日8〜10枚、M以降は1日5〜7枚くらいに減っていきます。月齢やうんちの回数で変わるので、目安として考えてください。"),
            ("いちばん安いメーカーはどれ？", "サイズと入数で入れ替わるので一概には言えません。このページは毎日、サイズごとに楽天市場の1枚あたり最安を並べ替えています。各サイズの「ランキングをすべて見る」から、メーカー別の最安も確認できます。"),
        ],
        "items": [
            ("diaper-tape-nb", "新生児用は1か月ほどでサイズアウトする子も多い。1〜2パックから"),
            ("diaper-tape-s", "体重4kgくらいから。テープのいちばん長く使うサイズの1つ"),
            ("diaper-tape-m", "寝返り前の子や、夜だけテープ派に"),
            ("diaper-pants-m", "動きが活発になったら。パンツの中でいちばん売れているサイズ"),
            ("diaper-pants-l", "トイレトレーニング前後まで長く使う。ケース買い向き"),
            ("diaper-pants-big", "BIGは入数が少なめで、1枚あたりの差が開きやすい"),
            ("diaper-pants-xbig", "取り扱いが少ないサイズ。安い出品を見つけたら早めに"),
        ],
    },
    {
        "slug": "toilet-paper", "hub": True,
        "short": "トイレットペーパー",
        "title": "トイレットペーパーの最安値 シングル・ダブル比較（100mあたり）",
        "desc": "楽天市場のトイレットペーパーをシングル・ダブル別に、100mあたりの安い順で比較。ロール数ではなく長さで比べるので、2倍巻き・3倍巻きなどの長巻きとまとめ買いのどちらが得かが分かります。送料込みかどうかも表示。毎日更新。",
        "lead": "トイレットペーパーはロール数より「長さ（m）」で比べると、長巻きや大容量のどれが本当に安いかが分かります。シングルとダブルは紙の量が違うので、別々に比べています。",
        "months": [],
        "guide": [
            ("シングルとダブル、どちらが得？", "同じ長さならシングルのほうが安く、1ロールも長く巻かれています。ダブルは2枚重ねでやわらかく、1回に使う長さが短くなりがちです。使う長さはシングルがダブルの約1.5倍と言われるので、上の表の100mあたりをそのまま比べず、使い方に合わせて選んでください。"),
            ("長巻き（1.5倍・2倍・3倍）の選び方", "長巻きは交換の手間と収納場所が減り、100mあたりも安くなりやすいです。芯なしや超長巻きはホルダーに入るかどうか（直径）を確認してから選んでください。"),
            ("まとめ買いの目安", "4人家族で月に12ロール（シングル）〜16ロール（ダブル）くらいが目安です。48〜96ロールのケース買いは安いぶん、段ボールが大きいので置き場所を確認してください。"),
            # 2026-12-13 検索流入の強化（本人了承）: 一般的な事実と計算だけ
            ("1年でどれくらい差が出る？", "シングル60mを月12ロール使う家なら、1年で約8,600m使います。100mあたり5円の差なら1年で約430円、10円の差なら約860円です。上の表の「最安」と「相場」の差に当てはめると、自分の家での差が分かります。"),
            ("芯なしトイレットペーパーとは", "芯がないぶん紙が詰まっていて、1ロールが標準の2倍前後の長さのものが多いです。交換の回数とゴミ（芯）が減りますが、ホルダーによっては入らないことがあるので直径を確認してください。"),
            ("送料と置き場所", "トイレットペーパーはかさばるので、送料別の商品は送料を足すと100mあたりが大きく上がります。ケース買いは送料無料のことが多いですが、段ボールが大きいので収納場所も考えて選んでください。"),
            ("備えとしてのストック", "災害などで物流が止まったときのために、1か月分くらいのストックがすすめられています。ふだん使う分に少し足して買い、古いものから使っていくと無駄がありません。"),
        ],
        "faq": [
            ("トイレットペーパー1ロールは何m？", "標準はシングル60m前後、ダブル25〜30m前後です。1.5倍・2倍などの長巻きはその倍数の長さで、このページでは長さを合計して100mあたりで比べています。"),
            ("再生紙とパルプ100%の違いは？", "再生紙（古紙）は安く、パルプ100%は白くてやわらかい傾向です。値段の差は100mあたりで数円〜十数円なので、上の表の各ランキングで確認できます。"),
            ("12ロール入りは何日もつ？", "1人なら1か月前後、4人家族なら1〜2週間くらいが目安です（使い方で大きく変わります）。長巻きなら同じロール数でも長くもちます。"),
            ("シングルとダブル、100mあたりで比べていい？", "ダブルは2枚重ねなので、同じ100mでも紙の量は2倍です。1回に使う長さも違うので、このページではシングル同士・ダブル同士で比べています。"),
            ("2倍巻きは本当に得？", "2倍巻きは1ロールの長さが2倍なので、ロール数が半分でも同じ量です。100mあたりで比べると、標準の長さより安いことが多く、交換の手間も減ります。"),
        ],
        "items": [
            ("toilet-paper-single", "1ロールが長く、100mあたりは安い"),
            ("toilet-paper-double", "2枚重ねでやわらかい。長巻きを選ぶと交換が減る"),
        ],
    },
    {
        "slug": "napkin", "hub": True,
        "short": "生理用ナプキン",
        "title": "生理用ナプキンの最安値 昼用・夜用比較（1枚あたり）",
        "desc": "楽天市場の生理用ナプキンを昼用・夜用別に、1枚あたりの安い順で比較。ソフィ・ロリエ・エリス・センターインのまとめ買いなど、枚数の違う商品も同じ基準で比べられます。毎日更新。",
        "lead": "ナプキンは、夜用のほうが昼用より1枚あたりの値段が高めです。昼用と夜用を分けて、それぞれ1枚あたりで選ぶと無駄がありません。",
        "months": [],
        "guide": [
            ("昼用と夜用の使い分け", "昼用は20〜25cmくらい、夜用は29〜42cmくらいの長さです。多い日の昼に夜用を使うと安心ですが、1枚あたりは高くなります。量の少ない日は昼用の羽なしなど、安い種類に替えると節約になります。"),
            ("まとめ買いのコツ", "1袋よりケース（3〜6袋）のほうが安いとは限らないので、1枚あたりで比べてください。肌に合う商品が決まってからまとめ買いにすると失敗がありません。"),
        ],
        "faq": [
            ("1回の生理でナプキンは何枚使う？", "昼用は1日4〜6枚、夜用は1日1〜2枚、1回の生理で合計20〜30枚くらいが目安です。量や日数で変わるので、目安として考えてください。"),
            ("肌がかぶれやすいときは？", "表面がコットンの商品や、香料を使っていない商品が向いています。かぶれやかゆみが続くときは皮膚科や婦人科で相談してください。"),
        ],
        "items": [
            ("sanitary-napkin", "毎日使う昼用。1枚あたりの値段で選ぶ"),
            ("sanitary-napkin-night", "夜用は1枚あたりが高め。必要な枚数だけ"),
        ],
    },
    {
        "slug": "pet-sheets", "hub": True,
        "short": "ペットシーツ",
        "title": "ペットシーツの最安値 レギュラー・ワイド比較（1枚あたり）",
        "desc": "楽天市場のペットシーツをレギュラー・ワイド別に、1枚あたりの安い順で比較。値段を枚数で割って並べているので、薄型や大容量のまとめ買いが本当に得かがすぐ分かります。サイズや厚さの選び方の目安つき。毎日更新。",
        "lead": "ペットシーツはサイズで1枚あたりの値段が倍ほど違います。犬の体格に合うサイズの中で、薄型か厚型か、何枚入りかを比べるのが安く買うコツです。",
        "months": [],
        "guide": [
            ("サイズの選び方", "レギュラー（約45×33cm）は小型犬・猫、ワイド（約45×60cm）は小型〜中型犬が目安です。はみ出しやすい子はワイドにすると、床の掃除や交換の手間が減ります。"),
            ("薄型と厚型", "薄型は安くて収納しやすい一方、1回で替える前提です。厚型は1枚あたり高いですが、数回使えれば1日あたりは下がります。何回で替えるかで比べてください。"),
        ],
        "faq": [
            ("ペットシーツは1日何枚使う？", "小型犬で1日2〜4枚くらいが目安です。月に100枚前後使うなら、枚数の多いケース買いも候補です。1枚あたりの値段で比べてください。"),
            ("レギュラーを2枚並べるのとワイド1枚、どちらが安い？", "1枚あたりの値段がレギュラーの2倍より安いワイドなら、ワイドのほうが得です。上の表で両方の最安を比べてください。"),
        ],
        "items": [
            ("pet-sheet", "小型犬・猫向け。大容量ほど1枚が安い"),
            ("pet-sheet-wide", "はみ出しやすい子に。レギュラー2枚分と比べて選ぶ"),
        ],
    },
    {
        "slug": "contact-lens", "hub": True,
        "short": "コンタクトレンズ",
        "title": "コンタクトレンズの最安値 ワンデー・2week比較（1枚あたり）",
        "desc": "楽天市場のワンデー（1day）と2weekのコンタクトレンズを、1枚あたりの安い順で比較。アキュビュー・デイリーズ・バイオトゥルーなど、箱数や枚数の違う商品も同じ基準で並べて、最安と相場が分かります。毎日更新。",
        "lead": "ワンデーと2weekは1枚あたりの値段の桁が違いますが、使う日数も違います。1日あたりの費用に直して比べると、自分に合う種類が選びやすくなります。",
        "months": [],
        "guide": [
            ("1日あたりの費用で比べる", "ワンデーは1日に左右2枚、2weekは2枚を14日使います。2weekは1枚あたりが高くても1日あたりは安く、そのぶんケア用品（洗浄液）の費用がかかります。"),
            ("買う前に確認すること", "度数・BC（ベースカーブ）・DIA（直径）は眼科の処方に合わせてください。初めての人や度数が変わった人は、眼科で検査を受けてから購入してください。"),
            ("1年でどれくらい使う？", "両目で毎日使うと、ワンデーは1年で730枚、2weekは約52枚です。ワンデーは1枚10円違うだけで、1年で約7,300円の差になります。"),
            ("使う日数が少ないならワンデー", "2weekは開けてから2週間で交換するので、週2〜3日しか使わなくても枚数は減りません。ワンデーは使った日だけ減ります。毎日ではない人は、自分が使う日数で1か月分を計算して比べてください。"),
            ("箱数と送料を見る", "1箱だけだと送料が別にかかる店があります。度数が変わらない人は数か月分をまとめると1枚あたりが下がりやすい一方、度数が変わると使えなくなります。使用期限と次の検査の時期も考えて箱数を決めてください。"),
        ],
        "faq": [
            ("ワンデーと2week、1か月でいくら違う？", "ワンデーは1か月に約60枚、2weekは約4枚使います。上の表の1枚あたりの最安にそれぞれの枚数を掛けると、1か月の費用の目安になります（2weekは洗浄液代が別にかかります）。"),
            ("通販で買っても大丈夫？", "処方された度数・BC・DIAどおりのレンズなら通販でも同じものが届きます。目の痛み・充血があるときは使用をやめて眼科を受診してください。"),
            ("ワンデー30枚入りは何日分？", "両目で使うと1日2枚なので15日分です。左右の度数が違う場合は、左右それぞれ1箱ずつ（計60枚）で30日分です。"),
            ("2week 6枚入りは何日分？", "両目で使うと約6週間分です。左右の度数が違う場合は、左右それぞれ1箱ずつで約12週間分です。"),
        ],
        "items": [
            ("contact-1day", "毎日新しいレンズ。ケア用品がいらない"),
            ("contact-2week", "1日あたりは安い。洗浄液の費用もふくめて比べる"),
        ],
    },
    {
        "slug": "brush-head", "hub": True,
        "short": "電動歯ブラシ 替えブラシ",
        "title": "電動歯ブラシ 替えブラシの最安値 ソニッケアー・オーラルB比較（1本あたり）",
        "desc": "楽天市場のソニッケアーとブラウン オーラルBの替えブラシを、1本あたりの安い順で比較。純正品と互換品の違い、交換時期の目安、HX6014やEB20など型番での確認のしかたも分かります。毎日更新。",
        "lead": "替えブラシは純正と互換品で1本あたりの値段が数倍違います。本体のメーカー・型番に合うものの中で、純正か互換品かを決めてから比べると選びやすくなります。",
        "months": [],
        "guide": [
            ("純正と互換品の違い", "互換品は純正の数分の1の値段ですが、毛の品質や耐久性は製品ごとに差があります。レビューの数と評価を見て選ぶと失敗が少なくなります。"),
            ("交換の目安", "どちらのメーカーも約3か月での交換が推奨されています。1年で4本使うので、1本あたりの差が年間の差になります。"),
        ],
        "faq": [
            ("ソニッケアーとオーラルBの替えブラシは共用できる？", "取り付け部分の形が違うので共用できません。お使いの本体のメーカーのランキングから選んでください。"),
            ("互換品を使っても大丈夫？", "取り付けられれば使えますが、メーカーの保証は純正品が前提です。歯ぐきが弱い人は、やわらかめの純正品から試すと安心です。"),
        ],
        "items": [
            ("sonicare-brush-head", "ソニッケアー用。型番（HX6014など）で形を確認"),
            ("oralb-brush-head", "オーラルB用。EB17・EB20などの型番で確認"),
        ],
    },
    {
        "slug": "protein-powder", "hub": True,
        "short": "プロテイン",
        "title": "プロテインの最安値 ホエイ・ソイ比較（100gあたり）",
        "desc": "楽天市場のプロテインをホエイ・ソイ別に、100gあたりの安い順で比較。ホエイとソイの違い、たんぱく質の含有率で比べる方法、1日に飲む量の目安、1kgと3kg・5kgの大袋はどちらを選ぶかも解説。毎日更新。",
        "lead": "プロテインはホエイ（牛乳由来）とソイ（大豆由来）で値段も飲みやすさも違います。100gあたりの値段に加えて、たんぱく質の含有率も見ると本当のコスパが分かります。",
        "months": [],
        "guide": [
            ("ホエイとソイの違い", "ホエイは吸収が早く、運動のあとに向いています。ソイは吸収がゆっくりで腹持ちがよく、乳製品でお腹をこわしやすい人にも向いています。"),
            ("たんぱく質あたりで比べる", "同じ100gでも、たんぱく質の含有率は70〜90%くらいまで差があります。100gあたりの値段を含有率で割ると、たんぱく質1gあたりの値段で比べられます。"),
        ],
        "faq": [
            ("プロテインは1日どれくらい飲む？", "1回20〜30g、1日1〜2回が一般的です。1kgの袋で1か月ほどが目安です。腎臓の病気がある人は医師に相談してください。"),
            ("大容量の袋は得？", "3kg・5kgの大袋がいつも安いとは限りません。味が合わないと飲み切れないので、初めての味は1kg以下で試してからにすると失敗がありません。"),
        ],
        "items": [
            ("protein", "ホエイ。運動のあとに。大袋も100gあたりで比べて"),
            ("protein-soy", "ソイ。腹持ちがよく、乳製品が苦手な人にも"),
        ],
    },
]
HUB_OF = {sl: h for h in HUBS for sl, _ in h["items"]}  # ジャンル → まとめページ


def furusato_year(updated):
    """ふるさと納税の控除の年の案内。1/1〜9/30だけ {year, short, onestop} を返す（2026-12-30 本人了承）。10〜12月は空で、これまでの「今年の控除は12/31まで」のまま。
    onestop は前年分のワンストップ特例の案内で、1/10まで→締め切り後（3/15まで）→それ以降は出さない"""
    y, md = int(updated[:4]), updated[5:10]
    if md >= "10-01":
        return {}
    onestop = (f"{y - 1}年分でワンストップ特例を使う場合は、申請書が{y}年1月10日までに寄付先の自治体へ届くように送ります。" if md <= "01-10" else
               f"{y - 1}年分のワンストップ特例の申請は{y}年1月10日で締め切られました。間に合わなかった分は、確定申告をすると控除を受けられます。" if md <= "03-15" else "")
    return {"year": y, "short": f"{y}年分の控除は{y}年12月31日の寄付まで。", "onestop": onestop}


def by_season(f, updated):
    """ふるさと納税の特集の文を、1〜9月は「今年の控除は12/31まで」から年明け用に替える。ほかの特集・10〜12月はそのまま"""
    t = furusato_year(updated) if f["slug"] == "tokushu-furusato" else {}
    if not t:
        return f
    y = t["year"]
    guide = [(h, x) if h != "年末の注意点" else
             ("いま寄付すると何年分？",
              f"{y}年分の控除の対象になります（{y}年12月31日までに決済が終わった寄付）。{y - 1}年12月31日までに決済が終わった寄付は、返礼品が年明けに届いても{y - 1}年分です。{t['onestop']}"
              "控除の上限額は年収や家族構成で変わるので、楽天ふるさと納税のシミュレーターなどで確認してください。") for h, x in f["guide"]]
    return dict(f, lead=f["lead"].replace("今年の控除に入るのは12月31日までの寄付です。", f"いま寄付すると{y}年分の控除になります（{y}年12月31日の寄付まで）。"), guide=guide,
                items=[(sl, why.replace("年末年始に届くかは返礼品ページで確認", "届く時期は返礼品ページで確認")) for sl, why in f["items"]])


def event_band(f, cls):
    """開催期間の帯。表示はブラウザの現在時刻で切り替える（ビルドは1日1回なので）"""
    ev = f.get("event")
    if not ev:
        return ""
    from datetime import datetime
    if datetime.fromisoformat(ev["e"]) < datetime.now().astimezone():
        return ""
    e = html.escape
    return (f"<span class='{cls}' data-evs='{ev['s']}' data-eve='{ev['e']}' data-pre='{e(ev['name'] + ' ' + ev['pre'])}' "
            f"data-on='{e('開催中：' + ev['name'] + ' ' + ev['on'])}'>{e(ev['name'] + ' ' + ev['pre'])}</span>")


EVENT_JS = ("<script>[].forEach.call(document.querySelectorAll('[data-evs]'),function(x){var n=Date.now();"
            "if(n>Date.parse(x.dataset.eve)){x.remove();return}if(n>=Date.parse(x.dataset.evs)){x.textContent=x.dataset.on;x.className+=' on'}});</script>")


def _today():
    from datetime import datetime, timedelta, timezone
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")


def active(month, day=None):
    """今月の特集を先に、それ以外を後ろに"""
    return sorted([newyear.live(f, day or _today()) for f in FEATURES], key=lambda f: (not event_band(f, ""), month not in f["months"],
                                           f["slug"] == "tokushu-furusato" and month not in f["months"]))  # 年明けのふるさと納税はいちばん後ろ


def event_over(f):
    """終わったセールの特集（2026-12-18 本人了承: トップの案内から外す。次回の event の日付を入れると自動で戻る。ページは残す）"""
    return f["slug"] == "tokushu-supersale" and not event_band(f, "")


def event_strip(day=None):
    """開催中のセールの細い帯（トップの検索欄の下）。終わると自動で消える（ビルド時と、見ている人のブラウザの時刻の両方で判定）"""
    from datetime import datetime
    out = ""
    for f in (newyear.live(f, day or _today()) for f in FEATURES):
        ev = f.get("event")
        if not ev or not ev.get("note") or not event_band(f, ""):
            continue
        if datetime.fromisoformat(ev["s"]) > datetime.now().astimezone():
            continue
        out += (f"<aside class=evs data-evend='{ev['e']}'><b>開催中：{html.escape(ev['name'])}（{html.escape(ev['on'])}）</b> "
                f"<span>{html.escape(ev['note'])}</span> <a href='{f['slug']}.html'>{html.escape(ev.get('link', '買いだめ向きの日用品を見る →'))}</a></aside>")
    if not out:
        return ""
    return ("<style>.evs{border:1px solid var(--acc);border-radius:10px;padding:8px 12px;margin:10px 0;font-size:.85rem;line-height:1.6}"
            ".evs b{color:var(--acc)}.evs a{font-weight:700;color:inherit;white-space:nowrap}</style>" + out +
            "<script>[].forEach.call(document.querySelectorAll('[data-evend]'),function(x){if(Date.now()>Date.parse(x.dataset.evend))x.remove()});</script>")


def card_title(f, month):
    """トップのカードの題名。card_title_months の月だけ差し替える"""
    cm = f.get("card_title_months")
    if cm and month in cm[0]:
        return cm[1]
    return f.get("card_title") or f["title"]


def feature_cards(month, day=None):
    e = html.escape
    cards = "".join(
        f"<a class=fc href='{f['slug']}.html'>{'<span class=now>今月</span>' if month in f['months'] else ''}"
        f"<b>{e(f['short'])}</b><span>{e(card_title(f, month))}</span>{event_band(f, 'evb')}</a>" for f in active(month, day) if not event_over(f) and not (f.get("only_months") and month not in f["months"]))
    return ("<style>.tokushu{margin-top:22px;scroll-margin-top:120px}.fcs{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px}"
            ".fc{position:relative;display:grid;gap:2px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;color:inherit;text-decoration:none}"
            ".fc:hover{border-color:var(--acc)}.fc b{font-size:1.05rem}.fc span{font-size:.78rem;color:var(--mut);line-height:1.4}"
            ".fc .now{position:absolute;top:8px;right:8px;background:var(--acc);color:#fff;border-radius:6px;padding:0 6px;font-size:.68rem;font-weight:700}"
            ".fc .evb{margin-top:4px;border:1px solid var(--acc);color:var(--acc);border-radius:6px;padding:1px 6px;font-size:.72rem;font-weight:700;line-height:1.5}"
            ".fc .evb.on{background:var(--acc);color:#fff}</style>"
            f"<section class=tokushu id=tokushu><h2>特集</h2><div class=fcs>{cards}</div></section>" + (EVENT_JS if "data-evs" in cards else ""))


def render_feature(f, summary, by_slug, site, updated, short, per_text_of, drops=None):
    e, f = html.escape, newyear.live(by_season(f, updated), updated[:10])
    url = f"{site}{f['slug']}.html"
    blocks, n_items, toc = "", 0, ""
    for slug, why in f["items"]:
        c, s = by_slug.get(slug), summary.get(slug) or {}
        top = (s.get("top10") if f.get("hub") else None) or s.get("top3") or []
        if not c or not top or s.get("count", 0) < 5:  # 掲載5件未満（検索に載せないページ）は特集に出さない。増えれば自動で戻る
            continue
        n_items += len(top)
        per = per_text_of(c)
        d = 0 if per.startswith("1冊") or (s.get("unit_price") or 0) >= 1000 else 1  # 1000円以上（ふるさと納税の肉・海鮮など）は小数を出さない
        rows = "".join(
            f"<li class=pi><span class=rk>{i}</span><img src='{e(r['i'])}' alt='' loading=lazy width=64 height=64>"
            f"<div><a href='{e(r['u'])}' rel='sponsored noopener' target=_blank>{e(r['n'])}</a>"
            f"<p><b class=up data-u='{r['up']:.4f}' data-pt='{r.get('pt', 1)}' data-d='{d}'>{r['up']:,.{d}f}円</b><small>/{e(per)}</small>"
            f" ・ {r['p']:,}円{'（送料込み）' if r.get('fs') else ''}</p></div></li>"
            for i, r in enumerate(top, 1))
        toc += f"<a href='#{slug}'>{e(short(c))}</a>"
        blocks += (f"<section id='{slug}'><h2>{e(short(c))}<small>{e(per)}の安い順</small></h2><p class=why>{e(why)}</p>"
                   f"<ol class=list>{rows}</ol><p class=all><a href='{slug}.html'>{e(short(c))}のランキングをすべて見る（{s.get('count', 0)}件）→</a></p></section>")
    if f.get("hub"):  # まとめページ: 種類・サイズ別の最安と相場を1つの表で比べる（ここにしかない内容）
        trs = ""
        for slug, _ in f["items"]:
            c, s = by_slug.get(slug), summary.get(slug) or {}
            if not c or not s:
                continue
            d = 0 if per_text_of(c).startswith("1冊") else 1
            med = f"{s['med']:,.{d}f}円" if s.get("med") else "—"
            cp = s.get("cospa")
            cpt = (f"<a href='{e(cp['u'])}' rel='sponsored noopener' target=_blank>{cp['up']:,.{d}f}円</a><small>★{cp['rt']:.1f}</small>"
                   if cp else "—")
            trs += (f"<tr><th><a href='#{slug}'>{e(short(c))}</a></th><td><b>{s['unit_price']:,.{d}f}円</b></td><td>{cpt}</td><td>{med}</td>"
                    f"<td>{s.get('count', 0)}件</td></tr>")
        if trs:
            c0 = by_slug.get(f["items"][0][0])
            toc = (f"<table class=cmp><caption>種類別の最安と相場（{e(per_text_of(c0))}・{e(updated[5:10].replace('-', '/'))}時点）</caption>"
                   f"<thead><tr><th>種類</th><th>最安</th><th>コスパ最強<small>（★4.3以上で最安）</small></th><th>相場</th><th>掲載</th></tr></thead><tbody>{trs}</tbody></table>") + toc
    if f.get("newyear"):  # 初売り版（2026-12-31〜2027-01-15）: ポイントの表と、年末より安くなった商品を先頭に
        day = updated[:10]
        pt = newyear.points_html(day)
        blocks = pt + newyear.drops_html(day, drops, by_slug, short, per_text_of) + blocks
        toc = "<a href='#down'>年末より安くなった物</a>" + ("<a href='#coupon'>クーポンの案内がある物</a>" if drops and len(drops.coupons.rows) >= 3 else "") + ("<a href='#points'>何倍になる？</a>" if pt else "") + toc
    if f.get("report") and not f.get("newyear"):  # 関連する調査記事へのリンク（例: 終わったセールの結果）
        toc = f"<p class=all><a href='{e(f['report'][0])}.html'>{e(f['report'][1])}→</a></p>" + toc
    guide = "".join(f"<h3>{e(h)}</h3><p>{e(t)}</p>" for h, t in f.get("guide", []))
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in f.get("faq", []))
    extra = (f"<section class=guide><h2>知っておきたいこと</h2>{guide}</section>" if guide else "") + \
            (f"<section class=faq><h2>よくある質問</h2>{faq}</section>" if faq else "")
    others = "".join(f"<a href='{o['slug']}.html'>{e(o['title'])}</a>" for o in (HUBS if f.get("hub") else [newyear.live(x, updated[:10]) for x in FEATURES]) if o["slug"] != f["slug"])
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "TANKA", "item": site},
        {"@type": "ListItem", "position": 2, "name": f["title"], "item": url}]}]
    if f.get("faq"):
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in f["faq"]]})
    ld = json.dumps(lds, ensure_ascii=False)
    robots = "" if n_items >= 6 else "<meta name=robots content=noindex>"
    return (PAGE.replace("@@TITLE@@", e(f["title"] + "｜TANKA")).replace("@@DESC@@", e(f["desc"])).replace("@@URL@@", e(url))
            .replace("@@ROBOTS@@", robots).replace("@@LD@@", ld).replace("@@H1@@", e(f["title"])).replace("@@LEAD@@", e(f["lead"]))
            .replace("@@EVENT@@", (f"<p>{event_band(f, 'evp')}</p>" + EVENT_JS) if event_band(f, 'evp') else "")
            .replace("@@TOC@@", toc).replace("@@BLOCKS@@", blocks or "<p>集計中です。</p>").replace("@@OTHERS@@", others).replace("@@EXTRA@@", extra)
            .replace("@@UPDATED@@", e(updated[5:10].replace("-", "/") + " " + updated[11:]))
            .replace("@@CRUMB@@", "種類別まとめ" if f.get("hub") else "特集").replace("@@OTHERHEAD@@", "ほかのまとめ" if f.get("hub") else "ほかの特集"))


PAGE = """<!doctype html><html lang=ja><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>@@TITLE@@</title>
<meta name=description content="@@DESC@@">@@ROBOTS@@
<link rel=canonical href="@@URL@@">
<meta property="og:title" content="@@TITLE@@"><meta property="og:description" content="@@DESC@@">
<meta property="og:url" content="@@URL@@"><meta property="og:type" content="article"><meta name="twitter:card" content="summary">
<script type="application/ld+json">@@LD@@</script>
<style>:root{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--card:#f5f5f7;--line:#e3e3e8;--acc:#bf0000;--ok:#0a7d4f}
@media(prefers-color-scheme:dark){:root{--bg:#111;--fg:#f2f2f7;--mut:#a1a1a6;--card:#1c1c1e;--line:#333;--acc:#ff6b6b;--ok:#4cd38f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.7 system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:16px}a{color:inherit}h1{font-size:1.35rem;line-height:1.4;margin:.2em 0 .4em}
.mut{color:var(--mut);font-size:.85rem}.pr{font-size:.75rem;color:var(--mut)}
.spu{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px 12px;font-size:.85rem;margin:12px 0}
.spu select{font:inherit;padding:3px 6px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg)}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 4px}.toc a{border:1px solid var(--line);border-radius:999px;padding:3px 10px;text-decoration:none;font-size:.85rem;background:var(--card)}
section{scroll-margin-top:12px}h2{font-size:1.1rem;margin:1.8em 0 .2em}h2 small{font-weight:400;color:var(--mut);font-size:.78rem;margin-left:8px}
.why{margin:0 0 6px;color:var(--mut);font-size:.88rem}
.list{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.pi{display:flex;gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:8px 10px}
.pi img{width:64px;height:64px;object-fit:contain;background:#fff;border-radius:8px;flex:none}.pi div{min-width:0}
.pi a{font-size:.88rem;line-height:1.4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.pi p{margin:2px 0 0;font-size:.8rem;color:var(--mut)}.pi b{color:var(--acc);font-size:1.1rem}
.rk{flex:none;width:1.6em;height:1.6em;line-height:1.6em;text-align:center;border-radius:50%;background:var(--acc);color:#fff;font-size:.75rem;font-weight:700}
.all{margin:6px 0 0;font-size:.88rem}.all a{color:var(--ok);font-weight:600}
.others{display:grid;gap:6px;margin-top:8px}.others a{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px;text-decoration:none;font-size:.9rem}
.guide h3{font-size:.95rem;margin:1.2em 0 .2em}.guide p{margin:0;font-size:.92rem}
.faq details{border-bottom:1px solid var(--line);padding:8px 0}.faq summary{cursor:pointer;font-weight:600}.faq p{margin:.4em 0 0;font-size:.92rem}
.evp{display:inline-block;border:1px solid var(--acc);color:var(--acc);border-radius:8px;padding:2px 10px;font-weight:700;font-size:.92rem}.evp.on{background:var(--acc);color:#fff}
.cmp{width:100%;border-collapse:collapse;margin:12px 0;font-size:.88rem}.cmp caption{text-align:left;color:var(--mut);font-size:.8rem;margin-bottom:4px}
.tldr{background:var(--card);border-left:4px solid var(--acc);border-radius:8px;padding:8px 12px;margin:8px 0}
.cmp tfoot th,.cmp tfoot td{border-top:2px solid var(--fg)}.cmp small{display:block;font-size:.7rem;color:var(--mut);font-weight:400}.cmp th,.cmp td{border-bottom:1px solid var(--line);padding:6px 4px;text-align:right}.cmp th:first-child{text-align:left}.cmp td b{color:var(--acc)}
footer{margin-top:28px;color:var(--mut);font-size:.8rem}</style></head><body><main>
<p class=mut><a href="./">TANKA</a> › @@CRUMB@@</p>
<p class=pr>PR：楽天アフィリエイトを利用しています</p>
<h1>@@H1@@</h1>
@@EVENT@@<p>@@LEAD@@</p>
<div class=spu><label for=spu>楽天ポイント倍率（SPU）</label><select id=spu><option value=0>未設定</option></select><span id=spumsg class=mut></span></div>
<nav class=toc aria-label="目次">@@TOC@@</nav>
@@BLOCKS@@
@@EXTRA@@
<h2>@@OTHERHEAD@@</h2><div class=others>@@OTHERS@@</div>
<footer><p>価格は @@UPDATED@@ 時点で楽天市場から取得したものです。毎日自動で更新しています。購入前に商品ページで確認してください。</p>
<p><a href="./">トップへ戻る</a> ・ <a href="calc.html">単価計算ツール</a> ・ <a href="about.html">このサイトについて</a></p></footer>
</main>
<script>
(function(){
  var sel=document.getElementById('spu'), msg=document.getElementById('spumsg'), ups=[].slice.call(document.querySelectorAll('.up'));
  for(var k=1;k<=20;k++){var o=document.createElement('option');o.value=k;o.textContent=k+'倍';sel.appendChild(o);}
  function spu(v){
    ups.forEach(function(b){var u=+b.dataset.u, d=+b.dataset.d;
      if(v>0){b.textContent='実質'+(u*(1-(v+(+b.dataset.pt||1)-1)/110)).toLocaleString('ja-JP',{minimumFractionDigits:d,maximumFractionDigits:d})+'円';} else b.textContent=u.toLocaleString('ja-JP',{minimumFractionDigits:d,maximumFractionDigits:d})+'円';});
    msg.textContent=v>0?'ショップのポイントアップも足した実質価格です':'';
  }
  var saved=0; try{saved=+localStorage.getItem('tanka_spu')||0}catch(e){}
  if(saved){sel.value=saved; spu(saved);}
  sel.addEventListener('change',function(){var v=+sel.value; try{localStorage.setItem('tanka_spu',v)}catch(e){} spu(v);
    if(window.gtag) gtag('event','set_spu',{value:v});});
})();
</script></body></html>"""
