![PolyStrata monitor showing model speed and resource usage](assets/polystrata-dashboard.png)

# PolyStrata-Easy for Windows

A portable Windows setup for [PolyStrata](https://github.com/simplexai-labs/PolyStrata). Run supported models locally, adjust their settings and connect applications such as ZCode.

🇬🇧 [English](#-english) | 🇷🇺 [Русский](#-русский)

---

## 🇬🇧 English

### ✨ Features

- Portable Python, Git, model files, engine and caches in the installation folder. A compatible GPU driver is required on the computer.
- Model family launchers offer available quantizations. Downloaded variants are marked [DOWNLOADED]. An installed variant gets its own <code>__run-&lt;variant&gt;.bat</code> launcher.
- <code>_Settings-PolyStrata.bat</code> opens graphical settings for installed models. Available fields depend on the model configuration.
- <code>_Update.bat</code> checks the current PolyStrata release, asks before changing versions and checks its expected structure. Model files and configurations remain in the portable folder.
- The console displays the server address, Model ID, context size and suggested client settings after loading.
- The local server provides OpenAI-compatible and Anthropic-compatible APIs and a browser monitor.

### 💻 Requirements

- Windows x64, a supported NVIDIA or AMD GPU and a compatible driver. GPU support varies by model and engine.
- Internet access for installation, updates and model downloads.
- Enough disk space, RAM and VRAM for the selected model and context. Model downloads can require tens of gigabytes.
- A compatible prebuilt engine for the selected configuration. The portable setup stops if a suitable release binary is unavailable.

### 📦 Installation and launch

1. Download all repository files into a writable folder and run <code>_Install.bat</code>. Follow the PolyStrata setup prompts to choose a model and quantization.
2. Run a model family BAT file to choose a variant. Once configured, the variant also has a <code>__run-&lt;variant&gt;.bat</code> file in the main folder.
3. Keep the server console open. With the default settings, open <http://127.0.0.1:8080/> for the monitor. The console shows the actual address and model information.
4. To change settings, open <code>_Settings-PolyStrata.bat</code>, choose an installed model and click **Сохранить**. Restart the model to apply changes.
5. Run <code>_Update.bat</code> to check for a new PolyStrata release.

Model weights are stored under <code>data\models</code> in the same folder as the launcher. Each downloaded variant normally has its own subfolder.

### 📂 Your own GGUF models

Place compatible <code>.gguf</code> files directly in <code>data\models</code> and run <code>_Add-Custom-Models.bat</code>. It creates <code>__ModelsFolder--&lt;filename&gt;.bat</code> launchers without overwriting existing files. For a split model, place every shard together with the original names.

Run the new BAT file and follow the setup prompts. PolyStrata inspects the GGUF and decides whether its architecture and quantization are supported. Once configured, the model appears in <code>_Settings-PolyStrata.bat</code> with a <code>Custom--</code> prefix.

### 🔌 Connecting ZCode

Use the values printed by the server console. With the default address:

| Setting | Value |
| --- | --- |
| Base URL | <code>http://127.0.0.1:8080/v1</code> |
| API format | Chat Completions (<code>/chat/completions</code>) |
| API key | Not required unless configured; <code>local</code> can be used by clients that require a value |
| Model ID | The ID printed in the console or returned by <code>/v1/models</code> |
| Context window and output limit | Use the values printed for the running model |

### ⚖️ Credits

[PolyStrata](https://github.com/simplexai-labs/PolyStrata) and its contributors provide the engine and upstream setup. Python, Git, GPU libraries and models have their own licenses. Model weights are obtained separately.

[⬆ Back to language selection](#polystrata-easy-for-windows)

---

## 🇷🇺 Русский

Портативная сборка [PolyStrata](https://github.com/simplexai-labs/PolyStrata) для запуска поддерживаемых моделей в Windows, настройки параметров через графическое окно и подключения к ZCode и другим приложениям.

### ✨ Возможности

- Портабельные Python, Git, движок, модели и кэши находятся внутри папки сборки. На компьютере нужен совместимый драйвер видеокарты.
- BAT-файлы семейств позволяют выбрать квантизацию. Скачанные варианты отмечаются [DOWNLOADED]. Для установленного варианта создаётся отдельный файл <code>__run-&lt;вариант&gt;.bat</code>.
- <code>_Settings-PolyStrata.bat</code> открывает графические настройки установленных моделей. Набор параметров зависит от конфигурации модели.
- <code>_Update.bat</code> проверяет выпуск PolyStrata, запрашивает подтверждение перед сменой версии и проверяет ожидаемую структуру. Модели и конфигурации остаются в папке сборки.
- После загрузки модели консоль показывает адрес сервера, Model ID, размер контекста и рекомендации для клиента.
- Локальный сервер предоставляет API, совместимый с OpenAI и Anthropic, и веб-монитор.

### 💻 Системные требования

- Windows x64, поддерживаемая видеокарта NVIDIA или AMD и совместимый драйвер. Поддержка зависит от модели и движка.
- Интернет для установки, обновления и скачивания моделей.
- Достаточно места на диске, оперативной памяти и видеопамяти для выбранной модели и контекста. Модели могут занимать десятки гигабайт.
- Совместимый готовый движок для выбранной конфигурации. Если подходящего бинарного файла выпуска нет, портативный установщик сообщит об этом.

### 📦 Установка и запуск

1. Скачайте все файлы репозитория в доступную для записи папку и запустите <code>_Install.bat</code>. В мастере PolyStrata выберите модель и квантизацию.
2. Запустите BAT-файл семейства модели и выберите вариант. После настройки в корне появится отдельный файл <code>__run-&lt;вариант&gt;.bat</code>.
3. Оставьте консоль сервера открытой. При настройках по умолчанию монитор доступен по адресу <http://127.0.0.1:8080/>. Фактический адрес и сведения о модели выводятся в консоли.
4. Для изменения параметров откройте <code>_Settings-PolyStrata.bat</code>, выберите установленную модель и нажмите **«Сохранить»**. Перезапустите модель, чтобы применить изменения.
5. Для проверки обновлений запустите <code>_Update.bat</code>.

Скачанные модели находятся в <code>data\models</code> внутри папки сборки. Для каждого варианта обычно создаётся отдельная подпапка.

### 📂 Свои модели GGUF

Поместите совместимые файлы <code>.gguf</code> непосредственно в <code>data\models</code> и запустите <code>_Add-Custom-Models.bat</code>. Для них будут созданы файлы <code>__ModelsFolder--&lt;имя файла&gt;.bat</code>. Существующие файлы запуска сохраняются. Если модель разделена на части, положите их рядом с исходными именами.

Запустите созданный BAT-файл и следуйте мастеру. PolyStrata проверит GGUF и определит поддержку архитектуры и квантизации. После настройки модель появится в <code>_Settings-PolyStrata.bat</code> с префиксом <code>Custom--</code>.

### 🔌 Подключение ZCode

Используйте значения из консоли запущенной модели. При адресе по умолчанию:

| Настройка | Значение |
| --- | --- |
| Base URL | <code>http://127.0.0.1:8080/v1</code> |
| API format | Chat Completions (<code>/chat/completions</code>) |
| API key | Не требуется, если ключ не задан. Для клиентов, которым нужно значение, можно указать <code>local</code> |
| Model ID | Из консоли или ответа <code>/v1/models</code> |
| Context window и Max output tokens | Значения из консоли работающей модели |

### ⚖️ Авторы и сторонние компоненты

[PolyStrata](https://github.com/simplexai-labs/PolyStrata) и участники проекта разрабатывают движок и исходный установщик. Python, Git, библиотеки GPU и модели распространяются на условиях своих лицензий. Веса моделей скачиваются отдельно.

[⬆ Вернуться к выбору языка](#polystrata-easy-for-windows)
