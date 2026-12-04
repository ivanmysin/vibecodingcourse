#!/usr/bin/env python3
"""Одна синтетическая «сессия» клетки места — данные для урока 2.1.

Что делает
----------
1. Запускает ratinabox: животное случайно ходит по квадратной арене 1x1 м.
2. Ставит одну клетку места (place cell) с полем в известной точке арены.
3. Считает мгновенную частоту разряда этой клетки в каждой точке траектории.
4. Превращает частоту в спайки (пуассоновский процесс) и сохраняет всё в CSV.

На выходе — два файла:

    <out>/session_001.csv        сырые данные: t, x, y, spike
    <out>/session_001_meta.json  истинные параметры («правильный ответ»)

CSV — это то, с чем работает слушатель в уроке 2.1: строит карту активации
по статье Skaggs et al. (1993) и проверяет, что восстановленное поле совпало
с истинным из meta.json.

Почему данные генерируются заранее
----------------------------------
Важно, чтобы у всех слушателей были ОДНИ И ТЕ ЖЕ файлы. Поэтому генерация
делается до урока, а не агентом во время демонстрации.

Запуск
------
    pip install ratinabox
    python make_place_cell_session.py --out data/raw

Результат детерминирован: одинаковый --seed даёт одинаковый файл
(при той же версии ratinabox и numpy, см. requirements.txt).
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from importlib.metadata import PackageNotFoundError, version

import numpy as np
import ratinabox
from ratinabox.Agent import Agent
from ratinabox.Environment import Environment
from ratinabox.Neurons import PlaceCells

# ratinabox печатает приветствие при каждом создании объекта — в скрипте
# генерации это лишний шум, поэтому выключаем.
ratinabox.verbose = False

ARENA_SIZE_M = 1.0


def package_version(name: str) -> str:
    """Версия установленного пакета; у ratinabox нет атрибута __version__."""
    try:
        return version(name)
    except PackageNotFoundError:
        return "unknown"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Сгенерировать одну сессию клетки места (ratinabox) в CSV.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--out", default="data/raw", help="куда положить файлы")
    p.add_argument("--name", default="session_001", help="имя сессии без расширения")
    p.add_argument("--seed", type=int, default=20260101, help="зерно генератора")
    p.add_argument("--duration", type=float, default=600.0, help="длительность, секунды")
    p.add_argument("--dt", type=float, default=0.05, help="шаг времени, секунды (0.05 = 20 Гц)")
    p.add_argument("--centre-x", type=float, default=0.65, help="центр поля, метры (0..1)")
    p.add_argument("--centre-y", type=float, default=0.65, help="центр поля, метры (0..1)")
    p.add_argument(
        "--width",
        type=float,
        default=0.15,
        help="sigma поля места, метры (у реальных клеток ~0.1–0.2 м)",
    )
    p.add_argument("--max-fr", type=float, default=20.0, help="максимальная частота, Гц")
    p.add_argument("--speed", type=float, default=0.12, help="средняя скорость, м/с")
    return p.parse_args(argv)


def simulate(args: argparse.Namespace) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Вернуть (t, pos[N,2], rate[N], spike[N])."""
    # Один seed на всё: и на движение, и на спайки.
    np.random.seed(args.seed)
    rng = np.random.default_rng(args.seed)

    env = Environment(
        params={
            "aspect": 1.0,
            "scale": ARENA_SIZE_M,
            "boundary_conditions": "solid",
        }
    )
    agent = Agent(
        env,
        params={
            "dt": args.dt,
            "speed_mean": args.speed,
            "speed_std": 0.04,
        },
    )

    cell = PlaceCells(
        agent,
        params={
            "n": 1,
            # Поле задано вручную: мы заранее знаем «правильный ответ».
            "place_cell_centres": np.array([[args.centre_x, args.centre_y]]),
            "widths": args.width,
            "max_fr": args.max_fr,
        },
    )

    n_steps = round(args.duration / args.dt)
    t = np.arange(n_steps) * args.dt
    pos = np.zeros((n_steps, 2))
    rate = np.zeros(n_steps)

    for i in range(n_steps):
        agent.update()
        pos[i] = agent.pos
        # get_state() возвращает массив (n_cells, 1) — берём единственную клетку.
        rate[i] = cell.get_state()[0, 0]

    # Частота (Гц) * шаг (с) = ожидаемое число спайков за шаг.
    spike = rng.poisson(rate * args.dt)
    return t, pos, rate, spike


def write_csv(path: pathlib.Path, t, pos, spike) -> None:
    """Записать t,x,y,spike. Разделитель — запятая, точка в дробях."""
    table = np.column_stack([t, pos[:, 0], pos[:, 1], spike])
    header = "t,x,y,spike"
    np.savetxt(
        path,
        table,
        delimiter=",",
        header=header,
        comments="",
        fmt=["%.2f", "%.6f", "%.6f", "%d"],
    )


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if not (0.0 < args.centre_x < 1.0 and 0.0 < args.centre_y < 1.0):
        print("Центр поля должен быть внутри арены: 0 < centre < 1.", file=sys.stderr)
        return 2

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    t, pos, rate, spike = simulate(args)

    csv_path = out_dir / f"{args.name}.csv"
    write_csv(csv_path, t, pos, spike)

    meta = {
        "session": args.name,
        "generator": "make_place_cell_session.py",
        "seed": args.seed,
        "duration_s": args.duration,
        "dt_s": args.dt,
        "samples": len(t),
        "arena": {"width_m": ARENA_SIZE_M, "height_m": ARENA_SIZE_M, "units": "metres"},
        "place_field": {
            "centre_x": args.centre_x,
            "centre_y": args.centre_y,
            "width_sigma_m": args.width,
            "max_rate_hz": args.max_fr,
        },
        "simulated_mean_rate_hz": round(float(rate.mean()), 3),
        "total_spikes": int(spike.sum()),
        "columns": ["t", "x", "y", "spike"],
        "column_units": {
            "t": "seconds",
            "x": "metres",
            "y": "metres",
            "spike": "count per sample (0..n)",
        },
        "ratinabox_version": package_version("ratinabox"),
        "numpy_version": np.__version__,
    }
    meta_path = out_dir / f"{args.name}_meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Готово: {csv_path}")
    print(f"        {meta_path}")
    print(
        f"        {len(t)} строк, {int(spike.sum())} спайков, "
        f"средняя частота {rate.mean():.2f} Гц"
    )
    print(f"        поле клетки: ({args.centre_x:.2f}, {args.centre_y:.2f}) м, sigma {args.width:.2f} м")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
