#!/usr/bin/env python3
"""Батч из 20 сессий клеток места для урока 2.3 — с битым файлом и выбросами.

Что делает
----------
1. Генерирует N сессий (по умолчанию 20) тем же способом, что и
   `make_place_cell_session.py`: ratinabox, арена 1x1 м, одна клетка места.
2. Портит один файл так, как это бывает в жизни: пустой файл, файл с одной
   колонкой, обрезанный файл, мусор вместо чисел, NaN вместо координат.
3. По желанию добавляет в «здоровые» файлы выбросы: координаты за пределами
   арены, всплеск спайков, дубли и обратный ход времени.
4. Пишет `_manifest.json` — что именно испорчено и в какой строке.

Зачем это нужно
---------------
Урок 2.3 — про батч-обработку: «один битый файл не должен ронять весь
процесс». Чтобы это показать, нужны файлы, которые действительно ломаются
предсказуемым образом. Манифест нужен преподавателю: по нему видно, что
скрипт слушателя должен был обработать 19 файлов и записать одну ошибку.

Запуск
------
    pip install ratinabox
    python make_batch_sessions.py --out data/raw

    # две битых сессии разных типов и выбросы в пяти здоровых
    python make_batch_sessions.py --out data/raw \
        --broken 007:empty --broken 013:one_column --outliers 5

    # быстрый прогон для проверки скрипта (минута вместо двух)
    python make_batch_sessions.py --out /tmp/test --duration 30 --n 3

Результат детерминирован: одинаковые аргументы и `--seed` дают одинаковые
файлы. Это важно, чтобы у всех слушателей совпадали ожидаемые числа.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import make_place_cell_session as single  # нужен sys.path выше

BREAK_MODES = ("empty", "one_column", "truncated", "garbage", "nan")
OUTLIER_KINDS = ("out_of_bounds", "spike_burst", "duplicate_time", "time_travel")

DEFAULT_N = 20
# Сессия, которую по умолчанию портим. Если сессий меньше семи, берём среднюю.
DEFAULT_BROKEN_INDEX = 7

# Сколько строк «портить» одним выбросом. Немного: настоящий артефакт
# трекинга — это единицы кадров, а не половина файла.
OUTLIER_ROWS = 5


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Сгенерировать батч сессий клеток места: с битым файлом и выбросами.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--out", default="data/raw", help="куда положить файлы")
    p.add_argument("--n", type=int, default=DEFAULT_N, help="сколько сессий сделать")
    p.add_argument("--prefix", default="session", help="префикс имени файла")
    p.add_argument("--seed", type=int, default=20260101, help="базовое зерно генератора")
    p.add_argument("--duration", type=float, default=300.0, help="длительность сессии, секунды")
    p.add_argument("--dt", type=float, default=0.05, help="шаг времени, секунды")
    p.add_argument(
        "--broken",
        action="append",
        metavar="NNN:MODE",
        help=(
            "испортить сессию NNN способом MODE "
            f"({', '.join(BREAK_MODES)}); можно повторять. "
            f"По умолчанию: {DEFAULT_BROKEN_INDEX}:empty"
        ),
    )
    p.add_argument(
        "--outliers",
        type=int,
        default=2,
        metavar="K",
        help="добавить выбросы в K здоровых сессий (0 — не добавлять)",
    )
    p.add_argument(
        "--outlier-kind",
        action="append",
        choices=OUTLIER_KINDS,
        help="какой именно выброс добавить; можно повторять. По умолчанию — все по кругу",
    )
    return p.parse_args(argv)


def parse_broken(specs: list[str] | None, n: int) -> dict[int, str]:
    """'007:empty' -> {7: 'empty'}. Номер сессии — 1-based, как в имени файла."""
    if specs is None:
        # По умолчанию — седьмая сессия, а если их меньше — средняя.
        specs = [f"{min(DEFAULT_BROKEN_INDEX, max(1, (n + 1) // 2))}:empty"]

    result: dict[int, str] = {}
    for spec in specs:
        if ":" not in spec:
            raise SystemExit(f"Не разобрал --broken {spec!r}: нужно NNN:MODE")
        number, mode = spec.split(":", 1)
        if not number.isdigit():
            raise SystemExit(f"Не разобрал --broken {spec!r}: номер должен быть числом")
        if mode not in BREAK_MODES:
            raise SystemExit(f"Неизвестный способ порчи {mode!r}; допустимо: {', '.join(BREAK_MODES)}")
        result[int(number)] = mode
    return result


def session_params(index: int, base_seed: int) -> dict:
    """Параметры одной сессии. Разные поля — чтобы карты визуально отличались."""
    rng = np.random.default_rng(base_seed + index)
    return {
        "name": f"{index:03d}",
        "seed": base_seed + index,
        "centre_x": round(float(rng.uniform(0.2, 0.8)), 2),
        "centre_y": round(float(rng.uniform(0.2, 0.8)), 2),
        "width": round(float(rng.uniform(0.28, 0.38)), 2),
        "max_fr": round(float(rng.uniform(15.0, 25.0)), 1),
    }


# --------------------------------------------------------------------------
# порча файлов
# --------------------------------------------------------------------------

def break_file(path: pathlib.Path, mode: str, rows: int) -> dict:
    """Испортить готовый CSV. Возвращает описание того, что сделано."""
    if mode == "empty":
        path.write_text("", encoding="utf-8")
        return {"mode": mode, "detail": "файл обнулён: 0 байт"}

    lines = path.read_text(encoding="utf-8").splitlines()

    if mode == "one_column":
        # Трекер записал только время — остальные колонки потерялись.
        path.write_text("\n".join(line.split(",")[0] for line in lines) + "\n", encoding="utf-8")
        return {"mode": mode, "detail": "оставлена одна колонка t"}

    if mode == "truncated":
        # Запись прервалась: файл есть, но недописан (последняя строка обрублена).
        keep = max(2, len(lines) // 2)
        path.write_text("\n".join(lines[:keep]) + "\n1.23,0.4", encoding="utf-8")
        return {"mode": mode, "detail": f"обрезан до {keep} строк, последняя строка недописана"}

    if mode == "garbage":
        # В файл попал текст (например, лог другой программы).
        idx = len(lines) // 2
        lines[idx] = "WARNING: tracker lost signal, retrying..."
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {"mode": mode, "detail": f"строка {idx + 1} заменена текстом"}

    if mode == "nan":
        # Координаты потерялись: NaN вместо чисел (частая беда с pandas).
        idx = rows // 3
        parts = lines[idx].split(",")
        parts[1] = parts[2] = "nan"
        lines[idx] = ",".join(parts)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {"mode": mode, "detail": f"строка {idx + 1}: x и y заменены на NaN"}

    raise SystemExit(f"Неизвестный способ порчи: {mode}")


# --------------------------------------------------------------------------
# выбросы в здоровых файлах
# --------------------------------------------------------------------------

def add_outlier(path: pathlib.Path, kind: str, seed: int) -> dict:
    """Внести один тип выброса. Данные читаются и пишутся как массив чисел."""
    data = np.loadtxt(path, delimiter=",", skiprows=1)
    if data.ndim != 2 or data.shape[0] < OUTLIER_ROWS * 2:
        return {"kind": kind, "detail": "файл слишком короткий — выброс не добавлен"}

    rng = np.random.default_rng(seed)
    n = data.shape[0]
    rows = np.sort(rng.choice(n, size=OUTLIER_ROWS, replace=False))
    detail = ""

    if kind == "out_of_bounds":
        # Артефакт трекинга: животное «выпрыгнуло» за арену.
        data[rows, 1] = rng.choice([-0.35, 1.42], size=len(rows))
        detail = f"строки {', '.join(str(r + 1) for r in rows)}: x вне арены"

    elif kind == "spike_burst":
        # Электрический артефакт: один отсчёт «настрелял» тысячи спайков.
        data[rows[0], 3] = 5000
        detail = f"строка {rows[0] + 1}: spike = 5000"

    elif kind == "duplicate_time":
        # Дублирование кадров: одно и то же время дважды.
        # Первую строку пропускаем — у неё нет предыдущей.
        dup = rows[rows > 0]
        if dup.size == 0:
            return {"kind": kind, "detail": "выброс не добавлен: подходящих строк нет"}
        data[dup, 0] = data[dup - 1, 0]
        detail = f"строки {', '.join(str(r + 1) for r in dup)}: t повторяет предыдущее"

    elif kind == "time_travel":
        # Часы трекера сбились: время идёт назад.
        data[rows, 0] = data[rows, 0] - 30.0
        detail = f"строки {', '.join(str(r + 1) for r in rows)}: t уменьшено на 30 с"

    else:
        raise SystemExit(f"Неизвестный тип выброса: {kind}")

    np.savetxt(
        path,
        data,
        delimiter=",",
        header="t,x,y,spike",
        comments="",
        fmt=["%.2f", "%.6f", "%.6f", "%d"],
    )
    return {"kind": kind, "rows": [int(r + 1) for r in rows], "detail": detail}


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    broken = parse_broken(args.broken, args.n)

    for number, mode in broken.items():
        if not 1 <= number <= args.n:
            raise SystemExit(f"--broken {number:03d}:{mode} — такой сессии нет (всего {args.n})")
    if args.outliers < 0:
        raise SystemExit("--outliers не может быть отрицательным")

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    healthy = [i for i in range(1, args.n + 1) if i not in broken]
    if args.outliers > len(healthy):
        raise SystemExit(
            f"--outliers {args.outliers}, а здоровых сессий всего {len(healthy)}"
        )

    outlier_kinds = args.outlier_kind or list(OUTLIER_KINDS)
    # Выбросы ставим в детерминированно выбранные «здоровые» сессии.
    pick_rng = np.random.default_rng(args.seed + 999)
    outlier_targets = sorted(pick_rng.choice(healthy, size=args.outliers, replace=False).tolist())

    manifest: list[dict] = []
    for index in range(1, args.n + 1):
        params = session_params(index, args.seed)
        name = f"{args.prefix}_{params['name']}"
        csv_path = out_dir / f"{name}.csv"

        session_args = argparse.Namespace(
            out=str(out_dir),
            name=name,
            seed=params["seed"],
            duration=args.duration,
            dt=args.dt,
            centre_x=params["centre_x"],
            centre_y=params["centre_y"],
            width=params["width"],
            max_fr=params["max_fr"],
            speed=0.12,
        )
        t, pos, rate, spike = single.simulate(session_args)
        single.write_csv(csv_path, t, pos, spike)

        entry: dict = {
            "file": csv_path.name,
            "status": "ok",
            "place_field": {
                "centre_x": params["centre_x"],
                "centre_y": params["centre_y"],
                "width_sigma_m": params["width"],
                "max_rate_hz": params["max_fr"],
            },
            "simulated_mean_rate_hz": round(float(rate.mean()), 3),
            "total_spikes": int(spike.sum()),
        }

        if index in broken:
            entry["status"] = "broken"
            entry["breakage"] = break_file(csv_path, broken[index], len(rate))
        elif index in outlier_targets:
            kind = outlier_kinds[outlier_targets.index(index) % len(outlier_kinds)]
            entry["status"] = "ok_with_outliers"
            entry["outlier"] = add_outlier(csv_path, kind, seed=args.seed + index)

        manifest.append(entry)
        print(f"  {csv_path.name:<20} {entry['status']}")

    manifest_path = out_dir / "_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "generator": "make_batch_sessions.py",
                "n": args.n,
                "duration_s": args.duration,
                "dt_s": args.dt,
                "broken": len(broken),
                "with_outliers": len(outlier_targets),
                "expected_ok": args.n - len(broken),
                "sessions": manifest,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print()
    print(f"Готово: {args.n} файлов в {out_dir}")
    print(f"        битых: {len(broken)} — ожидаемый итог «обработано {args.n - len(broken)}»")
    print(f"        с выбросами: {len(outlier_targets)}")
    print(f"        манифест: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
