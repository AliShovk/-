# Ролики: сценарии + продакшен

Пакет из 5 коротких вертикальных роликов (9:16, 1080×1920, 44 с) в мультяшно-схематичном стиле:
плоская векторная графика, контур, зерно, персонаж-рассказчик, титры-плашки, музыка и SFX.
Всё рисуется кодом на Python/Pillow — ни видеомоделей, ни GPU, ни стоков.

## Готовые ролики (v2)

| # | Название | Длительность | Файл | Субтитры |
| :-- | :--- | :-- | :--- | :--- |
| 01 | Секретный ядерный поезд СССР | 44 с | [mp4](renders/01-yadernyy-poezd-sssr/01-yadernyy-poezd-sssr_v2.mp4) | [srt](renders/01-yadernyy-poezd-sssr/01-yadernyy-poezd-sssr_v2.srt) |
| 02 | Наклонная броня танка | 44 с | [mp4](renders/02-naklonnaya-bronya/02-naklonnaya-bronya_v2.mp4) | [srt](renders/02-naklonnaya-bronya/02-naklonnaya-bronya_v2.srt) |
| 03 | Озеро, убившее 1700 человек | 44 с | [mp4](renders/03-ozero-nios/03-ozero-nios_v2.mp4) | [srt](renders/03-ozero-nios/03-ozero-nios_v2.srt) |
| 04 | Зачем кашалоту 2 тонны воска | 44 с | [mp4](renders/04-kashalot/04-kashalot_v2.mp4) | [srt](renders/04-kashalot/04-kashalot_v2.srt) |
| 05 | Реактор под трибунами стадиона | 44 с | [mp4](renders/05-chikagskiy-reaktor/05-chikagskiy-reaktor_v2.mp4) | [srt](renders/05-chikagskiy-reaktor/05-chikagskiy-reaktor_v2.srt) |

Скачать одним списком: [релиз v2.0](https://github.com/AliShovk/-/releases/tag/v2.0).

Все файлы: 1080×1920, 30 fps, H.264 (crf 18) + AAC 48 кГц стерео, −14 LUFS.
Спецификации — в `renders/manifest.json`.

## Структура

```
video_engine/                 рабочий движок роликов (текущий)
  engine/flat2d.py            палитра, примитивы, 2D-риг персонажа, плашки, стикеры, зерно
  engine/props.py             стрелки, размерные линии, теги, рельеф, вода, дом, дерево
  engine/kit.py               фоны, рамки-схемы, хук-заголовок, финальный вопрос, шкала
  engine/episode.py           камера, таймлайн, титры, эндкард, рендер кадров в 3 процесса
  engine/score.py             музыка 96 BPM, SFX на смене сцен, микс по RMS
  settings.json               разрешение, fps, палитра, громкости, шрифты, пути
  episodes/NN-slug/           lines.txt, ep_*.py (сцены), settings.json (палитра), audio.py-микс
  tools/make_voice.py         озвучка Edge TTS -> voice/line_XX.wav + voice/lines.json
  tools/build.py              кодирование, loudnorm, gif-петля, контактный лист
  tools/make_srt.py           .srt из тех же таймингов
scenarios/                    сценарии v1: таблица раскадровки + JSON с шотами
renders/NN-slug/              готовые mp4 + srt (audio/ в git не попадает)
docs/style-guide.md           правила стиля, монтажа, текста и звука
assets/fonts/                 Oswald (OFL) — шрифт заголовков и титров
scripts/                      пайплайн v1 (схемы на тёмном фоне) — оставлен как история
```

## Как пересобрать ролик

Порядок жёсткий: тайминги всех сцен считаются от реальной длительности озвучки.

```bash
cd video_engine/episodes/01-poezd
export VIDEO_MULT_SETTINGS=$PWD/settings.json   # палитра и тайминги эпизода

python3 ../../tools/make_voice.py lines.txt      # 1. озвучка -> voice/lines.json
python3 ../../engine/score.py                    # 2. музыка + SFX + микс -> audio/mix.wav
python3 ep_poezd.py --preview                    # 3. сетка кадров в preview/ (быстро)
python3 ep_poezd.py --render --workers 3         # 4. кадры -> frames/ (~4 мин)
python3 ../../tools/build.py                     # 5. out.mp4 + gif + контактный лист
python3 ../../tools/make_srt.py out.srt          # 6. субтитры
```

Зависимости: `pip install -r video_engine/requirements.txt` (pillow, numpy, scipy, edge-tts),
`ffmpeg`/`ffprobe` в PATH. Голос — `ru-RU-DmitryNeural`, темп `+18%`.

Длительность = `max(timeline.min_duration, конец_речи + tail)`. В эпизодных `settings.json`
стоит 44 с, поэтому все пять роликов одинаковой длины.

## Как устроена сцена

Сцена — чистая функция времени: `def scene3(d, t)`. Внутри — рисование примитивами
(`poly`, `rrect`, `circle`, `F.hero`, `PR.arrow`, `PR.tag`), прогресс берётся из
`SCENES[i]` (границы сцены в секундах). Поэтому любой кадр можно отрисовать отдельно
и посмотреть, не запуская рендер.

Что делает кадр живым: медленный push камеры, дрейф, тряска на ударах, поза персонажа,
вторичное движение (дым, пузыри, пыль), появление тегов и стикеров с `back_out`.

Правила арта (полностью — в `docs/style-guide.md`):

- одна палитра на ролик: фон, контур, один акцент (не больше 10 % площади);
- контур 6–8 px на силуэте, 3–4 px на деталях, одинаковый по всему кадру;
- тень — плоская форма `shade(base, 0.84)`, никаких градиентов;
- титры не ниже `y = 1692`, шрифт Oswald, три размера на кадр;
- зерно 3–5 % поверх кадра, иначе плоские заливки выглядят пластиково;
- смена плана каждые 3–5 с: широкий → средний → крупный.

## Сценарии

`scenarios/NN-slug.md` — сценарий для чтения (раскадровка, палитра, звук),
`scenarios/NN-slug.json` — тот же сценарий машиночитаемо. Тайминги в `.md` ориентировочные:
источник правды — `lines.txt` эпизода и `voice/lines.json` после озвучки.

| # | Сценарий | Категория |
| :-- | :--- | :--- |
| 01 | [Секретный ядерный поезд СССР](scenarios/01-yadernyy-poezd-sssr.md) | Инженерия / История |
| 02 | [Наклонная броня танка](scenarios/02-naklonnaya-bronya.md) | Физика / Военное дело |
| 03 | [Озеро, убившее 1700 человек](scenarios/03-ozero-nios.md) | Природа / Катастрофы |
| 04 | [Зачем кашалоту 2 тонны воска](scenarios/04-kashalot.md) | Биология / Глубина |
| 05 | [Реактор под трибунами стадиона](scenarios/05-chikagskiy-reaktor.md) | История / Наука |
