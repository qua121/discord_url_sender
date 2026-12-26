# 引き継ぎメモ(Claude 向け)

Discord の Webhook に、リンクをまとめて送る Tkinter のデスクトップアプリ。開発者は1人(くあ)で、返答や文書は日本語。使い方は README_ja.md、設計は ARCHITECTURE.md にある。ここには、ほかの文書だけでは分からないことを書く。

## 始める前に
進み具合はこの文書に書かない。GitHub の開いている PR と issue が最新の状態。先に PR を見る。

- PR #1(動きを変えない整理と、テスト16件の追加)が開いていれば、マージするかをくあに確かめてから直し始める。不具合の多くが`src/presentation/gui/main_window.py` を、#4 は `youtube_url.py` を触る。PR #1 も両方を変えるため、順番を間違えると競合する。
- issue の行番号は main のコミット `75f469c` のもの。PR #1 のマージ後はずれる。

## 動かし方
Python 3.10 以上。依存は `requests` だけ。tkinter が要る(Linux では `python3-tk` を別に入れる)。

```bash
pip install -r requirements.txt
python src/main.py                        # 画面が開く
python -m unittest discover -s tests      # tests/ は PR #1 のマージ後にある
```

どちらもリポジトリの一番上で実行する。くあは Windows の `run.bat` で起動する。`run.bat` は、Anaconda の環境 `discord_url_sender` がユーザーフォルダーの `anaconda3` にある前提。CI はない。

## 次にすることの案
1. PR #1 の扱いを決める。そのテストは画面を対象にしていないので、画面の不具合(#3、#5、#6)を直すときは先にテストを足す
2. #2 成功しても失敗と表示される(二重投稿につながる)
3. #5 入力もれのリンクが黙って外れる、#3 URL の空白
4. #4 YouTube の URL の判定
5. #6 送信中に画面が固まる(変更が一番大きい)

## 守ること
- 依存の向きは presentation / infrastructure → use_cases → domain。domain に外部ライブラリを入れない。
- テストや確認で、実際の Webhook に送らない。`requests.post` を差し替える。
- 公開リポジトリなので、Webhook の URL、メールアドレス、パソコンのユーザー名を含むパスを、コード、コミット、issue、PR に書かない。コミットの作者は GitHub の noreply アドレスにする。
- 追加の費用はかけない。くあのパソコンやアカウントを使うときは、先に聞く。
- main へのマージ、リリース、公開設定の変更は、くあが決める。

## まだ確かめていないこと
Windows での `run.bat` の起動と、実際の Discord への送信。
