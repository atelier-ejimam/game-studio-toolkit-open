#!/usr/bin/env python3
"""共通スキルの形式・参照・登録を検査する。モデルや本番へ命令を送らない。"""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--discovery', action='store_true', help='独立GitからCodexのスキル一覧を検査')
    options = parser.parse_args()
    studio_root = Path(__file__).resolve().parents[1]
    skill_dir = studio_root / 'skills/studio-game-development'
    registered = Path.home() / '.codex/skills/studio-game-development'
    local_dir = studio_root / '.local'
    local_dir.mkdir(exist_ok=True)
    local_dir.chmod(0o700)
    validator = Path.home() / '.codex/skills/.system/skill-creator/scripts/quick_validate.py'
    if not validator.is_file():
        raise RuntimeError('skill-creatorの検査スクリプトが見つかりません。')
    if not registered.is_symlink() or registered.resolve() != skill_dir.resolve():
        raise RuntimeError('登録先が正本へのリンクではありません。')
    environment = dict(os.environ)
    dependencies = local_dir / 'validation-deps'
    environment['PYTHONPATH'] = str(dependencies)
    subprocess.run([sys.executable, str(validator), str(registered)], env=environment, check=True)

    checked_links = 0
    for document in studio_root.rglob('*.md'):
        if {'.git', '.local'} & set(document.relative_to(studio_root).parts):
            continue
        body = document.read_text(encoding='utf-8')
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', body):
            if target.startswith(('http://', 'https://', '#')):
                continue
            file_part = target.split('#')[0]
            path = Path(file_part)
            resolved = path if path.is_absolute() else document.parent / path
            if not resolved.is_file():
                raise RuntimeError(f'参照先がありません: {document.name}: {target}')
            checked_links += 1

    # 同じ相対参照が、登録側のリンクからも読めることを確認する。
    references = sorted(path.name for path in (skill_dir / 'references').glob('*.md'))
    for filename in references:
        assert (registered / 'references' / filename).read_bytes() == (
            skill_dir / 'references' / filename
        ).read_bytes()
    report = {'skill': 'studio-game-development', 'formatValid': True,
              'localMarkdownLinks': checked_links, 'registeredReferences': len(references),
              'scope': '形式・参照・登録。モデルの判断やゲームの動作検査ではない。'}

    if options.discovery:
        executable = shutil.which('codex') or '/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex'
        # 名前をプロンプトへ入れず、実際の一覧から検出する。生の入力全体は保存しない。
        with tempfile.TemporaryDirectory(prefix='skill-discovery-', dir=local_dir) as fixture:
            subprocess.run(['git', 'init', '-q', '-b', 'main', fixture], check=True)
            result = subprocess.run([executable, 'debug', 'prompt-input'], cwd=fixture,
                                    capture_output=True, text=True, encoding='utf-8', timeout=45)
            if result.returncode:
                raise RuntimeError('Codexのスキル一覧検査に失敗しました。生の出力は表示しません。')
            data = json.loads(result.stdout)
            entries = [line for text in strings(data) for line in text.splitlines()
                       if re.match(r'^- studio-game-development:', line)]
            if len(entries) != 1 or not any('studio-game-development/SKILL.md' in line for line in entries):
                raise RuntimeError('新しい作業先の一覧にスキルが一度だけ現れませんでした。')
            report['independentGitDiscovery'] = True
            report['skillCatalogEntries'] = len(entries)
            report['modelExecuted'] = False
    else:
        report['independentGitDiscovery'] = '今回未実行。--discoveryで確認可能'
    destination = local_dir / 'shared-validation-report.json'
    with os.fdopen(os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w', encoding='utf-8') as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'共通スキルの検査失敗: {error}', file=sys.stderr)
        sys.exit(1)
