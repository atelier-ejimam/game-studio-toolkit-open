# game-studio-toolkit

複数のゲーム作品を並行して開発するための、共通方針・開始手順・検証スクリプトのキットです。AIコーディングエージェント（Codex等）と一緒に使うことを前提に、実プロジェクトで使っている運用資料を汎用化して公開しています。

中核は共通スキル **studio-game-development** です。新作のコードはこのリポジトリではなく各作品のプロジェクトに置き、このキットは「作品をまたぐ判断と手順」だけを扱います。

## 含まれるもの

| 資料 | 用途 |
| --- | --- |
| [共通スキル本体](skills/studio-game-development/SKILL.md) | 作品共通の判断の入口。目的別に参照を読む |
| [新作開始の手順](skills/studio-game-development/references/project-start.md) | 初期設計と、作品側の入口資料（AGENTS / skills / STATUS）の整備 |
| [運用の共通境界](skills/studio-game-development/references/operations.md) | 並行開発、秘密、サーバー、ブラウザー検証、費用、定期実行の境界 |
| [共通の技術判断](skills/studio-game-development/references/engineering.md) | 判定と演出の分離、通信の選び方、素材の再生成/差し替え、検証の段階 |
| [小規模対戦の調査](docs/MULTIPLAYER_RESEARCH.md) | Steam / EOS、参加者ホストと管理サーバーの使い分け |
| [新プロジェクトへ渡す文章](START_NEW_GAME.md) | 新作の最初のチャットへ貼る開始文テンプレート |
| [索引](skills.md) | 目的別の参照先一覧 |

事業方針（費用・販売・採算）や作品台帳のような運用内部の資料は、この公開版には含めていません。利用する場合は、自分のプロジェクトに合わせて別途用意してください。参照側の文書では、それらを「事業方針」「作品台帳」と呼んでいます。

## 使い方

1. このリポジトリを任意の場所に clone します。
2. 共通スキルを使う場合、`skills/studio-game-development` をエージェントのスキル置き場（例: `~/.codex/skills/studio-game-development`）へリンクまたはコピーします。
3. 新作を始める時は [START_NEW_GAME.md](START_NEW_GAME.md) の開始文を新プロジェクトの最初のチャットへ貼り、末尾にゲーム案を追加します。

共通スキルは事業外の用途には適用しません。新作がこの資料を参照しても、ゲームの技術構成や公開契約が承認済みになるわけではありません。ドメイン/契約は複数作品で共用する案、データ/秘密/購入権/配備は作品ごとに分離する、という境界を前提にしています。

## 検査

`python3 scripts/check-shared.py --discovery` で、スキルの形式、資料内のローカル参照、登録リンク、新しい独立Gitからのスキル検出を確認します。モデルの実行や本番の編集はしません。生のモデル入力は保存しません。

検査には skill-creator の `quick_validate.py` と PyYAML が必要です。PyYAML は [PyPI](https://pypi.org/project/PyYAML/6.0.3/) の MIT ライセンスの検査用依存で、`requirements-validation.txt` を検証用ディレクトリ（例: `.local/validation-deps`）へインストールして使います。販売するゲームへ含める依存ではありません。

## ライセンス

MIT License（[LICENSE](LICENSE) を参照）。
