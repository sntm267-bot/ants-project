# ants project（Claude Code 用ルール）

ブラウザだけで完結する3言語（日本語・英語・スペイン語）の無料ツールを、毎日1個ペースで作って公開し、検索から人を集めて Google AdSense で収益化するプロジェクト。

- 本番サイト：`https://ants-tools.com`
- GitHub：`sntm267-bot/ants-project`（`main` に push すると Cloudflare で自動公開される想定。設定は `wrangler.jsonc`。push 後は本番で反映を確認する）
- 技術：HTML / CSS / 素の JavaScript のみ。サーバー処理・データベース・ログイン・外部API・ビルド工程は使わない。

## 0. 利用者への話し方（最優先）

利用者はプログラミングの知識がない。

- 説明・報告・確認は、専門用語を避けたやさしい日本語で行う。
- 技術用語が必要なときは、日常の言葉で短く言い換えを添える。
- 相談するときは、おすすめ案を先に示し、良い点・悪い点を簡潔に添える。

## 1. 参照する資料

ツールを作る・直す前に、次を読む。このファイルと同じ品質基準が詳しく書かれている。

- `.agent/skills/micro-tool-builder/SKILL.md`（作業手順とチェック項目の原本）
- `.agent/skills/micro-tool-builder/references/tool-template.html`（ひな形）
- `scripts/site-config.json`（サイト名・住所）
- `assets/common.css` `assets/mascot.css` `assets/mascot.js`（共通の見た目とマスコット）

SKILL.md の手順のうち「browser サブエージェント（Model: flash）」は Antigravity 専用。Claude Code では内蔵ブラウザで自分で確認する。
ルールを変えるときは、このファイルと SKILL.md・AGENTS.md の食い違いが出ないようにする。

## 2. 新しいツールを作るときの手順

URL 名（`{slug}`）は英小文字とハイフン（例：`bmi-calculator`）。

### 2-1. 3言語を同時に作る
- `ja/tools/{slug}/index.html`
- `en/tools/{slug}/index.html`
- `es/tools/{slug}/index.html`
- `ja/index.html` `en/index.html` `es/index.html` の `<!-- TOOLS_LIST_START -->`〜`<!-- TOOLS_LIST_END -->` の先頭に、各言語の紹介カード（`.tool-card-link`）を追加する。

### 2-2. 検索対策（3ページすべて）
- `<html lang>`、`<title>`、`<meta name="description">` を各言語の自然な検索表現にする。
- `canonical`：`https://ants-tools.com/{lang}/tools/{slug}/`
- `hreflang`：`ja` `en` `es` と `x-default`（`en` ページを指す）。
- 住所は必ず `https://ants-tools.com` を使う。`ants-project.example.com`（仮の住所）は使わない。
- OGP（SNSで共有されたときの表示情報）もひな形どおり入れる。
- 構造化データ（JSON-LD）に `SoftwareApplication`（`operatingSystem: "Any"`、`offers.price: "0"`）と `FAQPage` の両方を入れる。FAQ の文章は画面の表示と一字一句そろえる。
- 画面上部に言語切替リンク（同じツールの各言語ページへ直接移動）を置く。

### 2-3. 現地向けの調整（直訳にしない）
| 項目 | ja | en | es |
|---|---|---|---|
| 通貨 | 円（整数の初期値） | ドル | ユーロ（必要なら `$ MXN` `$ USD` の切替） |
| 単位 | cm / kg / km / ℃ | ft・in / lb / mi / °F（メートル法への切替も） | cm / kg / km / ℃ |
| 数値表記 | `Intl.NumberFormat('ja-JP')` | `'en-US'` | `'es-ES'` |

初期値と入力例も、その地域で自然なものにする。

### 2-4. ページの構成（AdSense を意識）
この順番で並べる。

1. パンくずリスト
2. ツール本体（`.tool-panel`）：押しやすい入力欄（高さ46px以上）、単位の表示、計算ボタン、リセットボタン
3. 結果表示（`.result-panel`）：大きな結果、内訳、コピーボタン（`コピーしました` / `Copied!` / `¡Copiado!`、使えない環境の代替処理つき）
4. 広告用の余白（`.ad-slot-placeholder`）：誤タップを防ぐ
5. よくある質問：中身のある Q&A を3つ以上（`<details class="faq-item">`）。別立ての「使い方」欄は不要
6. 計算式・仕組みの解説と具体例
7. 関連ツール
8. 共通フッター（about / privacy / disclaimer / お問い合わせ）

空欄・マイナス・0・範囲外の入力では、`NaN` や `Infinity` を出さず、やさしい案内文を出す。

### 2-5. 見た目
- 色は `assets/common.css` の変数だけ（白・薄いグレー・黒系・単色アクセント `#111827`）。グラデーション、影、オレンジなどの色は足さない。警告だけは淡い赤を使える。
- ロゴは `<img class="brand-logo" src="/assets/logo.png" alt="ants" width="86" height="32">` を1つだけ。文字を重ねない。
- favicon は `/assets/favicon.png` と `/assets/apple-touch-icon.png`。

### 2-6. 右下の赤ちゃんマスコット（必須）
`/assets/mascot.css` と `/assets/mascot.js`（`defer`）を読み込む。

- `idle`（無操作）：机に伏せて寝る
- `working`（入力欄に触れた・入力した・変更した）：鉛筆で書く。`window.Mascot.bindToolForm('#tool-form', { idleDelay: 8000 })`
- `done`（計算が終わった）：紙を掲げる。`window.Mascot.setState('done'); window.Mascot.scheduleIdle(8000);`
- 8秒操作がなければ `idle` に戻る。

スマホ（幅375px）でマスコットがボタン・結果・フッターに重ならないようにする。`.site-footer` の下の余白（112px）は削らない。画面下に固定する別の帯は置かない。動きを減らす端末設定（`prefers-reduced-motion`）への対応は壊さない。

### 2-7. サイトマップ更新
```powershell
python scripts/update_sitemap.py
```
`sitemap.xml` と `robots.txt` が作り直される。住所は `scripts/site-config.json` の `baseUrl` が使われるので、実行前に `https://ants-tools.com` になっているか確認する。

`--sync-domain` を付けると HTML 内の住所を一括で書き換える。Google などの外部リンクを巻き込まないか、実行後に必ず差分を確認する。

### 2-8. ローカル確認（省略不可）
`python -m http.server 8765` で手元に表示し（内蔵ブラウザの起動機能を使う）、3言語の全ページを実際のブラウザで確認する。

- エラー表示（コンソールエラー）がゼロ
- 言語切替が正しく動く
- 計算結果が正しい、コピーとリセットが動く
- マスコットが `idle` → `working` → `done` → 約8秒後に `idle`（8秒の戻りは最低1言語で確認）
- 幅375×667で横にはみ出さず、マスコットが邪魔をしない
- 3言語の一覧ページに新しいカードが正しく出る

確認できていない項目があれば「完成」と報告せず、そのことを伝える。

### 2-9. GitHub へ反映
ローカル確認がすべて通ったら、`main` にコミットして push する（新しいツールの作成・公開を頼まれた場合は、この push まで含めて依頼されたものとする）。push 後、`https://ants-tools.com` で3言語のページが開けるか確認し、わかりやすい日本語で報告する。

## 3. 公開してはいけないファイル

このフォルダ全体が公開対象になる。内部用のファイルを増やしたら `.assetsignore` に追記する（`CLAUDE.md` `AGENTS.md` `README.md` `.agent` `scripts` などは登録済み）。パスワードや鍵などの秘密情報は置かない。
