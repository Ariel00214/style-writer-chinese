# 文风修缮

本地优先的中文文风迁移工具。前端使用 React、TypeScript、Vite 与 Dexie；后端使用 FastAPI、SQLAlchemy、Alembic 与 PostgreSQL。

## 本地启动

1. 复制 `.env.example` 为 `.env`，配置 `DATABASE_URL`、`LLM_API_KEY` 和 `APP_ACCESS_SECRET`。
2. 安装 Node.js 与 Python 3.11+；文档兼容转换需 LibreOffice，扫描件 OCR 建议安装 Tesseract 中文语言包。当前本地生成流程不依赖 PostgreSQL。
3. 执行 `npm install --prefix frontend`，并在 Python 虚拟环境中执行 `pip install -r backend/requirements.txt`。
4. 执行 `npm run start-local`。也可分别运行后端 `uvicorn backend.main:app --reload` 与前端 `npm run dev`。

未配置 `LLM_API_KEY`、认证失败或超时时，生成接口会自动使用内置本地文风引擎，保证选择作家后仍可获得一份经过句式、连接词和节奏迁移的结果。配置兼容 OpenAI Chat Completions 的服务后，会优先使用模型进行更深度的语义改写；服务地址可通过 `LLM_BASE_URL` 配置。

### 免费 ModelScope 接入

程序优先使用 ModelScope，接口格式兼容现有生成链路。在 `.env` 中填写 `MODELSCOPE_API_KEY` 即可启用；默认模型为 `Qwen/Qwen3.8-Flash-Next`，服务地址为 `https://api-inference.modelscope.cn/v1`。未填写时继续使用原有 `LLM_*` 配置。

## 维护脚本

- `python scripts/sync_authors.py`：显式从 Wikidata 核对作者身份与中文别名；同步失败不会改写本地文件，运行时搜索不会联网
- `python scripts/rebuild_styles.py`：重建经过验证的系统文风 seed
- `python scripts/validate_styles.py`：检查文风结构、空泛特征与同质化

作者目录与文风档案分开管理：`authors.json` 是可离线搜索的本地作者索引；重点作者使用独立人工分析档案，其余作者使用按时期和文类建立的结构化档案。档案在首次使用时写入 `STYLE_CACHE_PATH`，以后直接复用；目录中的全部作者均可直接选择和生成。

## Render 部署

仓库根目录的 `render.yaml` 会构建前端，并由同一个 FastAPI 服务提供网页和 API。创建 Render Blueprint 后，只需在服务环境变量中填写 `MODELSCOPE_API_KEY`；不要把 `.env` 提交到 GitHub。


## 书本阅读

生成结果支持立体书阅读与文字编辑切换，提供滚轮、页边拖拽、按钮和方向键翻页。手机端单页展示，并支持减少动态效果。使用与验证范围见 [书本阅读说明](docs/stylefit-book-reader.md)。
