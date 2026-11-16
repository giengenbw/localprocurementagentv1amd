# 本地采购 AI 助手：零编程使用手册

本项目面向德国制造业运营采购。它可以在本机分析德语、英语和中文采购指令，提取物料号、数量和交期，提示缺失字段，并为后续 RFQ、报价比较、Outlook 草稿、SAP ME21N 预览和交付跟踪提供安全接口。

> **重要安全边界**：当前版本不会保存真实 SAP 采购订单，也不会自动发送外部邮件。缺少的供应商编号、价格、物料号和 SAP 主数据不会被编造。

## 1. 适配的电脑

本包已按以下电脑配置调整：

- HP ProBook 4 G1a 16 inch Notebook AI PC
- Windows 11 Enterprise 64 位
- AMD Ryzen 5 230，6 核 12 线程
- 16 GB 内存
- AMD Radeon 760M 集成显卡，约 0.5 GB 专用显存
- C 盘空间较少，D 盘空间充足
- 普通公司用户，没有管理员权限

默认使用 **llama.cpp Windows CPU x64 Portable** 和 **Qwen3-1.7B Q4_K_M**。模型约 1.28 GB，使用 6 个 CPU 线程、4K 上下文、0 个 GPU 层。这样可以避免安装 CUDA、ROCm、显卡 SDK 或 Windows 服务。

## 2. 下载包中有什么

```text
app/                    FastAPI 和 Streamlit 界面
agents/                 采购、报价和交付逻辑
core/                   本地模型、验证、审计和知识库
database/               SQLite/SQLAlchemy 接口
integrations/           Outlook 和 SAP 安全接口
config/                 配置模板
data/demo/              合成演示数据
tests/                  自动测试
install_user.ps1        普通用户安装脚本
start_local_llm.bat     启动本地小模型
run_app.bat             启动网页界面
.env.example            环境配置模板
requirements.txt        Python 依赖
```

模型文件没有放进 ZIP，因为它约 1.28 GB。安装脚本会从 Hugging Face 下载。llama.cpp 则从官方 GitHub Release 下载。

## 3. 安装前检查

### 3.1 解压位置

把 ZIP 解压到 D 盘，例如：

```text
D:\ProcurementAgent\ziegler-procurement-agent-full
```

不要解压到：

```text
C:\Program Files
C:\Windows
公司 OneDrive 同步目录
网络共享盘
```

### 3.2 检查 Python

按 `Win + R`，输入：

```text
powershell
```

在蓝色窗口中输入：

```powershell
py -3.12 --version
```

正常应显示类似：

```text
Python 3.12.x
```

如果提示找不到 `py`，请让 IT 安装 **Python 3.12 64-bit for current user only**。不需要管理员权限，但公司软件策略可能要求 IT 软件分发。请不要从未知网站下载 Python。

### 3.3 网络白名单

安装时需要访问：

```text
api.github.com
github.com
objects.githubusercontent.com
huggingface.co
cdn-lfs.huggingface.co
pypi.org
files.pythonhosted.org
```

如被公司代理、AppLocker、WDAC 或 Defender 拦截，请让 IT 放行。脚本不会绕过企业安全策略。

## 4. 第一次安装：一步一步

### 第一步：打开项目目录

在资源管理器中打开项目目录。点击地址栏，输入 `powershell`，按回车。

### 第二步：只对当前窗口允许脚本

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

这不会永久修改 Windows，也不需要管理员权限。关闭这个 PowerShell 后设置自动失效。

### 第三步：运行安装脚本

```powershell
.\install_user.ps1 -InstallRoot D:\LocalProcurementAI
```

脚本会自动：

1. 创建 `D:\LocalProcurementAI`；
2. 下载 llama.cpp Windows CPU x64 Portable；
3. 下载 `Qwen3-1.7B-Q4_K_M.gguf`；
4. 在项目目录创建 `.venv`；
5. 安装 Python 依赖；
6. 从 `.env.example` 创建 `.env`。

预计磁盘占用：

| 内容 | 典型空间 |
|---|---:|
| Qwen3-1.7B 模型 | 约 1.28 GB |
| llama.cpp | 约 25–100 MB |
| Python 虚拟环境 | 约 0.5–1.5 GB |
| 项目与初始数据库 | 小于 200 MB |
| 建议可用空间 | 至少 5 GB |

下载和安装通常需要 5–20 分钟，取决于公司网络和代理速度。

## 5. 每天如何使用

每次使用需要打开两个窗口。

### 窗口一：启动本地 AI 模型

双击：

```text
start_local_llm.bat
```

看到类似内容说明已启动：

```text
server is listening on 127.0.0.1:8080
```

不要关闭这个黑色窗口。它只监听本机地址，局域网其他电脑无法直接访问。

### 窗口二：启动采购助手

双击：

```text
run_app.bat
```

浏览器通常会自动打开：

```text
http://localhost:8501
```

如果没有自动打开，请把以上地址复制到 Edge 浏览器。

### 输入示例

德语：

```text
Erstelle eine Bestellung für Material 123456, 10 Stück, Liefertermin 15.12.2026.
```

中文：

```text
为物料 123456 创建采购需求，数量 10 件，交货日期 2026-12-15。
```

系统将显示：

- 物料号
- 数量
- 单位
- 交期
- 缺少的字段
- SAP 预览是否准备完成
- 必须人工审批的步骤

## 6. 不启动模型也可以使用

如果小模型无法启动，在网页中关闭：

```text
使用本地小模型
```

系统会使用确定性规则解析常见的德语、英语和中文采购指令。这种模式速度快、内存低，但对复杂自然语言的理解能力较弱。

## 7. 性能建议

这台电脑没有适合大模型的独立显卡，因此默认：

```text
CPU threads = 6
context = 4096
GPU layers = 0
```

使用时建议：

- 关闭不需要的浏览器标签页；
- 不要同时运行多个本地模型；
- SAP、Outlook 和 Teams 可继续使用；
- 如果电脑明显变慢，关闭模型窗口，再使用确定性模式；
- 不要把上下文改到 32K，内存会明显增加。

如果 1.7B 模型仍然太慢，可改用 Qwen3-0.6B Q4_K_M，但复杂抽取准确率会下降。

## 8. 安全规则

### 永远不会自动执行

- 不会自动保存真实 SAP 订单；
- 不会自动发送供应商邮件；
- 不会执行 LLM 建议的 PowerShell、CMD 或程序；
- 不会编造供应商号、物料号、价格和 SAP 主数据；
- 不会把真实采购数据上传到 GitHub。

### 不要放进项目目录

- SAP 密码；
- Microsoft 账号密码；
- OAuth Token；
- 真实供应商报价；
- 真实 Outlook 邮件；
- 未经批准的公司文档；
- 证书和私钥。

### 数据位置

默认数据保存在：

```text
D:\LocalProcurementAI\data
```

请根据公司的数据保护、访问控制、备份和留存政策管理这个目录。

## 9. Outlook 功能说明

项目只包含安全接口和 Mock 测试。连接真实 Microsoft 365 前，需要 IT 在 Microsoft Entra ID 建立 Public Client App Registration，并配置 Delegated Permissions。

建议起始权限：

```text
User.Read
Mail.Read
Mail.ReadWrite
offline_access
```

不要默认申请 `Mail.Send`。即使未来配置发送权限，应用仍要求显式人工批准。

## 10. SAP 功能说明

项目当前仅支持安全预览和 Mock：

- 目标事务：ME21N；
- SAP GUI Scripting 必须由 SAP Basis/IT 批准；
- 必须连接已经登录的 SAP GUI Session；
- Element ID 必须在质量系统中验证；
- 不绕过 SAP 权限；
- 真实 Save 当前故意抛出 `NotImplementedError`。

不要在生产 SAP 上测试未经验证的 GUI Element ID。

## 11. 如何运行自动测试

一般用户不需要执行本节。如果 IT 或开发人员需要检查：

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

成功时会看到：

```text
10 passed
```

健康检查：

```text
http://127.0.0.1:8000/health
```

应该返回：

```json
{"status":"ok","phase":8,"local_only":true}
```

## 12. 常见问题

### 双击 BAT 后窗口立即关闭

先打开 PowerShell，在项目目录中手工运行：

```powershell
.\start_local_llm.bat
```

这样可以看到错误信息。

### 提示 llama-server.exe not found

重新运行：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install_user.ps1 -InstallRoot D:\LocalProcurementAI
```

### 下载失败或 403

通常是公司代理或下载白名单。把错误截图交给 IT，并申请放行 GitHub、Hugging Face 和 PyPI。不要使用私人代理绕过公司网络。

### Python 找不到

联系 IT 安装 Python 3.12 x64 的 Current User 版本。安装后重新打开 PowerShell。

### 模型启动但网页分析很慢

首次请求可能较慢。保持 4K 上下文和 6 线程，不要启用 GPU Offload。也可关闭“使用本地小模型”，使用确定性解析。

### 端口被占用

检查是否已打开另一个模型或应用窗口。关闭旧窗口后重试。默认端口：

```text
8080  本地模型
8000  FastAPI
8501  Streamlit
```

### 如何关闭

关闭 `start_local_llm.bat` 和 `run_app.bat` 打开的黑色窗口即可。应用没有安装 Windows 服务，也不会后台自动运行。

## 13. 卸载

1. 关闭所有项目窗口；
2. 删除项目目录；
3. 删除：

```text
D:\LocalProcurementAI
```

项目没有写入 Program Files、没有注册服务、没有修改机器 PATH，因此不需要 Windows“应用和功能”卸载。

## 14. 架构

```mermaid
flowchart LR
  U[采购员] --> UI[Streamlit]
  UI --> A[Procurement Agent]
  A --> L[llama.cpp + Qwen3-1.7B]
  A --> F[确定性 CPU 解析]
  L --> V[Pydantic 验证]
  F --> V
  V --> W[人工审批工作流]
  W -.预览.-> SAP[SAP GUI Mock/Preview]
  W -.草稿.-> O[Outlook Mock/Draft]
  W --> DB[(SQLite)]
```

## 15. 当前限制

- 下载步骤需要批准的互联网访问；
- Python 3.12 必须已由用户或 IT 安装；
- 尚未在你的企业 Microsoft 365 租户验证；
- 尚未在你的 SAP 质量系统验证；
- 真实 SAP Save 被禁用；
- 外部邮件自动发送被禁用；
- 无管理员权限并不意味着可以绕过 AppLocker、WDAC、Defender 或公司代理。

## 16. 给 IT 的检查清单

- 校验项目 ZIP 来源；
- 审查 `install_user.ps1`；
- 允许 Python 3.12 Current User；
- 审查 llama.cpp 官方 Windows CPU x64 Portable；
- 审查 Qwen3-1.7B Q4_K_M GGUF；
- 是否允许在 D 盘执行 Portable EXE；
- 放行必要域名；
- 确认 `127.0.0.1:8080/8000/8501` 本地监听；
- 确认真实采购数据的存储与备份政策；
- 在 SAP Quality System 和测试邮箱完成后续验证。
