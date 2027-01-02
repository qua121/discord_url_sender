# Changelog / 変更履歴

All notable changes to this project will be documented in this file.

このプロジェクトのすべての注目すべき変更はこのファイルに記録されます。

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

形式は [Keep a Changelog](https://keepachangelog.com/ja/1.0.0/) に基づいており、
このプロジェクトは [Semantic Versioning](https://semver.org/lang/ja/) に準拠しています。

## [Unreleased]

### Added / 追加
- Accept a hex code such as `#58B9FF` for the embed color / Embed Color に `#58B9FF` のようなカラーコードを使えるように追加
- Save the message to a file and open it later, without the webhook URL / Webhook URL 以外の入力をファイルに保存し、あとで開けるように追加
- Pick the embed color in a dialog, and show the current color / Embed Color を画面で選べるようにし、今の色を表示するように追加
- Move links up and down, and fit the link rows to the window width / リンクの順番を入れ替えるボタンを追加し、リンクの行をウィンドウの幅に合わせるように変更
- Ask before closing the window while sending or with input that is neither saved nor sent / 送信中か、保存も送信もしていない変更があるとき、ウィンドウを閉じる前に確認するように追加
- Open the file saved or opened last at the next start / 最後に保存したか開いたファイルを、次の起動時に自動で開くように追加

### Fixed / 修正
- Treat any 2xx response as success, so a webhook URL with `?wait=true` no longer shows an error after posting / 2xx の応答をすべて成功として扱い、`?wait=true` 付きの Webhook URL で投稿後にエラーと表示されないように修正
- Ignore spaces before and after the webhook URL and the channel URL / Webhook URL と Channel URL の前後の空白を無視するように修正
- Show an error with the row number when only the name or the URL of a link is filled in, instead of silently leaving the link out / リンクの Name か URL の片方だけが入力されているとき、黙って除かずに何番目のリンクかを示すエラーを表示するように修正
- Show thumbnails for YouTube Shorts and for `watch` URLs where `v=` is not the first parameter, and stop treating other domains such as `notyoutu.be` as YouTube / YouTube のショートと、`v=` が先頭にない `watch` の URL にもサムネイルが付くように修正。`notyoutu.be` のような別ドメインを YouTube と判定しないように修正
- Send in the background so the window no longer freezes while waiting for Discord; the Send button is disabled until the result arrives / Discord の応答を待つ間に画面が固まらないよう、送信をバックグラウンドで行うように修正。結果が出るまで Send ボタンは無効になる
- Check Discord's limits (such as 25 links per message) before sending, and say what is over the limit / Discord の上限(1回に25リンクまでなど)を送信前に確かめ、何が超えているかを表示するように修正
- Reject link URLs without a host name or with spaces or line breaks in them, accept `HTTPS://` in capitals, and show the row number in every link error / ホスト名のないリンクの URL と、途中に空白や改行のある URL を送信前にエラーにし、大文字の `HTTPS://` は受け付け、リンクのエラーすべてに何番目のリンクかを表示するように修正
- Accept webhook URLs of Discord PTB, Canary and `discordapp.com`, and URLs with an API version, and reject URLs without an ID or a token / PTB 版、Canary 版、`discordapp.com` の Webhook URL と、API の版の番号が付いた URL を受け付け、ID かトークンのない URL を送信前にエラーにするように修正
- Say when a message may have been posted although no answer arrived, and explain what to do for each send error instead of showing the whole response / 応答がなくても投稿された可能性があるときはそう伝え、送信エラーごとに次にすることを表示するように修正。Discord の応答は長いまま表示しない
- Scroll the link list to an added or focused link, and let the mouse wheel move the list / 追加したリンクや入力中のリンクまで一覧が動き、マウスホイールでも動かせるように修正
- Let `run.bat` start from any folder and with Miniconda, and stop with a message when conda or its environment is missing / `run.bat` をどのフォルダーからでも、Miniconda でも起動できるようにし、conda やその環境がないときは理由を表示して止まるように修正
- Reject a Channel URL that is not a URL, and never notify anyone with mentions such as `@everyone` / URL でない Channel URL を拒否し、`@everyone` などのメンションで通知しないように修正

### Security / セキュリティ
- Updated requests from 2.31.0 to 2.34.2 to fix known vulnerabilities / 既知の脆弱性を修正するため requests を 2.31.0 から 2.34.2 に更新

## [0.2.0] - 2026-01-27

### Added / 追加
- YouTube thumbnail auto-detection and display / YouTube サムネイルの自動検出と表示
- YouTube URL parser (YouTubeURL value object) / YouTube URL パーサー（YouTubeURL値オブジェクト）
- Support for multiple YouTube URL formats / 複数のYouTube URL形式のサポート:
  - Standard URL (`https://www.youtube.com/watch?v=VIDEO_ID`)
  - Short URL (`https://youtu.be/VIDEO_ID`)
  - Live URL (`https://www.youtube.com/live/VIDEO_ID`)
  - Embed URL (`https://www.youtube.com/embed/VIDEO_ID`)
- Automatic thumbnail embedding in Discord messages / Discordメッセージへのサムネイル自動埋め込み

### Changed / 変更
- Enhanced DiscordMessage entity with YouTube detection / YouTube検出機能を追加してDiscordMessageエンティティを強化
- Updated embed payload to include thumbnail field / サムネイルフィールドを含むようにembedペイロードを更新

## [0.1.0] - 2026-01-27

### Added / 追加
- Initial MVP release / 初期MVPリリース
- GUI interface with Tkinter / TkinterによるGUIインターフェース
- Discord webhook integration / Discord Webhook連携
- Dynamic link management / 動的リンク管理
- Message preview functionality / メッセージプレビュー機能
- Clean Architecture implementation / クリーンアーキテクチャの実装
- Domain layer (entities and repository interfaces) / ドメイン層（エンティティとリポジトリインターフェース）
- Use cases layer (business logic) / ユースケース層（ビジネスロジック）
- Infrastructure layer (Discord API integration) / インフラストラクチャ層（Discord API連携）
- Presentation layer (GUI and presenters) / プレゼンテーション層（GUIとプレゼンター）
- Input validation / 入力バリデーション
- Error handling / エラーハンドリング
- English and Japanese documentation / 英語と日本語のドキュメント
- MIT License / MITライセンス
- Contributing guidelines / コントリビューションガイドライン
- Issue and PR templates / IssueとPRテンプレート
- Code of Conduct / 行動規範
- Security policy / セキュリティポリシー

### Changed / 変更
- なし / None

### Deprecated / 非推奨
- なし / None

### Removed / 削除
- なし / None

### Fixed / 修正
- なし / None

### Security / セキュリティ
- HTTPS-only webhook URLs / HTTPS専用のWebhook URL
- Input validation for all user inputs / すべてのユーザー入力に対するバリデーション

---

## Version History / バージョン履歴

- **0.1.0** (2026-01-27) - Initial MVP release / 初期MVPリリース

## Versioning Guide / バージョニングガイド

- **MAJOR** version: Incompatible API changes / 互換性のないAPI変更
- **MINOR** version: Backward-compatible functionality additions / 後方互換性のある機能追加
- **PATCH** version: Backward-compatible bug fixes / 後方互換性のあるバグ修正
