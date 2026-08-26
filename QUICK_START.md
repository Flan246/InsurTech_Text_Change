# 快速开始指南

## 5分钟快速上手

### 第1步：环境配置（5-10分钟）

```bash
# 进入项目目录
cd InsurTech_Text_Change

# 创建并激活虚拟环境
python -m venv venv

# ⚠️ 重要：所有命令必须在同一个终端窗口中执行！

# Windows cmd（推荐）:
# 1. 打开 cmd（不是 PowerShell）
# 2. 在同一个 cmd 窗口中执行以下所有命令：
cd /d D:\cursor_file\InsurTech_Text_Change
venv\Scripts\activate.bat
# 看到 (venv) 前缀后，继续执行：
pip install -r requirements.txt
python setup_nltk.py

# Windows PowerShell:
# 如果使用 PowerShell，需要先激活虚拟环境：
powershell -ExecutionPolicy Bypass -File venv\Scripts\Activate.ps1
# 看到 (venv) 前缀后，继续执行：
pip install -r requirements.txt
python setup_nltk.py

# ⚠️ 注意：cmd 和 PowerShell 是独立的！
# - 在 cmd 中激活的环境不会影响 PowerShell
# - 在 PowerShell 中激活的环境不会影响 cmd
# - 必须在同一个终端窗口中运行所有命令

# Mac/Linux:
# source venv/bin/activate

# 下载NLP数据
python setup_nltk.py

# 下载spaCy模型
python -m spacy download en_core_web_sm
```

### 第2步：测试爬虫（5分钟）

```bash
# 小规模测试（采集50条评论）
python -m src.scraper.trustpilot_scraper

# 或运行完整爬虫（可能需要几小时）
python -m src.scraper.run_scrapers --max-per-company 200 --output data/raw
```

**输出：** `data/raw/insurance_reviews_YYYYMMDD_HHMMSS.csv`

### 第3步：运行分析（30-60分钟）

```bash
# 使用你采集的数据文件
python run_analysis.py --data data/raw/insurance_reviews_20260107_123456.csv
```

**输出位置：**
- 📊 图表: `output/figures/`
- 📈 统计表: `output/tables/`
- 📄 处理数据: `data/processed/`

### 第4步：查看结果

```bash
# Windows
start output/figures/
start output/tables/

# Mac
open output/figures/
open output/tables/

# Linux
xdg-open output/figures/
```

---

## 如果遇到问题

### 问题1：找不到模块或包安装到错误位置

**常见原因：** 在错误的终端窗口中运行命令

**检查方法：**
```bash
# 1. 检查命令提示符前是否有 (venv) 前缀
# 如果没有，说明虚拟环境未激活

# 2. 检查当前使用的 Python 路径
where python
# 应该显示：D:\cursor_file\InsurTech_Text_Change\venv\Scripts\python.exe
# 如果显示系统 Python 路径（包含用户名），说明虚拟环境未激活

# 3. 检查 pip 路径
where pip
# 应该显示：D:\cursor_file\InsurTech_Text_Change\venv\Scripts\pip.exe
```

**解决方案：**
```bash
# 确保在项目根目录
cd /d D:\cursor_file\InsurTech_Text_Change

# 在同一个终端窗口中激活虚拟环境
venv\Scripts\activate.bat

# 确认看到 (venv) 前缀后，再运行其他命令
pip install -r requirements.txt
```

**⚠️ 重要提示：**
- cmd 和 PowerShell 是独立的进程
- 在 cmd 中激活的环境**不会**影响 PowerShell
- 在 PowerShell 中激活的环境**不会**影响 cmd
- **必须在同一个终端窗口中运行所有命令**

### 问题2：NLTK数据缺失

```bash
python setup_nltk.py
```

### 问题3：PowerShell无法激活虚拟环境

**错误信息：** "无法加载文件...因为在此系统上禁止运行脚本"

**解决方案：**
```powershell
# 方法1：临时绕过执行策略
powershell -ExecutionPolicy Bypass -File venv\Scripts\Activate.ps1

# 方法2：使用cmd（推荐）
# 打开cmd（不是PowerShell），然后执行：
venv\Scripts\activate.bat

# 方法3：修改执行策略（需要管理员权限）
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 问题4：安装依赖包失败（UnicodeDecodeError 或构建错误）

**错误信息：** `UnicodeDecodeError: 'utf-8' codec can't decode` 或 `ninja: build stopped` 或 `error: metadata-generation-failed`

**可能原因：**
- 用户路径包含中文（如 `C:\Users\范双双\...`），导致临时文件路径包含中文
- Python 3.13 版本太新，某些包版本不兼容
- 需要从源码编译的包构建失败

**解决方案：**

**方法1：设置临时目录到英文路径（推荐，解决中文路径问题）**

在 cmd 中执行（激活虚拟环境后）：

```cmd
# 设置临时目录到英文路径（如 D:\Temp）
set TMP=D:\Temp
set TEMP=D:\Temp

# 如果 D:\Temp 不存在，先创建
mkdir D:\Temp

# 然后安装依赖
pip install -r requirements.txt
```

**或者一次性执行：**
```cmd
mkdir D:\Temp 2>nul & set TMP=D:\Temp & set TEMP=D:\Temp & pip install -r requirements.txt
```

**方法2：使用预编译的 wheel 包（避免编译，最简单，推荐）**

```cmd
# 直接使用预编译包，不需要编译，避免构建工具问题
pip install --only-binary :all: -r requirements.txt
```

**如果方法2失败（某些包没有预编译版本），尝试：**

```cmd
# 先升级 pip 和 wheel
python -m pip install --upgrade pip wheel

# 然后尝试安装（优先使用预编译包）
pip install --prefer-binary -r requirements.txt
```

**方法3：升级 pip 并使用更新的包版本**

```cmd
# 1. 先升级 pip
python -m pip install --upgrade pip

# 2. 设置临时目录（如果方法1）
set TMP=D:\Temp
set TEMP=D:\Temp

# 3. 安装依赖
pip install -r requirements.txt
```

**方法4：逐个安装核心包（使用预编译版本）**

```cmd
# 先升级 pip
python -m pip install --upgrade pip wheel

# 先安装基础包（这些通常有预编译版本）
pip install --prefer-binary requests beautifulsoup4 nltk

# 安装数据处理包（优先使用预编译版本）
pip install --prefer-binary pandas numpy

# 安装其他包
pip install --prefer-binary -r requirements.txt
```

**方法5：安装构建工具（如果必须从源码编译）**

如果必须从源码编译某些包，需要安装 Visual Studio Build Tools：

1. 下载并安装 [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022)
2. 选择"使用 C++ 的桌面开发"工作负载
3. 安装完成后，重新打开 cmd 并激活虚拟环境
4. 再次尝试安装：`pip install -r requirements.txt`

**注意：** 安装构建工具需要较长时间和较大空间，建议优先使用方法2（预编译包）。

**方法5：永久解决 - 移动项目到英文路径（最佳方案）**

参考 `MIGRATION_GUIDE.md`，将项目移动到完全英文路径（如 `D:\Projects\InsurTech_Text_Change`）

### 问题5：爬虫被阻止

编辑 `config.yaml`：
```yaml
scraping:
  delay_between_requests: 5  # 增加延迟
```

---

## 下一步

1. ✅ 环境配置完成
2. ✅ 数据采集完成
3. ✅ 分析运行完成
4. 📝 **现在：** 基于结果撰写报告

使用提供的模板：`output/report/REPORT_TEMPLATE.md`

---

## 需要帮助？

- 📖 详细指南: `USAGE_GUIDE.md`
- 📋 项目总结: `PROJECT_SUMMARY.md`
- 🔧 配置说明: `config.yaml`（有详细注释）
- 💻 代码示例: 每个模块的`__main__`部分

---

**预计总时间：** 3-4周（包括数据采集和报告撰写）

**最低数据量：** 1,000条理赔相关评论即可开始分析

**推荐数据量：** 8,000+条理赔相关评论

**Good luck! 🚀**

