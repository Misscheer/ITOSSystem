# Feishu Self-Heal Demo（中文版）

## 概述

本项目演示了一个基于自动化与人工智能的自愈运维（self-heal）流程。系统负责监控资产、在必要时创建维护工单、并基于库存与策略生成采购建议；同时在可能的情况下尝试进行自动自愈以减少人工干预与升级。

## 项目结构

```
feishu-self-heal-demo/
├── main.py               # 应用入口
├── config.py             # 配置与 API 密钥
├── requirements.txt      # Python 依赖
├── .env.example          # 环境变量模板
├── agents/               # Agent 模块
│   ├── monitor.py        # 资产监控与风险计算
│   ├── dispatcher.py     # 创建维护工单
│   └── procurement.py    # 生成采购建议
├── services/             # 服务模块
│   └── feishu_api.py     # 与飞书 API 交互的函数
├── utils/                # 工具函数
│   └── risk_model.py     # 风险评分计算逻辑
├── docs/                 # 文档
│   └── plan.md           # 项目开发计划
├── logs/                 # 日志目录
└── README.md             # 项目说明（此文件）
```

## 安装与运行

1. 克隆仓库：
   ```bash
   git clone <repository-url>
   cd feishu-self-heal-demo
   ```

2. 安装依赖（需 Python 3.x）：
   ```bash
   pip install -r requirements.txt
   ```

3. 配置环境变量：
   复制 `.env.example` 为 `.env`，并填写必需的字段（例如飞书 API 凭证）。

4. 启动应用：
   ```bash
   python main.py
   ```

## 环境变量说明

请复制 `.env.example` 为 `.env` 并填写下列变量：

- `FEISHU_API_URL`: 飞书开放平台基础 URL（通常为 `https://open.feishu.cn/open-apis`）。
- `FEISHU_APP_ID`: 在飞书开放平台创建应用后获得的 App ID。
- `FEISHU_APP_SECRET`: 对应的 App Secret（**请妥善保管，不要提交到代码仓库**）。
- `FEISHU_BITABLE_APP_TOKEN`: 在 Bitable 应用设置中获取的 app token，用于访问多维表格 API。
- `TABLE_ASSETS_ID`, `TABLE_INVENTORY_ID`, `TABLE_TICKETS_ID`, `TABLE_PURCHASE_ID`: 对应的表格 ID（用于读写各业务表）。
- `DATABASE_URL`（可选）：如果使用数据库持久化，请填写连接字符串（如 `sqlite:///./data.db`）。
- `LOG_LEVEL`、`LOG_FILE_PATH`: 日志级别与日志文件路径（默认保存在 `./logs/system.log`）。
- `DEFAULT_CHECK_INTERVAL`: 轮询或检查的默认间隔（秒）。

提示：将敏感凭证通过 CI/Secret 管理或环境变量注入到运行环境，避免把真实密钥写入仓库。

## 使用说明

- 系统会自动监控资产并在检测到异常时尝试自愈或上报。
- 异常资产会触发维护工单（由 `dispatcher` 处理）。
- 系统会基于库存与策略生成采购建议，供人工审批或自动执行。

## 日志

运行期间的操作与错误会记录在 `logs` 目录，检查相关日志（如 `system.log`）以获取详细信息。

## 后续改进建议

- 引入多 Agent 的冲突协调和仲裁机制。
- 使用强化学习或在线学习方法优化自愈策略与阈值。
- 开发实时仪表盘以便可视化监控与告警历史。

## 许可证

本项目采用 MIT 许可证。详情请参阅 LICENSE 文件。


