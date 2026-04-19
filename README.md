# 宏观风险预测平台（腾讯云宝塔 4核4GB）

这是一个可在腾讯云 4核4GB 服务器（宝塔面板）部署的宏观风险预测平台，包含：

- Python 爬虫（支持网站列表、爬取间隔、自动爬取开关）
- 基础反反爬虫策略（UA轮换、请求抖动、重试、指数退避、Referer）
- FastAPI 后端：
  - 接收爬虫数据并入库
  - 提供读取接口
  - 读取同目录训练模型进行预测（支持 ARIMA/SARIMA 声明）
- Web 控制台：通过服务器 IP 直接访问，在本机控制爬虫参数
- 预留 OpenAI / DeepSeek API 接口做信息处理与摘要

## 快速启动

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

打开：`http://<服务器IP>:8000/`

## 宝塔部署建议

1. 宝塔放行 8000（或反代到 80/443）。
2. 站点反向代理到 `127.0.0.1:8000`。
3. 使用 `supervisor`/`pm2`（进程守护）运行：
   - `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2`
4. 4核4GB 推荐：
   - `workers=2`
   - 爬虫线程/并发维持低到中（默认单线程调度 + 请求级重试）

## 模型说明

- 训练模型默认读取：`app/trained_models/` 目录。
- 当前实现支持：
  - 已保存 statsmodels/pickle 模型（优先）
  - 无模型时回退到基线规则预测（并声明建议使用 ARIMA / SARIMA）

## 环境变量

见 `.env.example`：
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `DEEPSEEK_API_KEY`
- `DEEPSEEK_BASE_URL`

## 主要 API

- `GET /api/control/config`：读取爬虫配置
- `PUT /api/control/config`：更新爬虫配置
- `POST /api/control/start`：启动自动爬取
- `POST /api/control/stop`：停止自动爬取
- `GET /api/data/items`：读取爬虫数据
- `POST /api/predict/risk`：风险预测

