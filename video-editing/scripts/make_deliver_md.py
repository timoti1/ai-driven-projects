#!/usr/bin/env python3
"""make_deliver_md.py — материалы для YouTube (markdown) рядом с видео в deliver/.
  deliver/<ep>-main.md      — основное (длинное) видео: название, описание, главы, ссылки, теги
  deliver/<ep>-condensed.md — короткое видео: название, описание, главы по сценам, ссылки
ENV: VIDPROJ_EPISODE, CONDENSED_META (путь к narration_meta.json для condensed;
     по умолчанию — самый свежий tts/full_*/narration_meta.json)
"""
import glob, json, os, subprocess

V = "/media/timoti/Storage/Work/vidproj"
EP = os.environ.get("VIDPROJ_EPISODE", "episodes/01-etl").rstrip("/")
EP_ID = os.path.basename(EP)
_num = int(EP_ID.split("-")[0]) if EP_ID.split("-")[0].isdigit() else 0
DID = f"ep{_num:02d}-{EP_ID.split('-',1)[1]}" if _num else EP_ID   # ep01-etl, ep03-metadata...
EDIR = f"{V}/{EP}" if os.path.isdir(f"{V}/{EP}") else f"{V}/episodes/{EP_ID}"
CID = EDIR + "/work/condensed"
STYLE = json.load(open(f"{V}/style.json", encoding="utf-8"))
PUB = STYLE.get("publish", {})
LINKS = PUB.get("links", {})
GITHUB = STYLE.get("cards", {}).get("footer_url", LINKS.get("GitHub", ""))

EP_TITLE = {"01-etl": "ETL: от хаоса к порядку",
            "02-formats": "Форматы данных: от CSV до Parquet",
            "03-metadata": "Метаданные: паспорт данных",
            "04-docs": "Документы: текст в данные",
            "05-architecture": "Архитектура и маппинг-документы",
            "06-load": "Загрузка данных: полная и инкрементальная"}.get(EP_ID, f"LearnToCode · {EP_ID}")


def tc(sec):
    s = int(round(sec))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def yt_title():
    for p in (f"{EDIR}/work/publish_payload.json", f"{CID}/../publish_payload.json"):
        if os.path.exists(p):
            try:
                t = (json.load(open(p, encoding="utf-8")).get("title") or "").strip()
                if t: return t
            except Exception: pass
    for p in glob.glob(f"{EDIR}/source/*.info.json"):
        try:
            return json.load(open(p, encoding="utf-8")).get("title", EP_TITLE)
        except Exception: pass
    return EP_TITLE


def links_md():
    out = []
    if GITHUB: out.append(f"- Репозиторий проекта: {GITHUB}")
    tg = LINKS.get("Telegram", "")
    out.append(f"- Telegram: {tg}" if tg else "- Telegram: <заполнить ссылку канала>")
    course = LINKS.get("Материалы курса", "")
    out.append(f"- Материалы курса: {course}" if course else "- Материалы курса: <заполнить ссылку>")
    return "\n".join(out)


def main_md():
    topics = json.load(open(f"{EDIR}/edit/topics_edited.json", encoding="utf-8"))["topics"]
    title = yt_title()
    chapters = "\n".join(f"{tc(t['start'])} {t['title']}" for t in topics)
    ai_line = f"Видео обработано с помощью ИИ: {GITHUB}"
    md = f"""# {title}

**Тип:** основное (длинное) видео · полная лекция, оригинальный голос автора
**Файл:** `deliver/{DID}-main.mp4`
**Длительность:** {tc(sum(t.get('dur_edit', 0) for t in topics) + 23.5)}

## Описание для YouTube

{title}

Полная лекция курса LearnToCode. Монтаж: вырезаны паузы и пустоты, добавлены заставка, содержимое выпуска и финальная карточка.

Темы выпуска (тайм-коды — по смонтированному видео):

{chapters}

{ai_line}

Ссылки:
{links_md()}

## Тайм-коды (главы)

{chapters}

## Ссылки

{links_md()}

## Теги

LearnToCode, ETL, данные, аналитика, data engineering, обучение, лекция
"""
    return md


def condensed_md():
    meta_path = os.environ.get("CONDENSED_META")
    if not meta_path:
        cands = glob.glob(f"{CID}/tts/full_*/narration_meta.json")
        meta_path = max(cands, key=os.path.getmtime) if cands else None
    meta = json.load(open(meta_path, encoding="utf-8")) if meta_path else {"scenes": [], "total": 0}
    script = json.load(open(f"{CID}/script.json", encoding="utf-8"))
    by = {sc["id"]: sc for sc in script["scenes"]}
    t = 4.5  # интро-карточка
    chapters = []
    for ms in meta["scenes"]:
        sc = by.get(ms["id"], {})
        chapters.append(f"{tc(t)} {sc.get('header', ms['id'])}")
        t += ms.get("duration", 0)
    total = t + 9.0
    num = int(EP_ID.split("-")[0])
    title = f"{EP_TITLE} — коротко за {int(round(total/60))} мин | LearnToCode · выпуск {num:02d}"
    chapters_s = "\n".join(chapters)
    main_title = yt_title()
    md = f"""# {title}

**Тип:** короткое (condensed) видео · ИИ-пересказ лекции с процедурной анимацией
**Файл:** `deliver/{DID}-condensed.mp4`
**Длительность:** {tc(total)}

## Название для YouTube

{title}

## Описание для YouTube

Короткий пересказ лекции «{main_title}» (LearnToCode, выпуск {num:02d}): главные мысли за {int(round(total/60))} минут — с схемами, примерами форматов и динамической инфографикой.

Озвучка: синтезированный голос (ИИ). Видео обработано с помощью ИИ.

Тайм-коды:
0:00 Вступление
{chapters_s}

Полная лекция: <ссылка на основное видео выпуска {num:02d}>

{links_md()}

## Тайм-коды (главы)

0:00 Вступление
{chapters_s}

## Ссылки

{links_md()}

## Теги

LearnToCode, ETL, форматы данных, аналитика, data engineering, коротко, ИИ
"""
    return md


def main():
    os.makedirs(f"{V}/deliver", exist_ok=True)
    open(f"{V}/deliver/{DID}-main.md", "w", encoding="utf-8").write(main_md())
    open(f"{V}/deliver/{DID}-condensed.md", "w", encoding="utf-8").write(condensed_md())
    print("md written:", f"deliver/{DID}-main.md", f"deliver/{DID}-condensed.md")


if __name__ == "__main__":
    main()
