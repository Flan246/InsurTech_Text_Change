# 快速开始指南

## 5分钟快速上手

### 第1步：环境配置（5-10分钟）

```bash
# 进入项目目录
cd InsurTech_Text_Change

# 创建并激活虚拟环境
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
# source venv/bin/activate

# 安装所有依赖
pip install -r requirements.txt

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

### 问题1：找不到模块

```bash
# 确保在项目根目录
cd InsurTech_Text_Change

# 确保虚拟环境已激活
# 应该看到 (venv) 在命令提示符前
```

### 问题2：NLTK数据缺失

```bash
python setup_nltk.py
```

### 问题3：爬虫被阻止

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

