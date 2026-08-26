# 🔧 补充采集Metromile、Root、Hippo指南

**问题**：为什么没有使用新提供的链接？

**原因**：测试脚本默认只测试Lemonade，需要专门运行补充采集脚本。

---

## ✅ 解决方案

### 方法1：使用补充采集脚本（推荐）

我已经创建了专门的补充采集脚本：

```bash
# 运行补充采集脚本
python -m src.scraper.supplement_tech_companies
```

**这个脚本会**：
- ✅ 使用更新后的URL（你提供的链接）
- ✅ 采集Metromile、Root、Hippo三个公司
- ✅ 从Clearsurance和Trustpilot两个源采集
- ✅ 自动保存结果

### 方法2：手动测试单个公司

```bash
# 测试Metromile
python -c "
from src.scraper.clearsurance_scraper import ClearsuranceScraper
import yaml
config = yaml.safe_load(open('config.yaml'))
scraper = ClearsuranceScraper(config, use_selenium=False)
reviews = scraper.scrape('Metromile', max_reviews=100)
print(f'Collected {len(reviews)} reviews')
"

# 测试Root
python -c "
from src.scraper.clearsurance_scraper import ClearsuranceScraper
import yaml
config = yaml.safe_load(open('config.yaml'))
scraper = ClearsuranceScraper(config, use_selenium=False)
reviews = scraper.scrape('Root', max_reviews=100)
print(f'Collected {len(reviews)} reviews')
"

# 测试Hippo
python -c "
from src.scraper.clearsurance_scraper import ClearsuranceScraper
import yaml
config = yaml.safe_load(open('config.yaml'))
scraper = ClearsuranceScraper(config, use_selenium=False)
reviews = scraper.scrape('Hippo', max_reviews=100)
print(f'Collected {len(reviews)} reviews')
"
```

### 方法3：验证URL映射

```bash
# 快速测试URL是否正确
python quick_test_urls.py
```

这会显示每个公司使用的实际URL，确认是否使用了你提供的新链接。

---

## 🔍 验证URL是否正确

### 你提供的链接：

1. **Metromile**: 
   - 你提供: `https://clearsurance.com/insurance-company/metromile-58f0fb3814d666658ca3344d`
   - 代码中: `/insurance-company/metromile-58f0fb3814d666658ca3344d` ✅

2. **Root**: 
   - 你提供: `https://clearsurance.com/insurance-reviews/root-insurance-59d3a6abd850aa5ef330e68f`
   - 代码中: `/insurance-reviews/root-insurance-59d3a6abd850aa5ef330e68f` ✅

3. **Hippo**: 
   - 你提供: `https://clearsurance.com/insurance-reviews/hippo-insurance-594bc58254439f1a02cc8eeb`
   - 代码中: `/insurance-reviews/hippo-insurance-594bc58254439f1a02cc8eeb` ✅

**所有URL都已正确更新！** ✅

---

## 📋 执行步骤

### 步骤1：验证URL映射

```bash
python quick_test_urls.py
```

**预期输出**：
```
Metromile:
  Generated URL: https://clearsurance.com/insurance-company/metromile-58f0fb3814d666658ca3344d
  ✅ Found in COMPANY_URLS

Root:
  Generated URL: https://clearsurance.com/insurance-reviews/root-insurance-59d3a6abd850aa5ef330e68f
  ✅ Found in COMPANY_URLS

Hippo:
  Generated URL: https://clearsurance.com/insurance-reviews/hippo-insurance-594bc58254439f1a02cc8eeb
  ✅ Found in COMPANY_URLS
```

### 步骤2：运行补充采集

```bash
python -m src.scraper.supplement_tech_companies
```

**预期输出**：
```
============================================================
SUPPLEMENT DATA COLLECTION: Metromile, Root, Hippo
============================================================

[1/2] Clearsurance - Tech Companies (Updated URLs)
--------------------------------------------------
🎯 Metromile...
  URL: https://clearsurance.com/insurance-company/metromile-58f0fb3814d666658ca3344d#reviews
  ✓ Collected X reviews from Clearsurance

🎯 Root...
  URL: https://clearsurance.com/insurance-reviews/root-insurance-59d3a6abd850aa5ef330e68f#reviews
  ✓ Collected X reviews from Clearsurance

🎯 Hippo...
  URL: https://clearsurance.com/insurance-reviews/hippo-insurance-594bc58254439f1a02cc8eeb#reviews
  ✓ Collected X reviews from Clearsurance
```

### 步骤3：合并数据

```bash
# 合并所有数据（包括新采集的）
python run_analysis.py --data "data/raw/*.csv"
```

---

## ⚠️ 常见问题

### 问题1：运行后没有看到这些公司

**可能原因**：
- 运行的是测试脚本（只测试Lemonade）
- 没有运行补充采集脚本

**解决**：
```bash
# 使用补充采集脚本，不是测试脚本
python -m src.scraper.supplement_tech_companies
# 不是：python -m src.scraper.clearsurance_scraper
```

### 问题2：URL不匹配

**检查**：
```bash
python quick_test_urls.py
```

如果URL不匹配，告诉我，我会修复。

### 问题3：采集到的数据很少

**可能原因**：
- Clearsurance使用动态加载，requests版本只能获取首次加载的评论
- 需要Selenium才能获取更多

**解决**：
- 当前使用requests版本（自动回退）
- 如果能获取到10-20条，说明URL正确
- 如果需要更多，需要修复Selenium

---

## 📊 预期结果

### 使用更新后的URL：

| 公司 | 之前 | 现在（更新URL后） | 预期 |
|------|------|-----------------|------|
| Metromile | 14条 | 使用新URL | 20-50条 |
| Root | 47条 | 使用新URL | 50-100条 |
| Hippo | 1条 | 使用新URL | 20-50条 |

**注意**：如果使用requests版本（非Selenium），可能只能获取首次加载的评论（10-30条）。这是正常的，因为Clearsurance使用动态加载。

---

## 🎯 总结

### ✅ 已完成的更新：

1. ✅ URL映射已更新（使用你提供的实际链接）
2. ✅ 创建了补充采集脚本
3. ✅ 创建了URL验证脚本

### 📋 下一步：

1. **验证URL**：
   ```bash
   python quick_test_urls.py
   ```

2. **运行补充采集**：
   ```bash
   python -m src.scraper.supplement_tech_companies
   ```

3. **合并数据**：
   ```bash
   python run_analysis.py --data "data/raw/*.csv"
   ```

---

**现在可以运行补充采集了！** 🚀

