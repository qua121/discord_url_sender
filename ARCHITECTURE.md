# アーキテクチャドキュメント

## 概要

このアプリケーションは**クリーンアーキテクチャ**の原則に基づいて設計されています。各層は明確に分離され、依存関係は外側から内側へ一方向に流れます。

## 依存関係の方向

```
Presentation → Use Cases → Domain ← Infrastructure
```

- **Domain層**: 他のどの層にも依存しない（最内層）
- **Use Cases層**: Domain層にのみ依存
- **Infrastructure層**: Domain層にのみ依存（リポジトリインターフェースを実装）
- **Presentation層**: Use Cases層とDomain層に依存

## 各層の詳細

### 1. Domain層（ビジネスルール）

**場所**: `src/domain/`

**責務**:
- ビジネスエンティティの定義
- ビジネスルールのバリデーション
- リポジトリインターフェースの定義

**主要コンポーネント**:

#### Entities（エンティティ）
- `Link`: リンク情報（名前とURL）
- `DiscordMessage`: Discord メッセージ全体のデータ
- `WebhookConfig`: Webhook設定
- `MessageDraft`: 画面に入力されたままの内容（書きかけを含み、Webhook URLは含まない）。ファイルへの保存に使う

`MessageDraft`以外のエンティティは以下を持つ:
- データの保持（dataclass）
- バリデーションロジック（`validate()`メソッド）
- 外部形式への変換（`to_dict()`、`to_payload()`メソッド）

#### Repositories（リポジトリインターフェース）
- `WebhookRepository`: Webhook操作の抽象インターフェース
  - `send_message()`: メッセージ送信の契約を定義
- `DraftRepository`: 入力内容の保存と読み込みの抽象インターフェース

**特徴**:
- 外部ライブラリへの依存なし（標準ライブラリのみ）
- ビジネスロジックが集中
- テストが容易

### 2. Use Cases層（アプリケーションビジネスロジック）

**場所**: `src/use_cases/`

**責務**:
- アプリケーション固有のビジネスフローを実装
- エンティティのバリデーション呼び出し
- リポジトリを使った外部連携のオーケストレーション

**主要コンポーネント**:

#### SendMessageUseCase
メッセージ送信のユースケース:
1. Webhook設定をバリデーション
2. メッセージをバリデーション
3. リポジトリを使ってメッセージを送信
4. 結果を成功/失敗メッセージに変換

#### PreviewMessageUseCase
メッセージプレビューのユースケース:
1. メッセージをバリデーション
2. JSON形式のプレビューを生成

#### SaveDraftUseCase、OpenDraftUseCase
入力内容の保存と読み込みのユースケース。保存の前に、Webhook URLがほかの欄に入っていないかを確かめる

#### LastDraftUseCase
最後に保存したか開いたファイルを覚え、次の起動時に開くユースケース。ファイルが使えないときは何もしない

**特徴**:
- リポジトリインターフェースを通じて外部と連携
- ビジネスフロー全体を管理
- 単体テストが容易（リポジトリをモック化可能）

### 3. Infrastructure層（外部連携）

**場所**: `src/infrastructure/`

**責務**:
- 外部サービスとの実際の通信
- リポジトリインターフェースの実装
- HTTPクライアントなどの技術的詳細

**主要コンポーネント**:

#### DiscordClient
Discord APIとのHTTP通信を担当:
- `post_webhook()`: WebhookへのPOSTリクエスト
- エラーハンドリング（タイムアウト、接続エラーなど）

#### DiscordWebhookRepository
`WebhookRepository`インターフェースの実装:
- `DiscordClient`を使用してメッセージを送信
- HTTPステータスコードを成功/失敗に変換

#### JsonDraftRepository
`DraftRepository`インターフェースの実装:
- 入力内容をJSONファイルに保存。一時ファイルに書いてから置き換えるので、失敗しても元のファイルは残る
- 読み込むときに形式を確かめる。形式を変えるときは`VERSION`を上げ、古い版のファイルも読めるようにする
- 最後のファイルの場所を、`main.py`が渡すファイル（ユーザーのフォルダーの中）に記録する

**特徴**:
- Domain層のインターフェースを実装
- 外部ライブラリ（requests）への依存を隔離
- 実装を簡単に入れ替え可能（例: 別のHTTPクライアント）

### 4. Presentation層（UI）

**場所**: `src/presentation/`

**責務**:
- ユーザーインターフェースの表示
- ユーザー入力の受付
- Use Casesの呼び出し

**主要コンポーネント**:

#### MessagePresenter
UIとUse Casesの橋渡し:
- UI入力をエンティティに変換
- Use Casesを実行
- 結果をUI用のフォーマットに変換

#### MainWindow（GUI）
Tkinterを使ったGUIウィンドウ:
- 入力フォームの表示
- 色の選択と、今の色の表示
- リンクの動的追加/削除/並べ替え
- プレビュー表示
- 入力内容の保存と読み込み（未保存の変更があれば、置き換える前に確認）
- 送信ボタン（送信は別スレッドで行い、結果は`queue`で受け取ってメインスレッドで表示）

**特徴**:
- UIフレームワークへの依存を隔離
- Presenterを通じてビジネスロジックを呼び出し
- UIの変更（例: PyQt、Webフロントエンド）が容易

## 依存性注入

**場所**: `src/main.py`

アプリケーションの起動時に、すべての依存関係を構築して注入:

```python
# Infrastructure層のインスタンス作成
discord_client = DiscordClient()
webhook_repository = DiscordWebhookRepository(discord_client)
draft_repository = JsonDraftRepository(get_last_path_file())

# Use Cases層のインスタンス作成
send_message_use_case = SendMessageUseCase(webhook_repository)
preview_message_use_case = PreviewMessageUseCase()
save_draft_use_case = SaveDraftUseCase(draft_repository)
open_draft_use_case = OpenDraftUseCase(draft_repository)
last_draft_use_case = LastDraftUseCase(draft_repository)

# Presentation層のインスタンス作成
message_presenter = MessagePresenter(
    send_message_use_case,
    preview_message_use_case,
    save_draft_use_case,
    open_draft_use_case,
    last_draft_use_case
)

# GUIの起動
main_window = MainWindow(root, message_presenter)
```

この方法により:
- 各層が疎結合
- テスト時にモックを注入可能
- 実装の入れ替えが容易

## データフロー例: メッセージ送信

1. **ユーザー入力** → MainWindow
2. **入力収集** → MainWindow が入力を収集
3. **Presenter呼び出し** → `message_presenter.send_message()`
4. **エンティティ変換** → Presenterが入力をエンティティに変換
5. **Use Case実行** → `send_message_use_case.execute()`
6. **バリデーション** → エンティティの`validate()`メソッド
7. **リポジトリ呼び出し** → `webhook_repository.send_message()`
8. **HTTP通信** → `discord_client.post_webhook()`
9. **結果の伝播** → Infrastructure → Use Cases → Presenter → UI
10. **UI更新** → MainWindowが結果を表示

## 拡張ポイント

### 新しいメッセージタイプを追加

1. `domain/entities/` に新しいエンティティを追加
2. `use_cases/` に新しいユースケースを追加
3. `presentation/presenters/` でPresenterを拡張
4. `presentation/gui/` でUIを追加

### 他のプラットフォーム対応（例: Slack）

1. `domain/repositories/` に新しいリポジトリインターフェースを追加
2. `infrastructure/repositories/` で実装を追加
3. `main.py` で依存性注入を設定

### UIの変更（例: Web UI）

1. `presentation/gui/` に新しいUIコンポーネントを追加
2. 既存のPresenterをそのまま使用可能
3. `main.py` でUIを切り替え

## テスト戦略

### Unit Tests（単体テスト）

- **Domain層**: バリデーションロジックのテスト（依存なし）
- **Use Cases層**: リポジトリをモック化してテスト
- **Infrastructure層**: HTTPクライアントをモック化してテスト
- **Presentation層**: Use Casesをモック化してテスト

### Integration Tests（結合テスト）

- Use Cases + Infrastructure の組み合わせ
- Presentation + Use Cases の組み合わせ

### End-to-End Tests（E2Eテスト）

- 全層を統合したテスト
- 実際のDiscord Webhookには送らず、`requests.post`のモックか、テスト用のローカルサーバーを使用

## まとめ

このアーキテクチャにより、以下の利点が得られます:

- **保守性**: 各層の責務が明確
- **テスタビリティ**: 依存性の注入により単体テストが容易
- **拡張性**: 新機能追加時の影響範囲が限定的
- **可読性**: コードの構造が理解しやすい
- **再利用性**: ビジネスロジックがUIから独立
