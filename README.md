# HappycapyPrompt

精选 AI Prompt 库，收录来自 youmind.com、prompts.chat、opennana.com 的高质量 Prompt。

## 项目结构

```
scraper/   # Python 爬虫
data/      # 爬取数据（本地生成，不提交）
web/       # Next.js 网站
DESIGN.md  # 设计规范
```

## 快速开始

### 1. 爬取数据

```bash
cd scraper
pip install -r requirements.txt
playwright install chromium
python merge_all.py
```

运行完成后会生成 `data/prompts.json`。

### 2. 启动网站

```bash
cp data/prompts.json web/public/prompts.json
cd web
npm install
npm run dev
```

访问 http://localhost:3000

## 技术栈

- **爬虫**: Python + Playwright
- **网站**: Next.js 16 + Tailwind CSS 4
- **数据**: JSON 文件（本地），计划迁移至 Supabase
