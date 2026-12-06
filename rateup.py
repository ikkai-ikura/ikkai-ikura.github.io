"""料率アップ商品の取り込み（2026-12-06 本人「いいよ」: 週1回、本人のChromeで楽天アフィリエイトの料率アップ検索を読み、
TANKAに載っている商品で料率アップ中のものを rateup.json に記録する。ROOMネタ帳の☀の選び方（報酬の目安）に使う）。
楽天の公開APIの affiliateRate には料率アップが入らない（倶知安町のトイレットペーパー: API 3% / 本人の料率 10%）。

使い方（9時のタスクが週1回）:
  1. python rateup.py js > 一時ファイル  … Chromeの楽天アフィリエイトのタブ（ログイン済み）で実行するJSを出す
  2. Claude in Chrome の javascript_tool でそのJSを実行（約1分）。結果は長くて切れるので window.__rateup に入る。
     `window.__rateup.slice(0, 800)`, `.slice(800, 1600)` … と len まで800字ずつ読み出し、つなげて一時ファイルに保存
  3. python rateup.py save 一時ファイル → rakuten_tool/rateup.json（公開されない場所）を書き換え → commit/push
TANKAの順位（単価の安い順）には使わない。紹介する商品の選び方だけに使う。"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "rateup.json"
JST = timezone(timedelta(hours=9))


def keywords():
    sys.path.insert(0, str(ROOT))
    import build
    kws = []
    for c in build.CATEGORIES:
        if c.get("manga"):
            continue
        for k in [c["keyword"]] + list(c.get("keywords") or [])[:1]:
            if k not in kws:
                kws.append(k)
    return kws


JS = r"""
const KW = __KW__;
const known = new Set(Object.keys(await (await fetch('https://tankahikaku.com/items_history.json?' + Date.now())).json()));
const hit = {};
let pages = 0, bad = 0;
async function one(k) {
  try {
    const h = await (await fetch('/search?v=2&sitem=' + encodeURIComponent(k) + '&g=&st=a&nitem=&rmin=5&rmax=20', {credentials: 'include'})).text();
    const d = new DOMParser().parseFromString(h, 'text/html');
    const sv = d.querySelector('search-view');
    if (!sv) { bad++; return; }
    const v = JSON.parse(sv.getAttribute(':search_results'));
    pages++;
    for (const o of v.data || []) {
      const code = o.shop_mng_id + ':' + o.code;
      const r = parseFloat(o.item_rate);
      if (known.has(code) && r >= 5) {
        const a = o.affiliate || {};
        hit[code] = [r, o.aflrate, (a.aflrate_end_time || '').slice(0, 10)];  // 出力が長いと切れるので名前は持たない
      }
    }
  } catch (e) { bad++; }
}
for (let i = 0; i < KW.length; i += 4) {
  await Promise.all(KW.slice(i, i + 4).map(one));
  await new Promise(r => setTimeout(r, 300));
}
window.__rateup = JSON.stringify({checked: KW.length, pages, bad, known: known.size, items: hit});
'len=' + window.__rateup.length + ' pages=' + pages + ' bad=' + bad + ' hits=' + Object.keys(hit).length
"""


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "js":
        sys.stdout.reconfigure(encoding="utf-8")
        print(JS.replace("__KW__", json.dumps(keywords(), ensure_ascii=False)).strip())
    elif cmd == "save":
        raw = Path(sys.argv[2]).read_text(encoding="utf-8").strip()
        data = json.loads(json.loads(raw) if raw.startswith('"') else raw)
        if not data.get("pages"):
            sys.exit("ページが読めていない（ログイン切れ？）。rateup.json は変えない")
        today = datetime.now(JST).strftime("%Y-%m-%d")
        items = {k: {"rate": v[0], "base": v[1], "end": v[2]} for k, v in data["items"].items() if not v[2] or v[2] >= today}
        OUT.write_text(json.dumps({"updated": today, "checked": data["checked"], "pages": data["pages"], "items": items},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"rateup.json: {len(items)}件（検索{data['pages']}ページ・失敗{data['bad']}）")
        for k, v in sorted(items.items(), key=lambda x: -x[1]["rate"])[:15]:
            print(f"  {v['rate']:>4}%（通常{v['base']}%・〜{v['end']}） {k}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
