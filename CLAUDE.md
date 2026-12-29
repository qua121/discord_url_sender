# 引き継ぎメモ(Claude 向け)

Discord の Webhook に、リンクをまとめて送る Tkinter のデスクトップアプリ。開発者は1人(くあ)で、返答や文書は日本語。使い方は README_ja.md、設計は ARCHITECTURE.md にある。ここには、ほかの文書だけでは分からないことを書く。

## 始める前に
進み具合はこの文書に書かない。GitHub の開いている PR と issue が最新の状態。先に PR を見る。

## 動かし方
Python 3.10 以上。依存は `requests` だけ。tkinter が要る(Linux では `python3-tk` を別に入れる)。

```bash
pip install -r requirements.txt
python src/main.py                        # 画面が開く
python -m unittest discover -s tests
```

どちらもリポジトリの一番上で実行する。くあは Windows の `run.bat` で起動する。`run.bat` は、Anaconda の環境 `discord_url_sender` がユーザーフォルダーの `anaconda3`(なければ `miniconda3`)にある前提。

画面のテストは、画面や tkinter のない環境ではスキップされる。Linux では `xvfb-run -a` を前に付けると動く。環境変数 `REQUIRE_GUI_TESTS=1` を付けると、スキップせずに失敗する。

CI(`.github/workflows/test.yml`)は main への push と PR で動く。Linux と Windows、Python 3.10 と 3.13 の組み合わせで、画面のテストも実行する。

## 画面を直すときの注意
- 送信は別スレッドで行う。そこから Tkinter の部品に触らない。結果は `queue` に入れ、メインスレッドが `root.after` で受け取る。
- `MainWindow.run()` は、画面が閉じたあとも送信の終わりを待つ。待たずに終わると、Tkinter の部品が別スレッドで解放されて Python が落ちることがある。

## 守ること
- 直すときは、先に失敗するテストを書き、失敗するのを確かめてから直す(テスト駆動)。画面の見た目など、テストにしにくいものは、確かめ方を PR に書く。
- 依存の向きは presentation / infrastructure → use_cases → domain。domain に外部ライブラリを入れない。
- テストや確認で、実際の Webhook に送らない。`requests.post` を差し替えるか、テスト用のローカルサーバーを使う。
- 公開リポジトリなので、Webhook の URL、メールアドレス、パソコンのユーザー名を含むパスを、コード、コミット、issue、PR に書かない。コミットの作者は GitHub の noreply アドレスにする。
- 追加の費用はかけない。くあのパソコンやアカウントを使うときは、先に聞く。
- 小さな修正は、main へのマージまで Claude の判断で進めてよい。リリース、公開設定の変更、削除、後戻りできない変更、大きな仕様の変更は、先にくあに確かめる。

## まだ確かめていないこと
本物の Anaconda を使った `run.bat` での起動(CI の Windows では、代わりの `activate.bat` で確かめている)と、実際の Discord への送信。
