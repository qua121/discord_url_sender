# Contributing to Discord URL Sender

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

[日本語版はこちら](#日本語版)

## English Version

### How to Contribute

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Commit your changes**
   ```bash
   git commit -m "Add amazing feature"
   ```
4. **Push to the branch**
   ```bash
   git push origin feature/amazing-feature
   ```
5. **Open a Pull Request**

### Development Setup

1. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/discord_url_sender.git
   cd discord_url_sender
   ```

2. Create conda environment:
   ```bash
   conda create -n discord_url_sender python=3.10 -y
   conda activate discord_url_sender
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   cd src
   python main.py
   ```

### Code Guidelines

- Follow Clean Architecture principles
- Keep domain layer free of external dependencies
- Write clear, descriptive commit messages
- Test your changes manually before submitting PR

### Pull Request Guidelines

- Describe what your PR does
- Reference related issues if any
- Ensure code follows existing patterns
- Update documentation if needed

### Reporting Issues

- Use the issue templates provided
- Include clear reproduction steps for bugs
- Provide system information (OS, Python version)

### Language Note

While we provide English documentation, **the primary language for maintenance and communication is Japanese**. Japanese documentation (README_ja.md, ARCHITECTURE.md, etc.) is the authoritative reference. English translations may not always be up to date.

---

## 日本語版

### 貢献方法

1. **リポジトリをフォーク**
2. **機能ブランチを作成**
   ```bash
   git checkout -b feature/素晴らしい機能
   ```
3. **変更をコミット**
   ```bash
   git commit -m "素晴らしい機能を追加"
   ```
4. **ブランチにプッシュ**
   ```bash
   git push origin feature/素晴らしい機能
   ```
5. **プルリクエストを作成**

### 開発環境のセットアップ

1. フォークをクローン:
   ```bash
   git clone https://github.com/YOUR_USERNAME/discord_url_sender.git
   cd discord_url_sender
   ```

2. conda環境を作成:
   ```bash
   conda create -n discord_url_sender python=3.10 -y
   conda activate discord_url_sender
   ```

3. 依存関係をインストール:
   ```bash
   pip install -r requirements.txt
   ```

4. アプリケーションを実行:
   ```bash
   cd src
   python main.py
   ```

### コードガイドライン

- クリーンアーキテクチャの原則に従う
- ドメイン層は外部依存を持たないようにする
- 明確で説明的なコミットメッセージを書く
- PR提出前に手動でテストを実施する

### プルリクエストガイドライン

- PRの内容を説明する
- 関連するIssueがあれば参照する
- 既存のパターンに従う
- 必要に応じてドキュメントを更新する

### Issue報告

- 提供されているIssueテンプレートを使用する
- バグの場合は明確な再現手順を含める
- システム情報（OS、Pythonバージョン）を提供する

### プロジェクトの方針

このプロジェクトは以下の方針で運営されています：

- **主要言語**: 日本語
- **アーキテクチャ**: クリーンアーキテクチャ
- **現在のフェーズ**: MVP（最小限の実用的な製品）
- **テスト**: 標準の unittest（リポジトリ直下で `python -m unittest discover -s tests`。外部通信なし。画面のテストは、画面を開けない環境ではスキップ）

### コミュニティ

- Issue や PR は日本語・英語どちらでも歓迎します
- ただし、メンテナーからの返答は主に日本語になります
- 不明点があれば気軽に Issue で質問してください

### 行動規範

すべての貢献者は [Code of Conduct](CODE_OF_CONDUCT.md) に従うことが期待されます。

## Thank you! / ありがとうございます！

Your contributions help make this project better for everyone!

あなたの貢献がこのプロジェクトをより良いものにします！
