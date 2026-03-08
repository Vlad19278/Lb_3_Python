"""
ЛАБОРАТОРНА РОБОТА №3
Студент : Осінський
Варіант : 9  |  Мова перекладу: Indonesian
"""

import asyncio
import platform
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from googletrans import LANGUAGES, Translator

_NAME_TO_CODE = {name.lower(): code for code, name in LANGUAGES.items()}


def CodeLang(lang: str) -> str:
    key = lang.strip().lower()
    if key in LANGUAGES:
        return LANGUAGES[key]
    if key in _NAME_TO_CODE:
        return _NAME_TO_CODE[key]
    return f"невідома мова: {lang}"


def LangDetect(txt: str) -> tuple:
    try:
        det = Translator().detect(txt)
        code = det.lang
        conf = det.confidence or 0.0
        return LANGUAGES.get(code.lower(), "unknown"), code, conf
    except:
        return "error", "", 0.0


def TransLate(string: str, lang: str) -> str:
    key = lang.strip().lower()
    dest = key if key in LANGUAGES else _NAME_TO_CODE.get(key)
    if dest is None:
        return f"Помилка: невідома мова '{lang}'"
    try:
        return Translator().translate(string, dest=dest).text
    except Exception as err:
        return f"Помилка перекладу: {err}"


def _worker_translate(sentence: str, dest: str) -> str:
    try:
        return Translator().translate(sentence, dest=dest).text
    except Exception as e:
        return f"Помилка: {e}"

def _worker_detect(txt: str):
    try:
        return Translator().detect(txt)
    except:
        return None

async def _async_run(txt: str, sentences: list, dest: str) -> list:
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=len(sentences) + 1) as pool:
        jobs = (
            [loop.run_in_executor(pool, _worker_detect, txt)]
            + [loop.run_in_executor(pool, _worker_translate, s, dest) for s in sentences]
        )
        return list(await asyncio.gather(*jobs))

def read_text(path: str):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"  >> Файл '{path}' не знайдено"); return None
    except OSError as e:
        print(f"  >> Помилка читання: {e}"); return None

def to_sentences(text: str) -> list:
    parts = re.split(r'(?<=[.!?»])\s+', text.strip())
    return [p for p in parts if p.strip()]

def resolve_code(lang: str):
    key = lang.strip().lower()
    if key in LANGUAGES:     return key
    if key in _NAME_TO_CODE: return _NAME_TO_CODE[key]
    return None

def line(n=60): print("+" + "-" * n + "+")
def title(txt, n=60): print("|" + txt.center(n) + "|")


def main():
    if platform.system() == "Windows":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    FILE        = "steve_jobs.txt"
    TARGET_LANG = "indonesian"

    line()
    title("ЛАБОРАТОРНА РОБОТА №3")
    title("Осінський   |   Варіант 9   |   Indonesian")
    line()

    text = read_text(FILE)
    if text is None:
        sys.exit(1)

    TxtList = to_sentences(text)
    dest    = resolve_code(TARGET_LANG)

    if dest is None:
        print(f"Невідома мова: {TARGET_LANG}"); sys.exit(1)

    dest_label = LANGUAGES[dest].capitalize()

    print(f"\n  [*] Вхідний файл    : {FILE}")
    print(f"  [*] Кількість символів : {len(text)}")
    print(f"  [*] Кількість речень   : {len(TxtList)}")
    print(f"\n  [*] CodeLang('{TARGET_LANG}') = '{CodeLang(TARGET_LANG)}'")
    print(f"  [*] CodeLang('{dest}')   = '{CodeLang(dest)}'")

    # ── СИНХРОННИЙ ────────────────────────────
    print("\n")
    line()
    title("СИНХРОННИЙ РЕЖИМ")
    line()

    t0 = time.perf_counter()
    lang_name, lang_code, conf = LangDetect(text)
    sync_result = [TransLate(s, dest) for s in TxtList]
    sync_time = time.perf_counter() - t0

    print(f"\n  Мова тексту    >> {lang_name} | код: {lang_code} | confidence: {conf:.2f}")
    print(f"\n  Оригінал тексту:")
    print(f"  {text}")
    print(f"\n  Мова перекладу >> {dest_label} | код: {dest}")
    print(f"\n  Результат перекладу:")
    print(f"  {' '.join(sync_result)}")
    print(f"\n  [час] {sync_time:.4f} сек.")

    # ── АСИНХРОННИЙ ───────────────────────────
    print("\n")
    line()
    title("АСИНХРОННИЙ РЕЖИМ")
    line()

    t1 = time.perf_counter()
    raw = asyncio.run(_async_run(text, TxtList, dest))
    async_time = time.perf_counter() - t1

    detected     = raw[0]
    async_result = raw[1:]

    if detected:
        ac  = detected.lang
        an  = LANGUAGES.get(ac.lower(), "unknown")
        acf = detected.confidence or 0.0
        print(f"\n  Мова тексту    >> {an} | код: {ac} | confidence: {acf:.2f}")
    else:
        print("\n  Мову визначити не вдалось.")

    print(f"\n  Оригінал тексту:")
    print(f"  {text}")
    print(f"\n  Мова перекладу >> {dest_label} | код: {dest}")
    print(f"\n  Результат перекладу:")
    print(f"  {' '.join(async_result)}")
    print(f"\n  [час] {async_time:.4f} сек.")

    # ── ПІДСУМОК ──────────────────────────────
    print("\n")
    line()
    title("ПІДСУМОК ВИКОНАННЯ")
    line()
    print(f"\n  Синхронний режим  ->  {sync_time:.4f} сек.")
    print(f"  Асинхронний режим ->  {async_time:.4f} сек.")
    if async_time > 0:
        print(f"  Прискорення       ->  x{sync_time / async_time:.2f}")
    print()
    line()


if __name__ == "__main__":
    main()