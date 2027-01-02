# Discord URL Sender

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)

GUI付きのDiscord Webhook URLセンダーアプリケーション。クリーンアーキテクチャに基づいて設計されたMVPです。

[English Documentation](README.md)

> **注意**: このプロジェクトは主に日本語でメンテナンスされています。英語版ドキュメント（README.md）も提供していますが、日本語版が主要なリファレンスです。

## 機能

- GUI上でWebhook URLを入力
- メッセージの本文に載せるチャンネルのURLを入力
- 送信するリンク（名前とURL）を動的に追加・削除・並べ替え
- メッセージのプレビュー機能
- 入力した内容をファイルに保存し、次回に開く機能（Webhook URLは保存しない）
- Discord Webhookへの送信機能
- **YouTubeサムネイル自動表示**: YouTube URLを検出して動画のサムネイルをEmbed内に自動表示

## アーキテクチャ

このアプリケーションはクリーンアーキテクチャの原則に従って設計されています：

```
src/
├── domain/                 # ドメイン層（ビジネスルール）
│   ├── entities/          # エンティティ
│   │   ├── link.py
│   │   ├── discord_message.py
│   │   ├── message_draft.py
│   │   └── webhook_config.py
│   └── repositories/      # リポジトリインターフェース
│       ├── draft_repository.py
│       └── webhook_repository.py
├── use_cases/             # ユースケース層（アプリケーションビジネスロジック）
│   ├── send_message.py
│   ├── preview_message.py
│   ├── save_draft.py
│   ├── open_draft.py
│   └── last_draft.py
├── infrastructure/        # インフラストラクチャ層（外部連携）
│   ├── http/
│   │   └── discord_client.py
│   └── repositories/
│       ├── discord_webhook_repository.py
│       └── json_draft_repository.py
├── presentation/          # プレゼンテーション層（UI）
│   ├── gui/
│   │   └── main_window.py
│   └── presenters/
│       └── message_presenter.py
└── main.py               # エントリーポイント（依存性注入）
```

### 層の責務

1. **Domain層**: ビジネスロジックとエンティティを定義。外部依存なし。
2. **Use Cases層**: アプリケーション固有のビジネスルールを実装。
3. **Infrastructure層**: 外部サービス（Discord API）やファイルとの連携を実装。
4. **Presentation層**: UIとユーザーインタラクションを処理。

## 必要要件

- Python 3.10以上
- Anaconda または Miniconda（推奨）

## セットアップ

### 方法1: Conda環境を使用（推奨）

#### 1. Conda環境を作成

```bash
conda create -n discord_url_sender python=3.10 -y
```

#### 2. 環境をアクティベート

```bash
conda activate discord_url_sender
```

#### 3. 依存関係をインストール

```bash
pip install -r requirements.txt
```

#### 4. アプリケーションを実行

**コマンドラインから:**
```bash
python src/main.py
```

**または、バッチファイルから（Windows）:**
```bash
run.bat
```
`run.bat` は、ユーザーフォルダーの `anaconda3` か `miniconda3` にある環境 `discord_url_sender` を使います。

### 方法2: 通常のPython環境

#### 1. 依存関係をインストール

```bash
pip install -r requirements.txt
```

#### 2. アプリケーションを実行

```bash
python src/main.py
```

## 使い方

1. **Webhook URL**: Discordの連携サービスから取得したWebhook URLを入力
2. **Channel URL**: 本文に載せるチャンネルのURLを入力（オプション）。投稿先はWebhookで決まり、ここでは変わりません
3. **Username**: Webhook投稿時の表示名を入力
4. **Embed Title**: Embedメッセージのタイトルを入力
5. **Embed Description**: Embedメッセージの説明を入力
6. **Embed Color**: Embedの色を、カラーコード（例: `#58B9FF`）か10進数（例: 5814783）で入力。「Pick...」ボタンで色を選ぶこともできます。今の色は横の四角に表示されます
7. **Links**:
   - 「Add Link」ボタンでリンクを追加
   - 各リンクに名前とURLを入力
   - 「↑」「↓」ボタンでリンクの順番を入れ替え
   - 「Remove」ボタンで不要なリンクを削除
8. **Preview**: メッセージのJSONプレビューを表示
9. **Send**: Discordにメッセージを送信（結果が出るまでボタンは無効になります）
10. **Save... / Open...**: Webhook URL以外の入力をファイル（JSON）に保存し、次回に開いて使う。最後に保存したか開いたファイルは、次の起動時に自動で開きます。Webhook URLは、知っている人なら誰でも投稿できる秘密の値なので保存しません。起動するたびに入力してください

## Discord Webhook URLの取得方法

1. Discordサーバーの設定を開く
2. 「連携サービス」→「ウェブフック」を選択
3. 「新しいウェブフック」をクリック
4. ウェブフックの名前とチャンネルを設定
5. 「ウェブフックURLをコピー」をクリック

## 拡張性

このアプリケーションは以下のような拡張が容易です：

- **新しいメッセージ形式**: `domain/entities`に新しいエンティティを追加
- **他のプラットフォーム対応**: `infrastructure/repositories`に新しいリポジトリ実装を追加
- **新しいUI**: `presentation/gui`に新しいウィンドウコンポーネントを追加
- **新しいユースケース**: `use_cases`に新しいユースケースを追加

## コントリビューション

コントリビューションを歓迎します！詳細は [CONTRIBUTING.md](CONTRIBUTING.md) をご覧ください。

## セキュリティ

セキュリティ脆弱性を発見した場合は、[SECURITY.md](SECURITY.md) をご参照ください。

## バージョン管理

このプロジェクトは [Semantic Versioning](https://semver.org/lang/ja/) に準拠しています。

現在のバージョン: **v0.2.0** (YouTubeサムネイル機能追加)

変更履歴は [CHANGELOG.md](CHANGELOG.md) をご覧ください。

## ライセンス

このプロジェクトは MIT License の下でライセンスされています。詳細は [LICENSE](LICENSE) ファイルをご覧ください。

## 謝辞

[test_discors_webhook](https://github.com/qua121/test_discors_webhook) プロジェクトをベースに作成されました。
