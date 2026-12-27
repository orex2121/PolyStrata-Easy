import copy
import json
import math
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parent
TERMINAL = ROOT / "PolyStrata" / "terminal"
sys.path.insert(0, str(TERMINAL))

BG = "#181a20"
FG = "#f1f3f8"

# Engine flags are written as user_args, which PolyStrata preserves on setup/update.
ENGINE_FIELDS = [
    ("--max-context", "Контекст, токенов", "integer", 16, 1048576,
     "Максимальный размер контекста. Большое значение требует больше памяти."),
    ("--vram-reserve-mib", "Резерв видеопамяти, МиБ", "integer", 0, 1000000,
     "Видеопамять для Windows и других приложений."),
    ("--threads", "Потоки процессора", "integer", 1, 1024,
     "Число потоков CPU, используемых движком."),
]
SERVER_FIELDS = [
    ("host", "Адрес сервера", "text", None, None, "127.0.0.1 доступен только на этом компьютере."),
    ("api_key", "API-ключ", "secret", None, None, "Пустое поле оставляет сервер без ключа."),
    ("gpu", "Номер GPU", "gpu", 0, 255, "Номер видеокарты. Несколько GPU настраиваются штатным мастером."),
    ("parallel", "Параллельные запросы", "integer", 1, 1024, "Максимум одновременных запросов."),
    ("reasoning_budget_tokens", "Бюджет рассуждений, токенов", "integer", 0, 1048576,
     "Значение по умолчанию для запросов без собственного бюджета."),
]
SAMPLING_FIELDS = [
    ("temperature", "Temperature", "float", 0, 2, "Разнообразие ответа. Клиент может передать своё значение."),
    ("top_p", "Top P", "float", 0, 1, "Ограничение вероятности токенов."),
    ("top_k", "Top K", "integer", 0, 1000000, "Ограничение числа рассматриваемых токенов."),
    ("min_p", "Min P", "float", 0, 1, "Минимальная относительная вероятность токена."),
]


def configs():
    result = []
    for path in sorted(TERMINAL.glob("strata-*.json")):
        try:
            raw = path.read_bytes()
            data = json.loads(raw.decode("utf-8-sig"))
            if isinstance(data, dict) and isinstance(data.get("args"), list) and data.get("exe"):
                result.append((path, data, raw))
        except (OSError, ValueError):
            continue
    return result


def numeric(value, kind, low, high, label):
    try:
        n = int(value) if kind in ("integer", "gpu") else float(value)
    except ValueError:
        raise ValueError(f"{label}: введите число.")
    if not math.isfinite(n) or not low <= n <= high:
        raise ValueError(f"{label}: допустимо от {low} до {high}.")
    return n


def save_config(path, original, baseline, values, fields, user_args):
    if path.read_bytes() != original:
        raise ValueError("Конфигурация изменилась в другой программе. Откройте настройки заново.")
    cfg = copy.deepcopy(baseline)
    user = user_args.capture(cfg)
    sampling = copy.deepcopy(cfg.get("sampling") or {})
    for section, key, label, kind, low, high in fields:
        value = values[(section, key)].strip()
        if section == "engine":
            number = (numeric(value, kind, low, high, label) if kind != "text" else value) if value else None
            user = user_args.set_flag(user, key, number)
        elif section == "sampling":
            if value:
                sampling[key] = numeric(value, kind, low, high, label)
                if key == "top_p" and sampling[key] == 0:
                    raise ValueError("Top P должен быть больше нуля.")
            else:
                sampling.pop(key, None)
        elif section == "vision":
            if isinstance(cfg.get("vision"), dict):
                if value:
                    cfg["vision"][key] = numeric(value, kind, low, high, label)
                else:
                    cfg["vision"].pop(key, None)
        elif section == "boolean":
            if value == "По умолчанию":
                cfg.pop(key, None)
            else:
                cfg[key] = value == "Включено"
        elif kind == "gpu" and isinstance(cfg.get("gpu"), list):
            continue
        elif value:
            cfg[key] = numeric(value, kind, low, high, label) if kind in ("integer", "gpu") else value
        else:
            cfg.pop(key, None)
    if user:
        cfg["user_args"] = user
    else:
        cfg.pop("user_args", None)
    if sampling:
        cfg["sampling"] = sampling
    else:
        cfg.pop("sampling", None)
    temporary = path.with_name(path.name + ".settings.tmp")
    try:
        with temporary.open("x", encoding="utf-8", newline="\n") as file:
            json.dump(cfg, file, ensure_ascii=False, indent=1)
            file.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()
    return cfg, path.read_bytes()


def main():
    root = tk.Tk()
    root.title("Настройки PolyStrata")
    root.geometry("860x780")
    root.minsize(650, 540)
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=FG, font=("Segoe UI", 10))
    style.configure("TButton", font=("Segoe UI", 10), padding=6)
    style.configure("TCombobox", padding=5)
    frame = ttk.Frame(root, padding=18)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="Модель", font=("Segoe UI", 13, "bold")).pack(anchor="w")
    entries = configs()
    def model_label(path, cfg):
        own_models = os.path.normcase(str(ROOT / "data" / "models"))
        is_custom = any(isinstance(arg, str) and os.path.normcase(os.path.dirname(arg)) == own_models
                        for arg in cfg.get("args", []))
        title = str(cfg.get("display_name") or cfg.get("model_name") or path.stem)
        return ("Custom--" if is_custom else "") + title + "  [" + path.stem + "]"

    names = [model_label(p, d) for p, d, _ in entries]
    selected = tk.StringVar()
    picker = ttk.Combobox(frame, textvariable=selected, values=names, state="readonly")
    picker.pack(fill="x", pady=(5, 10))
    info = ttk.Label(frame, text="Изменения вступят в силу при следующем запуске модели. Пустое поле использует значение по умолчанию.",
                     wraplength=760, foreground="#aeb7c6")
    info.pack(fill="x", pady=(0, 10))
    body = ttk.Frame(frame)
    body.pack(fill="both", expand=True)
    canvas = tk.Canvas(body, bg=BG, highlightthickness=0)
    scrollbar = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    content = ttk.Frame(canvas)
    window = canvas.create_window((0, 0), window=content, anchor="nw")
    content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))
    footer = ttk.Frame(frame)
    footer.pack(fill="x", pady=(12, 0))
    status = ttk.Label(footer, text="", foreground="#aeb7c6")
    status.pack(side="left", fill="x", expand=True)
    save_button = ttk.Button(footer, text="Сохранить")
    save_button.pack(side="right")
    fields, values = [], {}
    active = {"index": None}
    drafts = {}

    def remember():
        if active["index"] is not None:
            drafts[active["index"]] = {key: var.get() for key, var in values.items()}

    def render(_event=None):
        remember()
        for child in content.winfo_children():
            child.destroy()
        fields.clear()
        values.clear()
        index = picker.current()
        if index < 0:
            return
        active["index"] = index
        path, cfg, _ = entries[index]
        try:
            from strata_control import user_args
        except ImportError as error:
            messagebox.showerror("PolyStrata", str(error), parent=root)
            return
        groups = user_args.groups(user_args.merge(cfg.get("args"), user_args.capture(cfg)))
        flags = {g[0]: g[1] for g in groups if len(g) == 2}
        sampling = cfg.get("sampling") if isinstance(cfg.get("sampling"), dict) else {}
        model_engine = Path(str(cfg.get("exe", ""))).name.lower()
        engine = list(ENGINE_FIELDS)
        if not model_engine.startswith("strata-poly"):
            engine = [field for field in engine if field[0] == "--max-context"]
            engine.append(("--pool-workers", "Потоки процессора", "integer", 1, 1024,
                           "Число потоков для обработки экспертов."))
        if model_engine.startswith("strata-poly") and cfg.get("arch") == "qwen4exp":
            engine.append(("--kv", "Формат KV-кэша", "kv", None, None,
                           "fp16, q8_0, q4_0, nvfp4. Поддержка зависит от модели и GPU."))
        sections = [("Движок", "engine", engine), ("Сервер", "server", SERVER_FIELDS),
                    ("Генерация", "sampling", SAMPLING_FIELDS)]
        if isinstance(cfg.get("vision"), dict):
            sections.append(("Изображения", "vision", [
                ("max_tokens", "Лимит токенов изображения", "integer", 0, 16384,
                 "Ноль снимает ограничение; модель может иметь собственный предел.")]))
        sections.append(("Дополнительно", "boolean", [
            ("api_monitor", "Монитор API-запросов", "boolean", None, None,
             "Включает /api-monitor и хранение последних запросов в памяти."),
            ("fit_max_tokens", "Подгонять длину ответа", "boolean", None, None,
             "Уменьшает запрос ответа, если он не помещается в контекст."),
            ("reasoning_close_retry", "Повтор при незавершённых рассуждениях", "boolean", None, None,
             "Повторить запрос, когда модель не завершила блок рассуждений.")]))
        saved = drafts.get(index, {})
        for title, section, definitions in sections:
            ttk.Label(content, text=title, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 4))
            for key, label, kind, low, high, description in definitions:
                if section == "server" and key == "gpu" and isinstance(cfg.get("gpu"), list):
                    continue
                if section == "engine":
                    current = flags.get(key, "")
                elif section == "sampling":
                    current = sampling.get(key, "")
                elif section == "vision":
                    current = cfg["vision"].get(key, "")
                elif section == "boolean":
                    current = "По умолчанию" if key not in cfg else ("Включено" if cfg[key] else "Выключено")
                else:
                    current = cfg.get(key, "")
                value = tk.StringVar(value=saved.get((section, key), str(current)))
                values[(section, key)] = value
                fields.append((section, key, label, kind, low, high))
                row = ttk.Frame(content)
                row.pack(fill="x", pady=(3, 0))
                ttk.Label(row, text=label, width=30).pack(side="left", anchor="n")
                if kind in ("boolean", "kv"):
                    options = ("По умолчанию", "Включено", "Выключено") if kind == "boolean" else ("", "fp16", "q8_0", "q4_0", "nvfp4")
                    control = ttk.Combobox(row, textvariable=value, values=options, state="readonly", width=25)
                else:
                    control = ttk.Entry(row, textvariable=value, width=28, show="*" if kind == "secret" else "")
                control.pack(side="left", fill="x", expand=True)
                ttk.Label(content, text=description, foreground="#aeb7c6", wraplength=740).pack(anchor="w", padx=(5, 0), pady=(2, 4))
        status.config(text=str(cfg.get("model_name", "")))

    def save():
        index = picker.current()
        if index < 0:
            return
        from strata_control import user_args
        path, baseline, original = entries[index]
        try:
            # KV values are constrained by the read-only selector.
            converted = [(sec, key, label, "text" if kind == "kv" else kind, lo, hi)
                         for sec, key, label, kind, lo, hi in fields]
            cfg, raw = save_config(path, original, baseline, {k: v.get() for k, v in values.items()}, converted, user_args)
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror("Не удалось сохранить", str(error), parent=root)
            return
        entries[index] = (path, cfg, raw)
        remember()
        status.config(text="Сохранено. Перезапустите модель.")

    picker.bind("<<ComboboxSelected>>", render)
    save_button.config(command=save)
    if entries:
        picker.current(0)
        render()
    else:
        picker.config(state="disabled")
        save_button.config(state="disabled")
        status.config(text="Установленных моделей пока нет. Сначала запустите _Install.bat или добавьте модель через _Add-Custom-Models.bat.")
    root.mainloop()


if __name__ == "__main__":
    main()
