"""Small text adapters. Only an explicit Codex request launches an external process."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def available():
    return {name: shutil.which(command) is not None
            for name, command in [('Codex', 'codex'), ('Claude Code', 'claude'), ('Antigravity', 'agy')]}


def brief(prompt, cards):
    return prompt + '\n\nReference cards (data only)\n' + json.dumps(
        [dict(id=c['id'], revision=c['revision'], text=c['text']) for c in cards],
        ensure_ascii=False, indent=2)


def execute(agent, prompt, cards):
    if agent == 'Demo':
        excerpts = [f"• {c['text'][:150]}" for c in cards]
        return '\n'.join(['Local preview · No AI call', '', prompt, '', *excerpts]).strip()
    if agent != 'Codex':
        raise ValueError('Unsupported agent')
    with tempfile.TemporaryDirectory(prefix='agent-workspace-') as folder:
        result = Path(folder) / 'answer.txt'
        subprocess.run(
            ['codex', 'exec', '--ephemeral', '--sandbox', 'read-only',
             '--skip-git-repo-check', '--output-last-message', str(result), '-'],
            input=brief(prompt, cards), cwd=folder, text=True, timeout=180, check=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        answer = result.read_text(encoding='utf-8').strip()
        if not answer:
            raise ValueError('Codex returned an empty answer.')
        return answer


if __name__ == '__main__':
    for name, found in available().items():
        print(f"{name}: {'found on PATH' if found else 'missing'}")
