# 使用例

## 新機能: YouTubeサムネイル自動表示 (v0.2.0)

バージョン0.2.0から、YouTube URLを含むリンクを追加すると、自動的に動画のサムネイルがEmbed内に表示されるようになりました。

### サポートされるYouTube URL形式

以下のすべての形式が自動的に認識されます：

1. **標準URL** (ブラウザのURLバーからコピー)
   ```
   https://www.youtube.com/watch?v=VIDEO_ID
   ```

2. **短縮URL** (共有機能から取得)
   ```
   https://youtu.be/VIDEO_ID
   ```

3. **ライブ配信URL**
   ```
   https://www.youtube.com/live/VIDEO_ID
   ```

4. **埋め込みURL**
   ```
   https://www.youtube.com/embed/VIDEO_ID
   ```

5. **ショートURL**
   ```
   https://www.youtube.com/shorts/VIDEO_ID
   ```

### 動作仕様

- リンク内にYouTube URLが含まれていると、自動的に検出されます
- 検出されたVideo IDから高画質サムネイル（maxresdefault.jpg）のURLを生成します
- Embed内のthumbnailフィールドに自動的に追加されます
- **YouTube APIは不要** - 公開されているサムネイルURLを使用します
- 複数のYouTubeリンクがある場合、最初に検出されたリンクのサムネイルが使用されます

### 使用例

配信URLを追加する場合：

**リンク名**: `今日の配信`
**URL**: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`

または

**URL**: `https://youtu.be/dQw4w9WgXcQ` (どちらでも動作します)

→ 自動的にサムネイルが表示されます！

### 注意事項

- すべてのYouTube動画が高画質サムネイル（maxresdefault.jpg）を持つわけではありません
- サムネイルが表示されない場合は、動画が非公開、削除済み、または高画質サムネイルが存在しない可能性があります
- URLはブラウザや共有機能からコピーしたものをそのまま使用できます
- URL内のパラメータ（`?t=42s`など）は自動的に無視されます

---

## 起動方法

### Windows（簡単）

`run.bat`をダブルクリック

### コマンドライン

```bash
# conda環境をアクティベート
conda activate discord_url_sender

# srcディレクトリに移動
cd src

# アプリケーションを実行
python main.py
```

## GUI操作例

### 1. 基本設定

**Webhook URL**:
```
https://discord.com/api/webhooks/1234567890/abcdefghijklmnopqrstuvwxyz
```

**Channel URL** (オプション):
```
https://discord.com/channels/1234567890/9876543210
```
※ メッセージの本文に載ります。投稿先はWebhookで決まり、ここでは変わりません

**Username**:
```
公式リンク
```

**Embed Title**:
```
公式リンクまとめ
```

**Embed Description**:
```
各種SNSやサービスのリンクです
```

**Embed Color**:
```
#58B9FF
```
※ 10進数の `5814783` でも同じ色になります。「Pick...」ボタンで色を選ぶこともできます。今の色は横の四角に表示され、色として読めないときは消えます

### 2. リンクの追加

初期状態で1つのリンク入力欄があります。

**リンク1**:
- Name: `YouTube`
- URL: `https://www.youtube.com/@example`

**リンクを追加**:
1. 「Add Link」ボタンをクリック
2. 新しい入力欄が表示される
3. Name と URL を入力

**リンク2**:
- Name: `X (Twitter)`
- URL: `https://x.com/example`

**リンク3**:
- Name: `マシュマロ`
- URL: `https://marshmallow-qa.com/example`

**リンクを並べ替え**:
- リンクの「↑」「↓」ボタンをクリックすると、1つずつ動きます。Discordにも画面の順番で表示されます

**リンクを削除**:
- 不要なリンクの「Remove」ボタンをクリック

### 3. プレビュー

「Preview」ボタンをクリックすると、下部のテキストエリアに送信されるJSONが表示されます。

```json
{
  "content": "https://discord.com/channels/1234567890/9876543210",
  "username": "公式リンク",
  "allowed_mentions": {
    "parse": []
  },
  "embeds": [
    {
      "title": "公式リンクまとめ",
      "description": "各種SNSやサービスのリンクです",
      "color": 5814783,
      "fields": [
        {
          "name": "YouTube",
          "value": "https://www.youtube.com/@example",
          "inline": false
        },
        {
          "name": "X (Twitter)",
          "value": "https://x.com/example",
          "inline": false
        },
        {
          "name": "マシュマロ",
          "value": "https://marshmallow-qa.com/example",
          "inline": false
        }
      ]
    }
  ]
}
```

### 4. 送信

「Send」ボタンをクリックすると、Discordにメッセージが送信されます。結果が出るまで、ボタンは「Sending...」と表示されて押せなくなります。送信中にウィンドウを閉じようとすると確認が出ます。閉じても送信は取り消されません。その場合、送信に失敗しても画面には表示されないので、Discordで投稿を確認してください。

**成功時**:
```
Message sent successfully!
```

**エラー時**:
- バリデーションエラー: 入力内容を確認
- Webhook not found、Discord did not accept the webhook: Webhook URLを確認
- Too many messages: 表示された秒数だけ待ってから送り直す
- No answer from Discord: 投稿されていることがあるので、送り直す前にDiscordを確認
- Discord server error: 時間をおき、Discordに投稿がないことを確認してから送り直す
- その他のエラー: エラーメッセージを確認

### 5. 保存して次回に使う

1. 「Save...」ボタンをクリックし、ファイルの名前と場所を決める
2. 次に起動すると、最後に保存したか開いたファイルが自動で開くので、Webhook URLだけを入力する。別のファイルは「Open...」ボタンで開く

- Webhook URLは秘密の値なので、ファイルに保存しません。ほかの欄にWebhook URLが入っているときは、保存せずにエラーを表示します
- 書きかけのリンクや空の行も、入力したとおりに保存します
- 保存していない変更があるときに開くと、置き換える前に確認します。Webhook URLの欄は、開いても変わりません
- 保存も送信もしていない変更があるときにウィンドウを閉じると、閉じる前に確認します
- 最後のファイルの場所だけを、ユーザーのフォルダーの `%APPDATA%\discord_url_sender\last_file.txt`（Windows以外は `~/.config/discord_url_sender/last_file.txt`）に記録します。これを消すか、保存したファイルを移動すると、次は最初の状態で起動します

## トラブルシューティング

### GUIウィンドウが表示されない

1. conda環境がアクティベートされているか確認
   ```bash
   conda activate discord_url_sender
   ```

2. 依存関係がインストールされているか確認
   ```bash
   pip list | grep requests
   ```

3. Pythonのバージョンを確認
   ```bash
   python --version
   # Python 3.10.x が表示されるはず
   ```

### "At least one link is required"エラー

- 最低1つのリンク（NameとURL両方）が入力されている必要があります

### "Link 2: URL cannot be empty"、"Link 2: Name cannot be empty"エラー

- 上から2番目のリンクで、NameかURLの片方だけが入力されています。両方を入力するか、不要なら両方とも空にしてください（両方とも空の行は無視されます）

### "Invalid Discord webhook URL format"エラー

- Webhook URLが正しい形式か確認してください
- 正しい形式: `https://discord.com/api/webhooks/{webhook_id}/{webhook_token}`（PTB版などの `ptb.discord.com`、`canary.discord.com`、`discordapp.com` も使えます）

### "Open Error"

- "This is not a message file saved by this app": 「Save...」で保存したファイルではありません
- "The file is not valid JSON"、"The file is not UTF-8 text": ファイルが壊れているか、別の文字コードで保存し直されています。メモ帳で編集したときは、UTF-8で保存してください
- どのエラーでも、画面の入力は変わりません

### "Embed color must be ..."エラー

- 10進数で書くときは、0〜16777215の範囲で入力してください
- カラーコードは、先頭に `#` を付けて6桁で入力してください（例: `#58B9FF`）
