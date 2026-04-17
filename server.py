"""
Flask HTTP 服务 —— 将 Agent 包装为 HTTP 接口
供飞书多维表格「按钮」或「自动化 Webhook」触发调用

启动方式：
    python3 server.py

接口列表：
    POST /run/all          触发全部 Agent（监控 → 派单 → 采购）
    POST /run/monitor      仅触发监控 Agent
    POST /run/dispatcher   仅触发派单 Agent
    POST /run/procurement  仅触发采购 Agent
    GET  /health           健康检查
"""

from flask import Flask, jsonify
from loguru import logger
from agents.monitor import MonitorAgent
from agents.dispatcher import DispatcherAgent
from agents.procurement import ProcurementAgent
from config import LOG_FILE_PATH

app = Flask(__name__)
logger.add(LOG_FILE_PATH, rotation="10 MB", retention="7 days", encoding="utf-8")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "IT运维自愈系统运行中"})


@app.route("/run/monitor", methods=["POST"])
def run_monitor():
    try:
        agent = MonitorAgent()
        abnormal = agent.run()
        return jsonify({
            "success": True,
            "message": f"监控 Agent 执行完成，发现 {len(abnormal)} 条异常资产"
        })
    except Exception as e:
        logger.error(f"监控 Agent 执行失败：{e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/run/dispatcher", methods=["POST"])
def run_dispatcher():
    try:
        agent = DispatcherAgent()
        agent.run()
        return jsonify({"success": True, "message": "派单 Agent 执行完成"})
    except Exception as e:
        logger.error(f"派单 Agent 执行失败：{e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/run/procurement", methods=["POST"])
def run_procurement():
    try:
        agent = ProcurementAgent()
        agent.run()
        return jsonify({"success": True, "message": "采购 Agent 执行完成"})
    except Exception as e:
        logger.error(f"采购 Agent 执行失败：{e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/run/all", methods=["POST"])
def run_all():
    results = {}
    try:
        monitor = MonitorAgent()
        abnormal = monitor.run()
        results["monitor"] = f"完成，发现 {len(abnormal)} 条异常"
    except Exception as e:
        results["monitor"] = f"失败：{e}"

    try:
        dispatcher = DispatcherAgent()
        dispatcher.run()
        results["dispatcher"] = "完成"
    except Exception as e:
        results["dispatcher"] = f"失败：{e}"

    try:
        procurement = ProcurementAgent()
        procurement.run()
        results["procurement"] = "完成"
    except Exception as e:
        results["procurement"] = f"失败：{e}"

    logger.info(f"全量执行结果：{results}")
    return jsonify({"success": True, "results": results})


if __name__ == "__main__":
    print("🚀 IT运维自愈系统 HTTP 服务启动")
    print("接口地址：http://localhost:5001")
    print("  POST http://localhost:5001/run/all        —— 触发全部 Agent")
    print("  POST http://localhost:5001/run/monitor    —— 仅监控")
    print("  POST http://localhost:5001/run/dispatcher —— 仅派单")
    print("  POST http://localhost:5001/run/procurement—— 仅采购")
    app.run(host="0.0.0.0", port=5001, debug=False)
