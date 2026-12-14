#!/usr/bin/env python3
"""Кириллические вставки-термины -> английские (латиницей).

Правило пользователя (2026-12-14): термины пишутся по-английски (на экране —
латиницей, вслух — английское произношение). В тексте для синтеза латинский
термин получает русское окончание через дефис (higgs читает «pipeline-ы» как
«пайплайны»): pipeline-а, worker-ы, partition-и.
На экране (items/data/header) — базовое английское слово без окончания.
"""
import json, re, sys, shutil, os

# (стем, английская основа, [особые формы: (regex, замена)]) — длинные раньше общих
STEMS = [
    ("микробатч", "microbatch", []),
    ("батч", "batch", [(r"батчинг\w*", "batching"), (r"батч-", "batch-")]),
    ("стрим", "stream", [(r"стриминг\w*", "streaming"), (r"стримингов", "streaming-ов")]),
    ("партици", "partition", [(r"партиционир\w*", "partitioning")]),
    ("воркер", "worker", []),
    ("скрейпинг", "scraping", []),
    ("скрапинг", "scraping", []),
    ("маппинг", "mapping", []),
    ("стейджинг", "staging", []),
    ("лендинг", "landing", []),
    ("джойн", "join", [(r"джойн\w*", "join")]),
    ("индекс", "index", [(r"индексац\w*", "indexing"), (r"индексир\w*", "index-ировать")]),
    ("кластер", "cluster", [(r"кластеризац\w*", "clustering")]),
    ("кэш", "cache", [(r"кэшир\w*", "caching")]),
    ("снапшот", "snapshot", []),
    ("шардир", "shard", []),
    ("идемпотент", "idempotent", [(r"идемпотентность", "idempotency"), (r"идемпотентности", "idempotency"), (r"идемпотентностью", "idempotency")]),
    ("дашборд", "dashboard", []),
    ("пайплайн", "pipeline", []),
    ("витрин", "data mart", []),
    ("схем", "schema", [(r"схема(?![а-я])", "schema"), (r"схема-", "schema-")]),
]
SUF = r"(?:а|ы|у|е|ом|ой|ов|ам|ами|ах|и|ей|ю|ь|ый|ые|ых|ого|ому|ым|ими|ится|ить|ирован\w*|ирова\w*|уется|уется)?"

def convert_paras(text):
    for stem, base, specials in STEMS:
        for pat, rep in specials:
            text = re.sub(pat, rep, text, flags=re.I)
        text = re.sub(rf"{stem}({SUF})",
                      lambda m, b=base: (b + "-" + m.group(1)) if m.group(1) else b,
                      text, flags=re.I)
    return text

def convert_screen(obj):
    if isinstance(obj, str):
        out = obj
        for stem, base, specials in STEMS:
            for pat, rep in specials:
                out = re.sub(pat, rep, out, flags=re.I)
            out = re.sub(rf"{stem}{SUF}", base, out, flags=re.I)
        return out
    if isinstance(obj, list):
        return [convert_screen(x) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k == "paras" else convert_screen(v)) for k, v in obj.items()}
    return obj

def main():
    path = sys.argv[1]
    s = json.load(open(path, encoding="utf-8"))
    for sc in s["scenes"]:
        sc["paras"] = [convert_paras(p) for p in sc.get("paras", [])]
        sc = convert_screen({k: v for k, v in sc.items() if k != "paras"})
    # применить к не-paras полям
    s2 = json.load(open(path, encoding="utf-8"))
    for i, sc in enumerate(s2["scenes"]):
        sc2 = convert_screen({k: v for k, v in s["scenes"][i].items() if k == "paras"})
    out = {"scenes": []}
    for sc_orig, sc_new in zip(s2["scenes"], s["scenes"]):
        merged = dict(sc_orig)
        merged["paras"] = sc_new["paras"]
        for k in merged:
            if k != "paras":
                merged[k] = sc_new.get(k, merged[k])
        out["scenes"].append(merged)
    for k in s2:
        if k != "scenes": out[k] = s2[k]
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
