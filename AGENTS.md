# AGENTS.md

Репозиторий — производственный пакет для коротких вертикальных роликов (9:16, 45–55 с) в графическом стиле «схемы и разрезы».

## Что где лежит

- `scenarios/NN-slug.md` — сценарий для чтения: таблица раскадровки, палитра, заметки по производству. Тайминги там ориентировочные.
- `scenarios/NN-slug.json` — источник правды для производства: `shots[]` с полями `start`, `end`, `visual`, `voiceover`, `on_screen`, `sfx`, `image_prompt`.
- `docs/style-guide.md` — общие правила формы: хук, плашки, звук, монтаж, имена файлов.
- `renders/NN-slug/` — `NN-slug_v1.mp4`, `NN-slug.srt` и `audio/` (озвучка по шотам и микс; в git не попадает).
- `renders/manifest.json` — длительности и кодеки готовых файлов.
- `scripts/build_srt.py` — субтитры `.srt` из JSON.
- `scripts/fit_timings.py` — измеряет TTS и переписывает `start`/`end`, чтобы речь влезала в кадр.
- `scripts/make_films.py` — рендер: звук, кадры, mp4.
- `scripts/films/common.py` — движок: камера, примитивы (`line`, `poly`, `arrow`, `dim`, `tag`), фон, вигнетка, плашки, звук, кодирование.
- `scripts/films/fNN_slug.py` — сцены ролика: `PALETTE`, `BACKGROUND()`, `SCENES`, `CAMERAS`.
- `assets/fonts/Oswald-Variable.ttf` — единственный шрифт роликов, лицензия OFL.

## Рендер-пайплайн

Порядок жёсткий, потому что шаги зависят друг от друга:

```bash
python3 scripts/fit_timings.py     # тайминги под озвучку (переписывает JSON)
python3 scripts/build_srt.py       # субтитры по новым таймингам
python3 scripts/make_films.py      # все ролики; можно `make_films.py 03`
python3 scripts/make_films.py 02 --preview 3,12,25   # PNG-кадры без кодирования
```

Зависимости: `pillow`, `numpy`, `edge-tts`, системный `ffmpeg`. Голос — `ru-RU-DmitryNeural`.

- Кадр рисуется в 1350×2400 (SS = 1.25) и уменьшается до 1080×1920: так сглаживаются векторные линии.
- Анимация внутри шота считается от локального времени `t` (0…`dur`), поэтому длительность шота можно менять без правки сцен.
- Первый шот рисует крупный заголовок сам, плашка `on_screen` для него не выводится.
- Звук: реплики по шотам + гул + whoosh на смене шотов + бас на старте и в финале; микс нормализуется, пик −1 дБ.
- Если реплика не влезает в слот, `build_audio` ускоряет её через `atempo` (максимум 1,4×). Лучше этого не допускать и править тайминги через `fit_timings.py`.

## Правила работы

- Правки текста озвучки вносятся в JSON и в `.md` одновременно: текст реплик должен совпадать.
- После правки текста озвучки сначала `fit_timings.py`, потом `build_srt.py`, потом рендер.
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
- Зависимости рендера: `pillow`, `numpy`, `edge-tts`, `ffmpeg`. Сборка субтитров — только стандартная библиотека.
- Кадры в `renders/*/audio/` и `__pycache__/` в git не коммитятся (см. `.gitignore`). Готовые mp4 коммитятся.
