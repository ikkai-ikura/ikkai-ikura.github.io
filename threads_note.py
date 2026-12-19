"""Threadsネタ帳（本人だけが使う。検索エンジンには載せない）。
2026-12-06 本人「Threadsもネタ帳あったほうが投稿しやすい」。
毎朝の評価タスクが書く 副業\\Threads投稿文\\YYYY-MM-DD.txt を読み、docs/threads.html（ボタンで本文コピー＋Threadsの投稿画面を開く）を作る。
使い方: python threads_note.py [YYYY-MM-DD]（省略時は今日）→ docs を commit/push。自動投稿はしない（投稿は本人が押す）。"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "Threads投稿文"
DOCS = ROOT / "docs"


def parse(txt):
    """投稿文ファイル → [{slot, text, url, image}]。【PR】の行から始まる段落を1投稿とみなす"""
    lines = txt.splitlines()
    # 【PR】=リンクつき投稿 / 【会話】=リンクもPRもない会話だけの投稿（2026-12-08〜。【会話】の行は本文に入れない）
    starts = [i for i, l in enumerate(lines) if l.strip() in ("【PR】", "【会話】")]
    posts = []
    for k, i in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(lines)
        body = []
        for l in lines[i + (lines[i].strip() == "【会話】"):end]:
            # 次の投稿の見出し（【夜（…）】など）・ROOM・返信の欄は本文に入れない（12/10 昼の末尾に夜の見出しが入っていた）
            if (l.strip() == "---" or l.startswith(("リプ欄に貼るURL", "リプに貼る続き")) or l.startswith("=====") or l.startswith("今日のROOM")
                    or re.match(r"【(追加・)?(朝|昼|夜)|【返信", l)):
                break
            body.append(l)
        block = lines[i:end]
        url = next((b.strip() for j, b in enumerate(block) if b.strip().startswith("http")
                    and any(x.startswith("リプ欄に貼るURL") for x in block[:j])), "")
        # 「リプに貼る続き:」の下の行（次の見出し・区切りまで）。夜の投稿の続きを自分のリプに貼る用（2026-12-21〜 本人OK）
        cont = []
        j0 = next((j for j, b in enumerate(block) if b.startswith("リプに貼る続き")), None)
        for b in block[j0 + 1:] if j0 is not None else []:
            if b.strip() == "---" or b.startswith(("【", "=====", "今日のROOM", "添付する画像", "リプ欄に貼るURL")):
                break
            cont.append(b)
        imgs = []
        for j, b in enumerate(block):
            if b.startswith("添付する画像"):
                for x in block[j + 1:]:  # 空行までの各行が画像のパス（複数枚＝ランキング画像）
                    if not x.strip() or not re.search(r"\.png$", x.strip()):
                        break
                    imgs.append(x.strip())
        prev = starts[k - 1] if k else 0
        head = next((l for l in reversed(lines[prev:i]) if re.match(r"【(追加・)?(朝|昼|夜)", l)), "")
        slot = re.sub(r"^【(追加・)?|】.*$", "", head) or ("朝（7〜8時）" if not k else f"{k + 1}本目")
        kind = re.sub(r"^【[^】]*】\s*", "", head) if head else "値下がり"
        posts.append({"slot": slot, "kind": kind, "text": "\n".join(body).strip(), "url": url, "images": imgs, "cont": "\n".join(cont).strip()})
    return posts


def parse_replies(txt):
    """「【返信の下書き】」の下の「・」で始まる行（人の投稿に返信する文。リンクは入れない）"""
    lines = txt.splitlines()
    i = next((n for n, l in enumerate(lines) if l.startswith("【返信の下書き")), None)
    if i is None:
        return []
    out = []
    for l in lines[i + 1:]:
        if l.startswith("・"):
            out.append(l[1:].strip())
        elif l.startswith("【") or l.startswith("====="):
            break
    return out


def parse_targets(txt):
    """「【返信先】」の下の「・URL ｜ 相談の要約 ｜ 返信文」の行（2026-12-08 本人OK「返信は半自動」。送るのは本人の手で）"""
    lines = txt.splitlines()
    i = next((n for n, l in enumerate(lines) if l.startswith("【返信先")), None)
    if i is None:
        return []
    out = []
    for l in lines[i + 1:]:
        if l.startswith("・"):
            parts = [x.strip() for x in l[1:].split("｜")]
            if len(parts) >= 3 and parts[0].startswith("https://www.threads."):
                out.append({"url": parts[0], "about": parts[1], "text": "｜".join(parts[2:])})
        elif l.startswith("【") or l.startswith("====="):
            break
    return out


def _account(url):
    m = re.search(r"/@([^/?#]+)", url)
    return m.group(1).lower() if m else ""


def used_targets(day):
    """前の日までのネタ帳に出した返信先の投稿URLとアカウント（2026-12-10 本人「前とかぶらないように」）"""
    urls, accts = set(), set()
    for f in SRC.glob("*.txt"):
        if f.stem >= day:
            continue
        for t in parse_targets(f.read_text(encoding="utf-8")):
            urls.add(t["url"].split("?")[0])
            accts.add(_account(t["url"]))
    accts.discard("")
    return urls, accts


def _when(slot):
    """朝にまとめて予約する前提の時刻（2026-12-10 本人「昼は12時、夜は21時で予約」）"""
    m = re.search(r"(\d{1,2}:\d{2})", slot)
    if m:  # 見出しに時刻があればそれを使う（2026-12-10〜 朝7:30・昼12:00・夜21:00・夜PR22:00）
        return re.sub(r"[（(].*$", "", slot) + f"：{m.group(1)}に予約"
    if "昼" in slot:
        return "昼：12:00に予約"
    if "夜" in slot:
        return "夜：21:00に予約"
    if "朝" in slot:
        return "朝：すぐ投稿"
    return slot


def render(day, posts, replies=(), targets=()):
    e = html.escape
    cards = []
    for n, p in enumerate(posts):
        img = ""
        if p.get("img_web"):
            img = (f"<p class=n>添付する画像 {len(p['img_web'])}枚（この順で。スマホは長押しで保存→Threadsで複数選んで添付）</p><div class=imgs>"
                   + "".join(f"<img src='{e(u)}' alt='' loading=lazy>" for u in p["img_web"]) + "</div>")
        intent = "https://www.threads.net/intent/post?text=" + quote(p["text"])
        cards.append(
            f"<li class=c data-id='{e(day)}-{n}'><p class=w>{e(_when(p['slot']))}・{e(p['kind'])}</p>"
            f"<textarea rows=9 readonly>{e(p['text'])}</textarea>{img}"
            f"<p class=b><a class=go href='{e(intent)}' target=_blank rel=noopener>Threadsの投稿画面を開く（本文入り）</a>"
            f"<button type=button class=cp data-t='{e(p['text'])}'>本文だけコピー</button></p>"
            + (f"<p class=b><span class=n>投稿したら、自分の投稿にリプでURLを貼る：</span>"
               f"<button type=button class=cp data-t='{e(p['url'])}'>リプ用URLをコピー</button></p>" if p["url"] else "")
            + (f"<p class=n>投稿が出たら、自分の投稿にリプでこの続きを貼る：</p><textarea rows=4 readonly>{e(p['cont'])}</textarea>"
               f"<p class=b><button type=button class=cp data-t='{e(p['cont'])}'>続きをコピー</button></p>" if p.get("cont") else "")
            + "<p class=b><label><input type=checkbox class=dn> 投稿した</label>"
            + ("<label><input type=checkbox class=dn2> リプにURL貼った</label>" if p["url"] else "<label><input type=checkbox class=dn2> リプに続きを貼った</label>" if p.get("cont") else "") + "</p></li>")
    return f"""<!doctype html><html lang=ja><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Threadsネタ帳（非公開）｜TANKA</title><meta name=robots content="noindex,nofollow">
<style>:root{{--bg:#fff;--fg:#1d1d1f;--mut:#6e6e73;--card:#f5f5f7;--line:#e3e3e8;--acc:#bf0000}}
@media(prefers-color-scheme:dark){{:root{{--bg:#111;--fg:#f2f2f7;--mut:#a1a1a6;--card:#1c1c1e;--line:#333;--acc:#ff6b6b}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,sans-serif}}
main{{max-width:760px;margin:auto;padding:16px}}h1{{font-size:1.3rem;margin:.2em 0}}.mut,.n{{color:var(--mut);font-size:.85rem}}
ol{{list-style:none;padding:0;display:grid;gap:14px}}.c{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px}}
textarea{{width:100%;font:inherit;font-size:.88rem;border:1px solid var(--line);border-radius:8px;padding:8px;background:var(--bg);color:var(--fg)}}
.imgs{{display:flex;gap:8px;overflow-x:auto}}.imgs img{{width:46%;min-width:150px;border-radius:8px;border:1px solid var(--line)}}
.b{{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:8px 0 0;font-size:.9rem}}
.go{{font-weight:700;padding:9px 14px;border-radius:8px;background:var(--acc);color:#fff;text-decoration:none}}
.cp{{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);cursor:pointer}}
.w{{margin:0 0 6px;font-weight:700;color:var(--acc)}}.c.done{{opacity:.5}}</style></head><body><main>
<h1>Threads ネタ帳</h1>
<p class=mut>あなた専用のページです（検索エンジンには載せていません）。{e(day)} の投稿 {len(posts)}本。毎朝の作業で入れ替わります。</p>
<p class=mut>使い方：①「Threadsの投稿画面を開く」を押す（本文が入った状態で開きます。入っていなければ「本文だけコピー」→貼り付け）② 画像があれば添付 ③ 投稿
④ 自分の投稿に返信で「リプ用URLをコピー」したURLを貼る。【PR】とタグは本文に入っています。</p>
<p class=mut>朝にまとめて予約：各投稿の見出しの時刻（昼<b>12:00</b>・夜<b>21:00</b>、火・金だけ夜PR<b>22:00</b>）を、投稿画面の「…」→「予約」で選ぶ（時刻はリンクでは入れられません）。【PR】の投稿だけは、出たあと（22時すぎ）に自分の投稿へリプでURLを貼る。</p>
<ol>{''.join(cards) or '<li class=c>今日の投稿文はまだありません</li>'}</ol>
{"" if not targets else "<h2 style='font-size:1.1rem'>今日の返信先（相談している人へ）</h2><p class=mut>①「返信文をコピー」②「投稿を開く」③ 返信欄に貼って、相手に合わせて一言直して送る。送るかどうかはあなたが決めてください（合わないと思ったら飛ばしてOK）。リンクは貼らない。</p><ol>" + "".join(f"<li class=c data-id='{e(day)}-t{n}'><p class=w>{e(t['about'])}</p><textarea rows=4 readonly>{e(t['text'])}</textarea><p class=b><button type=button class=cp data-t='{e(t['text'])}'>返信文をコピー</button><a class=go href='{e(t['url'])}' target=_blank rel='noopener noreferrer'>投稿を開く</a><label><input type=checkbox class=dn> 返信した</label></p></li>" for n, t in enumerate(targets)) + "</ol>"}
{"" if not replies else "<h2 style='font-size:1.1rem'>返信の下書き（人の投稿にコメントする用）</h2><p class=mut>「ふるさと納税」「節約」で伸びている投稿に、役に立つ返信をつけると見てもらえます。リンクは貼らない（プロフィールから来てもらう）。1日5〜10件が目安。投稿の内容に合わせて言い回しを少し変えてください。</p><ol>" + "".join(f"<li class=c data-id='{e(day)}-r{n}'><textarea rows=3 readonly>{e(r)}</textarea><p class=b><button type=button class=cp data-t='{e(r)}'>コピー</button><label><input type=checkbox class=dn> 使った</label></p></li>" for n, r in enumerate(replies)) + "</ol>"}
</main>
<script>
(function(){{
  var KEY='tanka_threads_done'; var done={{}}; try{{done=JSON.parse(localStorage.getItem(KEY)||'{{}}')}}catch(e){{}}
  function save(){{try{{localStorage.setItem(KEY,JSON.stringify(done))}}catch(e){{}}}}
  [].forEach.call(document.querySelectorAll('.c[data-id]'),function(li){{
    var id=li.dataset.id;
    [['.dn',''],['.dn2','r']].forEach(function(p){{var cb=li.querySelector(p[0]);if(!cb)return;
      if(done[id+p[1]]){{cb.checked=true}} cb.addEventListener('change',function(){{done[id+p[1]]=cb.checked;save();li.classList.toggle('done',!!(done[id]&&(done[id+'r']||!li.querySelector('.dn2'))))}});}});
    li.classList.toggle('done',!!(done[id]&&(done[id+'r']||!li.querySelector('.dn2'))));
    [].forEach.call(li.querySelectorAll('.cp'),function(b){{b.addEventListener('click',function(){{var t=b.dataset.t,l=b.textContent;
      (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(function(){{var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove()}})
      .then(function(){{b.textContent='コピーしました';setTimeout(function(){{b.textContent=l}},1500)}})}})}});
  }});
}})();
</script></body></html>"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    day = args[0] if args else date.today().isoformat()
    used_urls, used_accts = used_targets(day)
    if "--used" in sys.argv:  # 返信先を選ぶ前に、過去に出したアカウントを確認する用
        print(f"過去の返信先 {len(used_urls)}件 / アカウント: " + " ".join(sorted(used_accts)))
        return
    src = SRC / f"{day}.txt"
    txt = src.read_text(encoding="utf-8") if src.exists() else ""
    posts = parse(txt)
    replies = parse_replies(txt)
    targets = parse_targets(txt)
    dup = [t for t in targets if t["url"].split("?")[0] in used_urls or _account(t["url"]) in used_accts]
    targets = [t for t in targets if t not in dup]
    if dup:
        print(f"返信先: 前と同じ投稿・アカウントの{len(dup)}件を外した（" + " ".join(_account(t["url"]) for t in dup) + "）")
    imgdir = DOCS / "threads-img"
    imgdir.mkdir(exist_ok=True)
    for old in imgdir.glob("*.png"):  # 前の日の画像は消す（自分のリポジトリ内の生成物だけ）
        if not old.name.startswith(day):
            old.unlink()
    for n, p in enumerate(posts):
        p["img_web"] = []
        for m, path in enumerate(x for x in p["images"] if Path(x).exists()):
            name = f"{day}-{n}-{m + 1}.png"
            shutil.copyfile(path, imgdir / name)
            p["img_web"].append(f"threads-img/{name}")
    (DOCS / "threads.html").write_text(render(day, posts, replies, targets), encoding="utf-8")
    print(f"threads.html: {day} {len(posts)}本 " + " / ".join(f"{p['slot']}({len(p['text'])}字・画像{len(p['img_web'])}枚)" for p in posts)
          + f" / 返信の下書き{len(replies)}本 / 返信先{len(targets)}件")


if __name__ == "__main__":
    main()
