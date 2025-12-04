from __future__ import annotations

import timeit
from pathlib import Path
from typing import Callable, Dict, Tuple

TEXT_PATTERNS: Dict[str, Dict[str, Tuple[str, bool]]] = {
    "article-1.txt": {
        "existing": ("алгоритмів у бібліотеках", True),
        "fictional": ("міфічний вигаданий підрядок", False),
    },
    "article-2.txt": {
        "existing": ("рекомендаційної системи є важливою", True),
        "fictional": ("нескінченний надуманий шаблон", False),
    },
}


def boyer_moore(text: str, pattern: str) -> bool:
    if pattern == "":
        return True

    m, n = len(pattern), len(text)
    if m > n:
        return False

    bad_char = {char: idx for idx, char in enumerate(pattern)}
    shift = 0

    while shift <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[shift + j]:
            j -= 1

        if j < 0:
            return True

        mismatch_char = text[shift + j]
        shift += max(1, j - bad_char.get(mismatch_char, -1))

    return False


def knuth_morris_pratt(text: str, pattern: str) -> bool:
    if pattern == "":
        return True

    m, n = len(pattern), len(text)
    if m > n:
        return False

    lps = _build_lps(pattern)
    i = j = 0

    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == m:
                return True
        else:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return False


def _build_lps(pattern: str) -> list[int]:
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

    return lps


def rabin_karp(text: str, pattern: str) -> bool:
    if pattern == "":
        return True

    m, n = len(pattern), len(text)
    if m > n:
        return False

    base = 256
    modulus = 1_000_000_007

    pattern_hash = 0
    window_hash = 0
    high_base = pow(base, m - 1, modulus)

    for i in range(m):
        pattern_hash = (pattern_hash * base + ord(pattern[i])) % modulus
        window_hash = (window_hash * base + ord(text[i])) % modulus

    for i in range(n - m + 1):
        if pattern_hash == window_hash and text[i : i + m] == pattern:
            return True

        if i < n - m:
            leading = (ord(text[i]) * high_base) % modulus
            window_hash = (window_hash - leading + modulus) % modulus
            window_hash = (window_hash * base + ord(text[i + m])) % modulus

    return False


def average_time(func: Callable[[str, str], bool], text: str, pattern: str, runs: int = 100) -> float:
    timer = timeit.Timer(lambda: func(text, pattern))
    total = timer.timeit(number=runs)
    return total / runs


def load_texts(base_path: Path) -> Dict[str, str]:
    texts: Dict[str, str] = {}
    for filename in TEXT_PATTERNS.keys():
        with (base_path / filename).open(encoding="utf-8") as file:
            texts[filename] = file.read()
    return texts


def ensure_patterns_present(texts: Dict[str, str]) -> None:
    for filename, pattern_info in TEXT_PATTERNS.items():
        text = texts[filename]
        for label, (pattern, should_exist) in pattern_info.items():
            in_text = pattern in text
            if should_exist and not in_text:
                raise ValueError(f"Підрядок '{pattern}' ({label}) відсутній у {filename}")
            if not should_exist and in_text:
                raise ValueError(f"Вигаданий підрядок '{pattern}' випадково існує у {filename}")


def run_experiments(texts: Dict[str, str], runs: int = 100) -> Dict[str, Dict[str, Dict[str, float]]]:
    algorithms: Dict[str, Callable[[str, str], bool]] = {
        "Boyer-Moore": boyer_moore,
        "Knuth-Morris-Pratt": knuth_morris_pratt,
        "Rabin-Karp": rabin_karp,
    }

    results: Dict[str, Dict[str, Dict[str, float]]] = {}

    for filename, text in texts.items():
        file_results: Dict[str, Dict[str, float]] = {}
        for label, (pattern, _) in TEXT_PATTERNS[filename].items():
            pattern_results: Dict[str, float] = {}
            for name, func in algorithms.items():
                pattern_results[name] = average_time(func, text, pattern, runs=runs)
            file_results[label] = pattern_results
        results[filename] = file_results

    return results


def summarize(results: Dict[str, Dict[str, Dict[str, float]]]) -> None:
    print("Результати замірів (середній час, сек):")
    print("-" * 60)

    overall_totals = {alg: 0.0 for alg in next(iter(results.values()))["existing"].keys()}

    for filename, patterns in results.items():
        print(f"\n{filename}:")
        for label, timings in patterns.items():
            pattern_desc = "реальний підрядок" if label == "existing" else "вигаданий підрядок"
            print(f"  {pattern_desc}:")
            for alg, timing in sorted(timings.items(), key=lambda item: item[1]):
                print(f"    {alg:<20} -> {timing:.6f}")

        totals = {alg: 0.0 for alg in overall_totals.keys()}
        for timings in patterns.values():
            for alg, timing in timings.items():
                totals[alg] += timing
                overall_totals[alg] += timing

        best_alg = min(totals, key=totals.get)
        print(f"  Найшвидший алгоритм для {filename}: {best_alg} ({totals[best_alg]:.6f} сек сумарно)")

    overall_best = min(overall_totals, key=overall_totals.get)
    print("\nПідсумок по обох текстах:")
    for alg, timing in sorted(overall_totals.items(), key=lambda item: item[1]):
        print(f"  {alg:<20} -> {timing:.6f} сек сумарно")
    print(f"Найшвидший алгоритм загалом: {overall_best}")


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    texts = load_texts(base_dir)
    ensure_patterns_present(texts)
    results = run_experiments(texts, runs=200)
    summarize(results)
