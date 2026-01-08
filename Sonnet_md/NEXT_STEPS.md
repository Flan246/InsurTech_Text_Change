# 🚀 下一步行动指南

**当前状态**: 初步分析完成，数据量不足  
**目标**: 将AI样本从64条增加到150-250条

---

## ✅ 已完成的优化

我已经为你完成了以下优化：

### 1. **扩展了目标公司** (config.yaml)
- 新增: Hippo, Next Insurance, Sure
- 新增: Liberty Mutual, Farmers Insurance

### 2. **增强了关键词** (config.yaml)
- AI关键词: chatbot, instant settlement, photo estimate, mobile app
- 理赔关键词: claims process, filed a claim, claim experience

### 3. **优化了分类器** (classifier.py)
- 新增 10+ 个AI检测关键词
- 改进分类逻辑（2+关键词 = 强信号）
- 加入公司类型启发式判断
- Unknown样本会被更智能地重分类

### 4. **创建了专项采集脚本** (targeted_collection.py)
- 专注科技公司
- 每公司500条（vs 之前200条）
- 更激进的AI关键词过滤

---

## 🎯 推荐方案：继续采集（5分钟设置）

### 方案1️⃣: 专项AI采集（最推荐）

```bash
# 在虚拟环境中运行
cd D:\cursor_file\InsurTech_Text_Change
venv\Scripts\activate

# 运行专项采集脚本（专注AI理赔）
python -m src.scraper.targeted_collection

# 预期结果:
# - 科技公司每家 300-500 条
# - Reddit AI主题 200-300 条
# - 总计新增 2000-3000 条原始数据
# - 去重后增加 1000-1500 条有效数据
# - AI样本可达 150-250 条 ✅
```

**优点**:
- ✅ 专门针对AI理赔优化
- ✅ 自动过滤无关内容
- ✅ 效率最高

**时间**: 2-4 小时（可后台运行）

---

### 方案2️⃣: 标准采集增量版

```bash
# 提高每公司采集量
python -m src.scraper.run_scrapers --max-per-company 500

# 预期结果:
# - 每家公司 500 条（vs 之前200条）
# - 覆盖所有公司（科技+传统）
# - 更全面但效率略低
```

**优点**:
- ✅ 数据更全面
- ✅ 包含对照组（传统公司）

**时间**: 3-6 小时

---

### 方案3️⃣: 分批次采集（谨慎推荐）

如果担心网络中断或时间限制：

```bash
# 第一批：只采集科技公司（修改config.yaml）
# 注释掉传统公司
python -m src.scraper.run_scrapers --max-per-company 500

# 第二批：只采集传统公司
# 注释掉科技公司
python -m src.scraper.run_scrapers --max-per-company 300
```

**注意**: 
- ⚠️ 需要手动修改config.yaml
- ⚠️ 分两次运行，时间更长

---

## 📊 采集后的分析

### 1. 重新运行完整分析

```bash
# 合并所有数据（包括之前的768条 + 新采集的）
python run_analysis.py --data "data/raw/*.csv"

# 系统会自动：
# ✅ 加载所有CSV文件
# ✅ 合并去重
# ✅ 使用新的分类器重新分类
# ✅ 生成所有分析和图表
```

### 2. 检查改进效果

查看输出中的关键指标：

```
[2/8] Text preprocessing...
After deduplication: XXXX    ← 期望 > 1500

[3/8] Classifying claims...
ai          XXX              ← 期望 > 150
manual      XXX              ← 期望 > 200  
unknown     XXX              ← 期望 < 20%
```

### 3. 如果AI样本仍然不足

**Plan B 选项**:

#### 选项 A: 手动重分类部分Unknown
```bash
# 查看Unknown样本
python -c "
import pandas as pd
df = pd.read_csv('data/processed/insurance_reviews_clean.csv')
unknown = df[df['claim_type'] == 'unknown']
print(unknown[['company', 'review_text_clean']].head(20))
"

# 手动检查这些评论，如果明显是AI理赔，可以标注
```

#### 选项 B: 使用公司类型作为代理
```python
# 在分析中加入公司类型维度
tech_companies = ['Lemonade', 'Root', 'Metromile', 'Hippo']
df['company_type'] = df['company'].apply(
    lambda x: 'tech' if x in tech_companies else 'traditional'
)

# 对比科技公司 vs 传统公司
# 这可以作为AI vs Manual的近似替代
```

#### 选项 C: 聚焦现有发现
如果时间紧迫，当前64个AI样本也能支撑：
- ✅ 效应量已经很大（Cohen's d > 1.0）
- ✅ p值显著（< 0.001）
- ✅ 可以写成"探索性研究"
- ⚠️ 在局限性部分说明样本限制

---

## 📝 分析后的报告撰写

### 1. 填写报告模板

```bash
# 打开报告模板
notepad output/report/REPORT_TEMPLATE.md

# 或使用你喜欢的编辑器
# 模板已经包含所有章节框架
```

### 2. 关键章节填写指南

#### **方法论部分**:
```markdown
### 数据采集
- 数据源: Trustpilot, Reddit
- 目标公司: 7家（3家科技，4家传统）
- 采集时间: 2026年1月
- 最终样本: [填写实际数量] 条去重后的评论

### 分类方法
- 规则基础 + 关键词匹配
- AI关键词: app, instant, automated, photo claim等
- Manual关键词: adjuster, inspector, slow, paperwork等
- 验证: [填写实际的AI/Manual分布]
```

#### **结果部分**:
直接引用你的分析输出：

```markdown
### 主要发现

**H1: AI理赔提高了用户满意度**
- AI理赔平均评分: 3.73 vs Manual: 1.78
- 差异显著: Mann-Whitney U, p < 0.001
- 效应量: Cohen's d = 1.29 (large)
- ✅ 支持假设

**H2: AI理赔降低了感知风险**
- 风险感知指数: AI: 0.21 vs Manual: 0.27
- 差异显著: p < 0.001
- 效应量: Cohen's d = 0.81 (large)
- ✅ 支持假设，透明度确实降低了感知风险

**H3: 速度是关键因素**
- 速度净分: AI: 0.77 vs Manual: -0.51
- 效应量: Cohen's d = 1.73 (极大)
- ✅ 速度优势是AI理赔的核心价值
```

### 3. 可视化图表

所有图表会自动保存在 `output/figures/`:
- `sentiment_comparison.png` - 情感对比图
- `wordcloud_ai_vs_manual.png` - 词云对比
- `risk_perception.png` - 风险感知对比
- `topic_heatmap.png` - 主题热图
- `rating_distribution.png` - 评分分布
- 等等...

直接插入报告即可。

---

## ⏱️ 时间规划

### 如果你有 1 天时间：
```
09:00-10:00  运行专项采集脚本
10:00-13:00  等待采集完成（可以做其他事）
13:00-13:30  运行分析脚本
13:30-15:00  检查结果，填写报告模板（方法论、结果）
15:00-17:00  撰写讨论和结论部分
17:00-18:00  校对和润色
```

### 如果你只有半天时间：
```
方案1: 快速采集 + 快速分析
- 只运行专项脚本（2小时）
- 分析 + 报告框架（2小时）
- 后续细化

方案2: 基于现有数据
- 承认样本限制
- 重点报告大效应量发现
- 标注为"探索性研究"
```

---

## 🎯 质量检查清单

采集和分析完成后，检查：

### 数据质量
- [ ] 总样本 > 1000 条
- [ ] AI样本 > 100 条（理想 > 150）
- [ ] Manual样本 > 200 条
- [ ] 去重率 < 30%
- [ ] Unknown < 20%

### 分析质量
- [ ] 所有主要对比都有p值
- [ ] 效应量已计算（Cohen's d）
- [ ] 至少5个可视化图表
- [ ] 主题模型有意义（Topic词汇相关）
- [ ] 相关性矩阵合理

### 报告质量
- [ ] 研究问题明确
- [ ] 方法论可复现
- [ ] 结果有数据支撑
- [ ] 讨论联系理论
- [ ] 局限性已说明

---

## 💡 关键提醒

### ✅ 你已经做得很好的地方：
1. 技术框架完善
2. 分析方法正确
3. 已有显著发现（大效应量）
4. 自动化流程完整

### ⚠️ 需要改进的地方：
1. AI样本量不足（这就是接下来要解决的）
2. 去重率过高（新采集时会避免）

### 🎯 成功的关键：
- **不要重复运行同样的爬虫**
- **使用专项脚本针对性采集**
- **相信优化后的分类器**
- **重点报告已有的强发现**

---

## 🚀 现在就开始

**推荐的第一步**:

```bash
# 1. 打开终端，激活环境
cd D:\cursor_file\InsurTech_Text_Change
venv\Scripts\activate

# 2. 运行专项采集（推荐）
python -m src.scraper.targeted_collection

# 3. 等待完成（2-4小时），然后重新分析
python run_analysis.py --data "data/raw/*.csv"

# 4. 检查结果，开始写报告
```

---

## ❓ 常见问题

### Q: 专项采集会覆盖之前的数据吗？
A: 不会。它会生成新的CSV文件，保留所有历史数据。

### Q: 如果采集中断了怎么办？
A: 已保存的数据不会丢失。可以重新运行，系统会去重。

### Q: 新的分类器会影响旧数据吗？
A: 会。重新运行分析时，所有数据都会用新分类器重新分类。

### Q: 多久能看到结果？
A: 采集2-4小时，分析10-30分钟，当天就能完成。

---

**准备好了吗？开始执行吧！** 🎯

有任何问题随时问我！

