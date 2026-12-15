# AGENTS.md

Репозиторий — производственный пакет для коротких вертикальных роликов (9:16, 44 с).
Текущая версия роликов (v2) собрана движком `video_engine/` в мультяшно-схематичном стиле
(плоская графика, персонаж, зерно, музыка). Старый пайплайн `scripts/` (тёмные схемы) оставлен как история.

## video_engine — текущий движок

- `video_engine/engine/flat2d.py` — палитра из `settings.json`, примитивы (`poly`, `rrect`, `circle`,
  `capsule`, `plate`), 2D-риг `hero()`, `caption()`, `sticker()`, `grain()`.
- `video_engine/engine/props.py` — `tag`, `arrow`, `dim_line`, `leader`, `hills`, `water`, `house`, `tree`, `stars`.
- `video_engine/engine/kit.py` — фоны (`bg_paper`, `bg_night`, `bg_horizon`), `frame_panel`, `hook_title`, `finale_question`.
- `video_engine/engine/episode.py` — `Cam`, таймлайн из `voice/lines.json`, титры/стикеры/эндкард, рендер в N процессов.
- `video_engine/engine/score.py` — музыка 96 BPM + SFX + микс по RMS (`audio/mix.wav`).
- `video_engine/episodes/NN-slug/` — `lines.txt`, `ep_*.py`, `settings.json` (палитра эпизода), `voice/`, `frames/`, `out.mp4`.
- `video_engine/tools/` — `make_voice.py`, `build.py` (кодирование + loudnorm −14 LUFS), `make_srt.py`.

Порядок сборки эпизода (тайминги зависят от озвучки, порядок жёсткий):

```bash
cd video_engine/episodes/01-poezd
export VIDEO_MULT_SETTINGS=$PWD/settings.json
python3 ../../tools/make_voice.py lines.txt
python3 ../../engine/score.py
python3 ep_poezd.py --preview          # сетка кадров, быстрая проверка
python3 ep_poezd.py --render --workers 3
python3 ../../tools/build.py
python3 ../../tools/make_srt.py out.srt
```

Ловушки, на которые уже наступали:

- `settings.py` мержит `DEFAULTS <- settings.json <- VIDEO_MULT_SETTINGS`; без переменной окружения
  эпизодная палитра и `min_duration` не применятся, и длительность разъедется со звуком.
- Пути в `paths` относительные — запускать из каталога эпизода.
- `flat2d.poly()` принимает `(d, pts, fill, outline, w)`; `width=` из Pillow там нет.
- `flat2d.circle()` принимает точку кортежем: `circle(d, (x, y), r, ...)`.
- Камера показывает 1080×1920 из канвы 1500×2500: при `z=1` это x 210…1290, y 290…2210.
  Всё важное держать внутри, иначе обрежется.
- Кадр с grain и crf 18 весит ~30 МБ на 44 с — это нормально для YouTube, но не для git-истории.

## Старый пайплайн (v1, история)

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
