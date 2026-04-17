import time
from loguru import logger
from agents.monitor import MonitorAgent
from agents.dispatcher import DispatcherAgent
from agents.procurement import ProcurementAgent
from config import CONFIG, LOG_FILE_PATH

# 配置日志输出到文件和控制台
logger.add(LOG_FILE_PATH, rotation="10 MB", retention="7 days", encoding="utf-8")

def main():
    logger.info("🚀 IT运维自愈虚拟组织系统启动")

    monitor    = MonitorAgent()
    dispatcher = DispatcherAgent()
    procurement = ProcurementAgent()

    while True:
        try:
            logger.info("========== 新一轮执行开始 ==========")
            monitor.run()
            dispatcher.run()
            procurement.run()
            logger.info(f"本轮执行完成，等待 {CONFIG['DEFAULT_INTERVAL']} 秒后进入下一轮\n")
        except Exception as e:
            logger.error(f"本轮执行异常：{e}")

        time.sleep(CONFIG['DEFAULT_INTERVAL'])

if __name__ == "__main__":
    main()
