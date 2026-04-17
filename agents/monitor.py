from datetime import datetime
from loguru import logger
from services.feishu_api import get_bitable_records, update_bitable_record
from services.llm_client import analyze_asset_anomaly
from config import BITABLE_APP_TOKEN, TABLE_ASSETS, RISK_THRESHOLD


class MonitorAgent:
    def __init__(self):
        self.app_token = BITABLE_APP_TOKEN
        self.table_id = TABLE_ASSETS
        self.threshold = RISK_THRESHOLD

    def calculate_warranty_risk(self, warranty_expiry):
        """
        根据保修到期日期计算保修风险。
        - 已过期或 30 天内到期 → 风险值 1.0
        - 31~90 天内到期     → 风险值 0.5
        - 90 天以上          → 风险值 0.0
        warranty_expiry 为毫秒时间戳（飞书日期字段格式）
        """
        if not warranty_expiry:
            return 0.0
        try:
            expiry_date = datetime.fromtimestamp(warranty_expiry / 1000)
            days_left = (expiry_date - datetime.now()).days
            if days_left <= 30:
                return 1.0
            elif days_left <= 90:
                return 0.5
            else:
                return 0.0
        except Exception:
            return 0.0

    def calculate_risk_score(self, asset):
        fields = asset.get("fields", {})
        cpu = float(fields.get("cpu_usage", 0)) / 100
        mem = float(fields.get("memory_usage", 0)) / 100
        warranty_risk = self.calculate_warranty_risk(fields.get("warranty_expiry"))
        score = round(0.4 * cpu + 0.3 * mem + 0.3 * warranty_risk, 4)
        return score

    def attempt_self_healing(self, asset):
        """
        分级自愈策略：
          第一级 CPU/内存 70~85% → 模拟"清理缓存"，视为自愈成功
          第二级 CPU/内存 85~95% → 模拟"重启服务"，视为自愈成功
          第三级 CPU/内存 > 95%  → 模拟"重启设备"失败，需人工介入
        返回 True 表示自愈成功，False 表示需要上报。
        """
        fields = asset.get("fields", {})
        asset_id = fields.get("asset_id", asset.get("record_id", "unknown"))
        cpu = float(fields.get("cpu_usage", 0))
        mem = float(fields.get("memory_usage", 0))
        peak = max(cpu, mem)

        if peak > 95:
            logger.warning(f"[自愈] 资产 {asset_id} 第三级：尝试重启设备，CPU {cpu}% / 内存 {mem}%，自愈失败，需人工介入")
            return False
        elif peak > 85:
            logger.info(f"[自愈] 资产 {asset_id} 第二级：执行重启服务，CPU {cpu}% / 内存 {mem}%，自愈成功")
            return True
        else:
            logger.info(f"[自愈] 资产 {asset_id} 第一级：执行清理缓存，CPU {cpu}% / 内存 {mem}%，自愈成功")
            return True

    def run(self):
        logger.info("========== 监控 Agent 开始执行 ==========")
        records = get_bitable_records(self.app_token, self.table_id)
        logger.info(f"共读取到 {len(records)} 条资产记录")

        abnormal = []
        for record in records:
            record_id = record.get("record_id")
            fields = record.get("fields", {})
            asset_id = fields.get("asset_id", record_id)

            risk_score = self.calculate_risk_score(record)
            logger.info(f"资产 {asset_id} 风险评分: {risk_score}")

            update_bitable_record(self.app_token, self.table_id, record_id, {
                "risk_score": risk_score,
                "last_checked_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })

            if risk_score >= self.threshold:
                healed = self.attempt_self_healing(record)
                if healed:
                    update_bitable_record(self.app_token, self.table_id, record_id, {
                        "status": "已恢复"
                    })
                else:
                    # 调用 LLM 生成异常摘要
                    cpu = float(fields.get("cpu_usage", 0))
                    mem = float(fields.get("memory_usage", 0))
                    summary = analyze_asset_anomaly(asset_id, cpu, mem, risk_score)

                    update_bitable_record(self.app_token, self.table_id, record_id, {
                        "status": "异常"
                    })
                    logger.info(f"[监控] {asset_id} 异常摘要：{summary}")
                    abnormal.append(record)

        logger.info(f"监控 Agent 完成，发现 {len(abnormal)} 条异常资产")
        return abnormal
