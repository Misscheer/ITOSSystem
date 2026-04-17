# 通义千问 LLM 配置
DASHSCOPE_API_KEY = "sk-a5125884594b407a99f6f2a8d42e83c9"

# 飞书 API 基础配置
FEISHU_API_URL = "https://open.feishu.cn/open-apis"
FEISHU_APP_ID = "cli_a96ba05279385cce"
FEISHU_APP_SECRET = "x9s7Or1kEBkWW4DqXIQsRbmyINF10LPU"

# 多维表格配置
BITABLE_APP_TOKEN = "DyjBbo6X2aT7cgsWVwic4tyJnof"   # 多维表格 App Token
TABLE_ASSETS      = "tbl4mHa6wjNO1xAJ"               # 资产表
TABLE_INVENTORY   = "tblxsNvqYYuXV8po"               # 库存表
TABLE_TICKETS     = "tbl1biwDTOctwHWS"               # 工单表
TABLE_PROCUREMENT = "tbl1NMrk9caa79FJ"               # 采购建议表

# 日志配置
LOG_FILE_PATH = "./logs/system.log"
LOG_LEVEL = "INFO"

# 运行参数
DEFAULT_CHECK_INTERVAL = 300  # 轮询间隔（秒）
SAFE_THRESHOLD = 10           # 库存安全阈值
RISK_THRESHOLD = 0.7          # 风险评分异常阈值

# main.py 兼容字典（勿删）
CONFIG = {
    "DEFAULT_INTERVAL": DEFAULT_CHECK_INTERVAL,
    "RISK_THRESHOLD": RISK_THRESHOLD,
    "SAFE_THRESHOLD": SAFE_THRESHOLD,
}
