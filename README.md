<p align="center">
  <img src="assets/logo.png" alt="Local Procurement Agent (CPU)" width="128" />
</p>

<h1 align="center">Local Procurement Agent (CPU)</h1>

<p align="center">Local procurement assistant for Windows that extracts a purchase request on CPU and keeps SAP save and outbound mail behind an approval gate.</p>

<p align="center">
  <a href="#readme-en"><img alt="English" src="https://img.shields.io/badge/English-EN-0F766E?style=for-the-badge" /></a>
  <a href="#readme-de"><img alt="Deutsch" src="https://img.shields.io/badge/Deutsch-DE-0F766E?style=for-the-badge" /></a>
  <a href="#readme-zh"><img alt="中文" src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-ZH-0F766E?style=for-the-badge" /></a>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="version" src="https://img.shields.io/badge/version-0.8.0-0F172A?style=flat-square" />
  <img alt="status" src="https://img.shields.io/badge/status-internal-B45309?style=flat-square" />
  <img alt="license" src="https://img.shields.io/badge/license-MIT-15803D?style=flat-square" />
</p>

<a id="readme-en"></a>

## English

### Overview

Package name `ziegler-procurement-agent`, version `0.8.0` (`pyproject.toml`). The running API reports `phase` 8. It is aimed at operational purchasing: a buyer types a German, English, or Chinese instruction; the service extracts material, quantity, unit, and delivery date, asks for missing fields, and does not invent supplier, price, or SAP master data. License: MIT, see `LICENSE`.

This tree is the CPU build. It talks to a local llama.cpp server, not to Ollama. The checked-in launcher always starts `Qwen3-1.7B-Q4_K_M.gguf` with 6 threads, context 4096, and 0 GPU layers.

### What it does

- `POST /api/chat` accepts `message` and `use_llm`. With `use_llm` true, `LocalLLMClient` calls `POST {LLM_BASE_URL}/v1/chat/completions` (default `http://127.0.0.1:8080`). Any model error falls back to `deterministic_extract`.
- The deterministic parser reads a material number, a quantity with unit (`Stück`, `pcs`, `个`, `件`, and similar), and a date as `DD.MM.YYYY` or `YYYY-MM-DD`. Language is inferred from the text.
- Required fields are `material_number`, `quantity`, `unit`, and `delivery_date`. Missing fields produce clarification questions in German, English, or Chinese. `ready_for_sap_preview` is true only when those four fields are present. The `real_save` step stays blocked and requires approval.
- `GET /health` returns `{"status":"ok","phase":8,"local_only":true}`.
- Streamlit (`app/dashboard.py`) is a single analysis page titled `本地采购 AI 助手`, with the toggle `使用本地小模型`.
- `agents/quotation_agent.py` compares quote rows in one currency and rejects mixed currencies. `agents/delivery_agent.py` uses `requested date - confirmed date` (early is positive, late is negative) and flags a missing confirmation.
- `MockSAPGateway.preview_po` returns a preview for transaction `ME21N` with `saved: false`. `SAPGUIGateway.save_po` raises `NotImplementedError` after the approval check. `MockOutlook.send` requires an approved status and is an in-memory mock.
- `core/knowledge.py` can ingest text into `data/knowledge.db` (SHA-256 deduplication, SQLite FTS5, citations such as `[name#chunk-N]`). The FastAPI app and the Streamlit page do not call it.
- `core/runtime.py` selects `Qwen3-1.7B Q4_K_M` when RAM is at least 12 GB and free disk is at least 4 GB; otherwise `Qwen3-0.6B Q4_K_M` (context 3072). The launcher does not call this selector.

### Repository layout

```text
app/                 FastAPI (app/main.py) and Streamlit (app/dashboard.py)
agents/              procurement, quotation, and delivery logic
core/                parser, llama.cpp client, approval, audit, knowledge, workflow
database/            SQLite engine helper (not started by the API)
integrations/        mock Outlook and SAP preview; real SAP save disabled
config/settings.yaml local_only, require_approval, sap.dry_run
data/demo/open_pos.csv
prompts/procurement.txt
install_user.ps1
start_local_llm.bat
run_app.bat
tests/               test_api.py, test_core.py, test_safety.py
requirements.txt
LICENSE
```

`install_user.ps1` copies `.env.example` to `.env` when `.env` is missing. `.env.example` is not in this checkout.

### Requirements

- Windows PowerShell for the installer and the two `.bat` launchers.
- Python 3.12 (`requires-python` and `py -3.12` in the installer). No administrator install is required by the script, but company software policy may still block it.
- Network access for the installer to the latest `ggml-org/llama.cpp` GitHub release asset matching `bin-win-cpu-x64.zip`, to `https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf`, and to the package index used by `pip`.
- Python packages in `requirements.txt`: FastAPI, Uvicorn, Pydantic, HTTPX, Streamlit, SQLAlchemy, pandas, openpyxl, PyMuPDF, PyYAML, python-dotenv, MSAL, pytest, and `pywin32` on Windows.

### Quick start

From the project directory:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_user.ps1 -InstallRoot D:\LocalProcurementAI
```

The script creates `D:\LocalProcurementAI` with `runtime`, `models`, and `data`, downloads llama.cpp and the 1.7B GGUF unless `-SkipModel` is set or the file already exists, creates `.venv`, and installs `requirements.txt`.

Then, in two windows:

```text
start_local_llm.bat
run_app.bat
```

`start_local_llm.bat` searches `D:\LocalProcurementAI\runtime` for `llama-server.exe` and listens on `127.0.0.1:8080`. If the executable is missing it prints `llama-server.exe not found. Run install_user.ps1 first.` `run_app.bat` activates `.venv`, starts `uvicorn app.main:app --host 127.0.0.1 --port 8000`, and runs `streamlit run app/dashboard.py` (Streamlit default `http://localhost:8501`).

Deterministic check without a model:

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

Example instruction: `Erstelle eine Bestellung für Material 123456, 10 Stück, Liefertermin 15.12.2026.`

To skip the model in the API, send `"use_llm": false`. In the page, turn off `使用本地小模型`.

### Notes

- Nothing in this tree saves a real SAP purchase order or sends external mail. Do not test unverified SAP GUI element IDs against a production system. `config/settings.yaml` sets `sap.dry_run: true`.
- The model server binds to loopback only. Closing the two console windows stops the processes. The scripts do not install a Windows service.
- Do not place SAP passwords, Microsoft tokens, real quotations, real mailbox exports, or certificates in the project directory. `data/demo/open_pos.csv` is demo input, not a live order book.
- `select_model` can choose the 0.6B model on a smaller disk or less RAM, but `start_local_llm.bat` still points at the 1.7B file. Change the launcher if that file was not downloaded.
- Optional environment variables read by code: `LLM_BASE_URL` (default `http://127.0.0.1:8080`), `LLM_MODEL` (default `local-model`), `LLM_TIMEOUT_SECONDS` (default `120`), `DATABASE_URL` (default `sqlite:///./data/procurement.db`). The chat route does not write that database.
- Company proxies, AppLocker, WDAC, or Defender can block the portable executable or the downloads. The installer does not bypass those controls.

<a id="readme-de"></a>

## Deutsch

### Überblick

Paketname `ziegler-procurement-agent`, Version `0.8.0` (`pyproject.toml`). Die laufende API meldet `phase` 8. Ziel ist die operative Beschaffung: Eine Einkäuferin oder ein Einkäufer gibt eine Anweisung auf Deutsch, Englisch oder Chinesisch ein. Der Dienst extrahiert Material, Menge, Einheit und Liefertermin, fragt fehlende Felder ab und erfindet keine Lieferanten-, Preis- oder SAP-Stammdaten. Lizenz: MIT, siehe `LICENSE`.

Dieser Stand ist die CPU-Variante. Sie spricht einen lokalen llama.cpp-Server an, nicht Ollama. Der mitgelieferte Starter startet immer `Qwen3-1.7B-Q4_K_M.gguf` mit 6 Threads, Kontext 4096 und 0 GPU-Schichten.

### Funktion

- `POST /api/chat` erwartet `message` und `use_llm`. Bei `use_llm` wahr ruft `LocalLLMClient` `POST {LLM_BASE_URL}/v1/chat/completions` auf (Standard `http://127.0.0.1:8080`). Jeder Modellfehler fällt auf `deterministic_extract` zurück.
- Der deterministische Parser liest eine Materialnummer, eine Menge mit Einheit (`Stück`, `pcs`, `个`, `件` und Vergleichbares) sowie ein Datum als `TT.MM.JJJJ` oder `JJJJ-MM-TT`. Die Sprache wird aus dem Text abgeleitet.
- Pflichtfelder sind `material_number`, `quantity`, `unit` und `delivery_date`. Fehlende Felder erzeugen Rückfragen auf Deutsch, Englisch oder Chinesisch. `ready_for_sap_preview` ist nur wahr, wenn diese vier Felder vorliegen. Der Schritt `real_save` bleibt gesperrt und verlangt eine Freigabe.
- `GET /health` liefert `{"status":"ok","phase":8,"local_only":true}`.
- Streamlit (`app/dashboard.py`) ist eine einzelne Analyseseite mit dem Titel `本地采购 AI 助手` und dem Schalter `使用本地小模型`.
- `agents/quotation_agent.py` vergleicht Angebotszeilen in einer Währung und lehnt gemischte Währungen ab. `agents/delivery_agent.py` rechnet `Wunschtermin minus bestätigter Termin` (früher ist positiv, später ist negativ) und markiert eine fehlende Bestätigung.
- `MockSAPGateway.preview_po` liefert eine Vorschau für die Transaktion `ME21N` mit `saved: false`. `SAPGUIGateway.save_po` wirft nach der Freigabeprüfung `NotImplementedError`. `MockOutlook.send` verlangt den Status approved und ist ein Speicher-Mock.
- `core/knowledge.py` kann Text in `data/knowledge.db` aufnehmen (SHA-256-Deduplizierung, SQLite FTS5, Nachweise wie `[name#chunk-N]`). FastAPI und die Streamlit-Seite rufen das Modul nicht auf.
- `core/runtime.py` wählt `Qwen3-1.7B Q4_K_M`, wenn mindestens 12 GB RAM und 4 GB freier Speicher vorhanden sind; sonst `Qwen3-0.6B Q4_K_M` (Kontext 3072). Der Starter verwendet diese Auswahl nicht.

### Verzeichnisstruktur

```text
app/                 FastAPI (app/main.py) und Streamlit (app/dashboard.py)
agents/              Beschaffung, Angebot und Lieferung
core/                Parser, llama.cpp-Client, Freigabe, Audit, Wissen, Ablauf
database/            SQLite-Hilfe (wird von der API nicht gestartet)
integrations/        Outlook-Mock und SAP-Vorschau; echtes SAP-Sichern ist abgeschaltet
config/settings.yaml local_only, require_approval, sap.dry_run
data/demo/open_pos.csv
prompts/procurement.txt
install_user.ps1
start_local_llm.bat
run_app.bat
tests/               test_api.py, test_core.py, test_safety.py
requirements.txt
LICENSE
```

`install_user.ps1` kopiert `.env.example` nach `.env`, wenn `.env` fehlt. `.env.example` liegt in diesem Checkout nicht vor.

### Voraussetzungen

- Windows PowerShell für Installer und die beiden `.bat`-Starter.
- Python 3.12 (`requires-python` und `py -3.12` im Installer). Das Skript verlangt keine Administratorinstallation; die Unternehmensrichtlinie kann sie trotzdem blockieren.
- Netzfreigabe für das aktuelle GitHub-Release von `ggml-org/llama.cpp` mit einem Asset `bin-win-cpu-x64.zip`, für `https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf` und für den von `pip` genutzten Paketindex.
- Python-Pakete in `requirements.txt`: FastAPI, Uvicorn, Pydantic, HTTPX, Streamlit, SQLAlchemy, pandas, openpyxl, PyMuPDF, PyYAML, python-dotenv, MSAL, pytest sowie `pywin32` unter Windows.

### Schnellstart

Im Projektordner:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_user.ps1 -InstallRoot D:\LocalProcurementAI
```

Das Skript legt `D:\LocalProcurementAI` mit `runtime`, `models` und `data` an, lädt llama.cpp und die 1.7B-GGUF, sofern nicht `-SkipModel` gesetzt ist oder die Datei schon existiert, erzeugt `.venv` und installiert `requirements.txt`.

Danach in zwei Fenstern:

```text
start_local_llm.bat
run_app.bat
```

`start_local_llm.bat` sucht `llama-server.exe` unter `D:\LocalProcurementAI\runtime` und lauscht auf `127.0.0.1:8080`. Fehlt die Datei, erscheint `llama-server.exe not found. Run install_user.ps1 first.` `run_app.bat` aktiviert `.venv`, startet `uvicorn app.main:app --host 127.0.0.1 --port 8000` und führt `streamlit run app/dashboard.py` aus (Streamlit-Standard `http://localhost:8501`).

Prüfung ohne Modell:

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

Beispiel: `Erstelle eine Bestellung für Material 123456, 10 Stück, Liefertermin 15.12.2026.`

Ohne Modell an der API `"use_llm": false` senden. Auf der Seite `使用本地小模型` ausschalten.

### Hinweise

- Dieser Stand speichert keine echte SAP-Bestellung und versendet keine externe E-Mail. Ungeprüfte SAP-GUI-Element-IDs nicht gegen ein Produktivsystem testen. `config/settings.yaml` setzt `sap.dry_run: true`.
- Der Modellserver bindet nur an Loopback. Beide Konsolenfenster schließen beendet die Prozesse. Die Skripte richten keinen Windows-Dienst ein.
- Keine SAP-Kennwörter, Microsoft-Token, echten Angebote, echten Postfachexporte oder Zertifikate in den Projektordner legen. `data/demo/open_pos.csv` ist eine Demo-Datei, kein lebendes Bestandsbuch.
- `select_model` kann bei weniger RAM oder Platte das 0.6B-Modell wählen, `start_local_llm.bat` zeigt aber weiter auf die 1.7B-Datei. Den Starter anpassen, wenn diese Datei nicht geladen wurde.
- Vom Code gelesene optionale Variablen: `LLM_BASE_URL` (Standard `http://127.0.0.1:8080`), `LLM_MODEL` (Standard `local-model`), `LLM_TIMEOUT_SECONDS` (Standard `120`), `DATABASE_URL` (Standard `sqlite:///./data/procurement.db`). Die Chat-Route schreibt diese Datenbank nicht.
- Unternehmensproxy, AppLocker, WDAC oder Defender können die portable EXE oder die Downloads blockieren. Der Installer umgeht diese Kontrollen nicht.

<a id="readme-zh"></a>

## 中文

### 概述

包名为 `ziegler-procurement-agent`，版本 `0.8.0`（`pyproject.toml`）。运行中的 API 报告 `phase` 为 8。面向业务采购：采购员输入德语、英语或中文指令后，服务提取物料、数量、单位和交货日期，并对缺失字段提问，不编造供应商、价格或 SAP 主数据。许可证为 MIT，见 `LICENSE`。

本目录是 CPU 版本。它连接本地 llama.cpp 服务，而不是 Ollama。随仓库提供的启动脚本始终以 6 个线程、上下文 4096、GPU 层数 0 启动 `Qwen3-1.7B-Q4_K_M.gguf`。

### 功能

- `POST /api/chat` 接收 `message` 和 `use_llm`。`use_llm` 为真时，`LocalLLMClient` 调用 `POST {LLM_BASE_URL}/v1/chat/completions`（默认 `http://127.0.0.1:8080`）。模型出错时回退到 `deterministic_extract`。
- 确定性解析器读取物料号、带单位的数量（`Stück`、`pcs`、`个`、`件` 等）以及 `DD.MM.YYYY` 或 `YYYY-MM-DD` 日期，并根据文本判断语言。
- 必填字段为 `material_number`、`quantity`、`unit` 和 `delivery_date`。缺失时用德语、英语或中文生成澄清问题。仅当这四项都存在时，`ready_for_sap_preview` 为真。`real_save` 步骤保持阻塞并要求审批。
- `GET /health` 返回 `{"status":"ok","phase":8,"local_only":true}`。
- Streamlit（`app/dashboard.py`）是单页分析界面，标题为 `本地采购 AI 助手`，开关为 `使用本地小模型`。
- `agents/quotation_agent.py` 在单一币种下比较报价行，混合币种会报错。`agents/delivery_agent.py` 按 `要求日期减确认日期` 计算（提前为正，推迟为负），并标记缺少确认。
- `MockSAPGateway.preview_po` 返回事务码 `ME21N` 的预览，且 `saved` 为 false。`SAPGUIGateway.save_po` 在审批检查之后抛出 `NotImplementedError`。`MockOutlook.send` 要求已批准状态，并且只是内存中的模拟。
- `core/knowledge.py` 可以把文本写入 `data/knowledge.db`（SHA-256 去重、SQLite FTS5、形如 `[name#chunk-N]` 的引用）。FastAPI 和 Streamlit 页面没有调用它。
- `core/runtime.py` 在内存至少 12 GB 且剩余磁盘至少 4 GB 时选择 `Qwen3-1.7B Q4_K_M`，否则选择 `Qwen3-0.6B Q4_K_M`（上下文 3072）。启动脚本不使用该选择逻辑。

### 仓库结构

```text
app/                 FastAPI（app/main.py）和 Streamlit（app/dashboard.py）
agents/              采购、报价和交付逻辑
core/                解析器、llama.cpp 客户端、审批、审计、知识库、流程
database/            SQLite 辅助（API 不会启动它）
integrations/        Outlook 模拟和 SAP 预览；真实 SAP 保存已禁用
config/settings.yaml local_only、require_approval、sap.dry_run
data/demo/open_pos.csv
prompts/procurement.txt
install_user.ps1
start_local_llm.bat
run_app.bat
tests/               test_api.py、test_core.py、test_safety.py
requirements.txt
LICENSE
```

当 `.env` 不存在时，`install_user.ps1` 会把 `.env.example` 复制为 `.env`。当前检出中没有 `.env.example`。

### 环境要求

- 安装脚本和两个 `.bat` 启动器使用 Windows PowerShell。
- Python 3.12（`requires-python`，安装脚本使用 `py -3.12`）。脚本本身不要求管理员安装，但公司软件策略仍可能阻止安装。
- 安装时需要能访问 `ggml-org/llama.cpp` 最新 GitHub Release 中名称匹配 `bin-win-cpu-x64.zip` 的文件、`https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf`，以及 `pip` 使用的软件包索引。
- `requirements.txt` 中的 Python 包：FastAPI、Uvicorn、Pydantic、HTTPX、Streamlit、SQLAlchemy、pandas、openpyxl、PyMuPDF、PyYAML、python-dotenv、MSAL、pytest，以及 Windows 上的 `pywin32`。

### 快速开始

在项目目录中：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_user.ps1 -InstallRoot D:\LocalProcurementAI
```

脚本创建 `D:\LocalProcurementAI` 以及其中的 `runtime`、`models` 和 `data`；除非指定 `-SkipModel` 或模型文件已存在，否则下载 llama.cpp 和 1.7B GGUF；然后创建 `.venv` 并安装 `requirements.txt`。

随后打开两个窗口：

```text
start_local_llm.bat
run_app.bat
```

`start_local_llm.bat` 在 `D:\LocalProcurementAI\runtime` 中查找 `llama-server.exe`，并监听 `127.0.0.1:8080`。找不到可执行文件时打印 `llama-server.exe not found. Run install_user.ps1 first.` `run_app.bat` 激活 `.venv`，启动 `uvicorn app.main:app --host 127.0.0.1 --port 8000`，并运行 `streamlit run app/dashboard.py`（Streamlit 默认为 `http://localhost:8501`）。

不启动模型的检查：

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

示例指令：`Erstelle eine Bestellung für Material 123456, 10 Stück, Liefertermin 15.12.2026.`

API 中发送 `"use_llm": false` 可跳过模型。页面上关闭 `使用本地小模型`。

### 说明

- 本目录不会保存真实 SAP 采购订单，也不会发送外部邮件。不要在生产 SAP 上测试未经验证的 SAP GUI 元素 ID。`config/settings.yaml` 中 `sap.dry_run` 为 true。
- 模型服务只绑定本机回环地址。关闭两个控制台窗口即停止进程。脚本不安装 Windows 服务。
- 不要把 SAP 密码、Microsoft 令牌、真实报价、真实邮箱导出或证书放进项目目录。`data/demo/open_pos.csv` 是演示数据，不是在途订单簿。
- 内存或磁盘较小时，`select_model` 可能选择 0.6B 模型，但 `start_local_llm.bat` 仍然指向 1.7B 文件。若未下载该文件，需要修改启动脚本。
- 代码读取的可选环境变量：`LLM_BASE_URL`（默认 `http://127.0.0.1:8080`）、`LLM_MODEL`（默认 `local-model`）、`LLM_TIMEOUT_SECONDS`（默认 `120`）、`DATABASE_URL`（默认 `sqlite:///./data/procurement.db`）。聊天接口不写入该数据库。
- 公司代理、AppLocker、WDAC 或 Defender 可能拦截便携可执行文件或下载。安装脚本不会绕过这些控制。
