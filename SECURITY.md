# Security Policy / セキュリティポリシー

## Supported Versions / サポートされているバージョン

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability / 脆弱性の報告

**English:**

If you discover a security vulnerability in this project, please report it by creating a private security advisory:

1. Go to the repository's "Security" tab
2. Click "Report a vulnerability"
3. Provide detailed information about the vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

We will respond to security reports within 48 hours and work with you to address the issue.

---

**日本語:**

このプロジェクトでセキュリティ脆弱性を発見した場合は、プライベートセキュリティアドバイザリを作成して報告してください：

1. リポジトリの「Security」タブに移動
2. 「Report a vulnerability」をクリック
3. 脆弱性に関する詳細情報を提供

**公開のGitHub Issueでセキュリティ脆弱性を報告しないでください。**

セキュリティレポートには48時間以内に返信し、問題の解決に取り組みます。

## Security Considerations / セキュリティ上の考慮事項

**English:**

When using this application, please note:

- **Webhook URLs**: Never share your Discord webhook URLs publicly. They provide direct access to your Discord channel.
- **Environment Variables**: Use secure methods to store sensitive configuration.
- **HTTPS Only**: This application only supports HTTPS webhook URLs for security.

**日本語:**

このアプリケーションを使用する際は、以下に注意してください：

- **Webhook URL**: Discord Webhook URLを公開しないでください。これらはDiscordチャンネルへの直接アクセスを提供します。
- **環境変数**: 機密性の高い設定を保存するには安全な方法を使用してください。
- **HTTPS のみ**: このアプリケーションはセキュリティのため、HTTPS webhook URLのみをサポートしています。

## Scope / 範囲

**In Scope:**
- Security vulnerabilities in application code
- Authentication and authorization issues
- Data validation problems
- Dependency vulnerabilities

**Out of Scope:**
- Discord's platform security
- Third-party integrations not maintained by this project
- Social engineering attacks
