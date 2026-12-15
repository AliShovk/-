# AGENTS.md

Репозиторий — производственный пакет для коротких вертикальных роликов (9:16, 45–55 с) в графическом стиле «схемы и разрезы».

## Что где лежит

- `scenarios/NN-slug.md` — сценарий для чтения: таблица раскадровки, палитра, заметки по производству.
- `scenarios/NN-slug.json` — источник правды для производства: `shots[]` с полями `start`, `end`, `visual`, `voiceover`, `on_screen`, `sfx`, `image_prompt`.
- `docs/style-guide.md` — общие правила формы: хук, плашки, звук, монтаж, имена файлов.
- `renders/NN-slug/` — готовые рендеры, субтитры, озвучка, кадры.
- `scripts/build_srt.py` — субтитры `.srt` из JSON.

## Правила работы

- Правки текста озвучки вносятся в JSON и в `.md` одновременно: таблица и JSON должны совпадать.
- `shots` идут подряд без зазоров: `start` шота равен `end` предыдущего, последний `end` равен `duration_sec`. Проверка:

```bash
python3 - <<'EOF'
import json, glob
for p in sorted(glob.glob('scenarios/*.json')):
    d = json.load(open(p, encoding='utf-8')); prev = 0
    for s in d['shots']:
        assert s['start'] == prev, (p, s['start'])
        prev = s['end']
    assert prev == d['duration_sec'], (p, prev)
print('ok')
EOF
```

- После правки озвучки пересобирать субтитры: `python3 scripts/build_srt.py`.
- Новый ролик: `id` = следующий двузначный номер, папка `renders/NN-slug/`, имя файла = `NN-slug`.
- Стиль: 3 цвета на ролик (тёмный фон, нейтраль, один акцент), плашки не длиннее 4–5 слов, финал — вопрос к зрителю.
- Внешних зависимостей у скриптов нет, только стандартная библиотека Python 3.10+.
