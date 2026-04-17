from datetime import datetime
from loguru import logger
from services.feishu_api import get_bitable_records, create_bitable_record, update_bitable_record
from services.llm_client import generate_ticket_description
from config import BITABLE_APP_TOKEN, TABLE_ASSETS, TABLE_TICKETS


class DispatcherAgent:
    def __init__(self):
        self.app_token = BITABLE_APP_TOKEN
        self.assets_table = TABLE_ASSETS
        self.tickets_table = TABLE_TICKETS

    def generate_ticket_id(self, asset_id: str, seq: int) -> str:
        """
        生成可读工单 ID，格式：IT-YYYYMMDD-{资产编号}-{流水号}
        例如：IT-20260417-002-001
        """
        date_str = datetime.now().strftime("%Y%m%d")
        digits = "".join(filter(str.isdigit, asset_id))
        asset_part = digits[-3:].zfill(3) if digits else asset_id[-3:].upper()
        return f"IT-{date_str}-{asset_part}-{str(seq).zfill(3)}"

    def get_open_ticket_assets(self) -> set:
        """查询工单表中所有「待处理/处理中」的资产 ID 集合，用于去重。"""
        open_statuses = {"待处理", "处理中", "Open"}
        try:
            tickets = get_bitable_records(self.app_token, self.tickets_table)
            return {
                t["fields"].get("asset_id")
                for t in tickets
                if t.get("fields", {}).get("status") in open_statuses
            }
        except Exception as e:
            logger.warning(f"[派单] 获取已有工单失败，跳过去重：{e}")
            return set()

    def get_today_seq(self, asset_id: str) -> int:
        """统计今日该资产已有的工单数，返回下一个流水号（从1开始）。"""
        today = datetime.now().strftime("%Y-%m-%d")
        try:
            tickets = get_bitable_records(self.app_token, self.tickets_table)
            count = sum(
                1 for t in tickets
                if t.get("fields", {}).get("asset_id") == asset_id
                and (t.get("fields", {}).get("created_time") or "").startswith(today)
            )
            return count + 1
        except Exception:
            return 1

    def determine_priority(self, risk_score: float) -> str:
        if risk_score >= 0.9:
            return "紧急"
        elif risk_score >= 0.75:
            return "高"
        elif risk_score >= 0.5:
            return "中"
        else:
            return "低"

    def create_ticket(self, record: dict, seq: int):
        record_id = record.get("record_id")
        fields = record.get("fields", {})
        asset_id = fields.get("asset_id", record_id)
        cpu = float(fields.get("cpu_usage", 0))
        mem = float(fields.get("memory_usage", 0))
        risk_score = float(fields.get("risk_score", 0))

        ticket_id = self.generate_ticket_id(asset_id, seq)
        priority = self.determine_priority(risk_score)

        # 调用 LLM 生成工单问题描述
        description = generate_ticket_description(asset_id, cpu, mem, risk_score, priority)

        ticket_fields = {
            "ticket_id": ticket_id,
            "asset_id": asset_id,
            "issue": description,
            "priority": priority,
            "status": "待处理",
            "created_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "assigned_to": "IT运维组",
        }

        create_bitable_record(self.app_token, self.tickets_table, ticket_fields)
        logger.info(f"[派单] 工单已创建：{ticket_id}，资产：{asset_id}，优先级：{priority}")

        # 更新资产状态为"待修复"
        update_bitable_record(self.app_token, self.assets_table, record_id, {
            "status": "待修复"
        })

    def run(self):
        logger.info("========== 派单 Agent 开始执行 ==========")
        records = get_bitable_records(self.app_token, self.assets_table)

        abnormal = [
            r for r in records
            if r.get("fields", {}).get("status") == "异常"
        ]
        logger.info(f"发现 {len(abnormal)} 条异常资产，开始去重检查")

        open_assets = self.get_open_ticket_assets()
        logger.info(f"当前已有未处理工单的资产：{open_assets or '无'}")

        created = 0
        skipped = 0
        for record in abnormal:
            asset_id = record.get("fields", {}).get("asset_id", "unknown")
            if asset_id in open_assets:
                logger.info(f"[派单] 资产 {asset_id} 已有未处理工单，跳过重复创建")
                skipped += 1
                continue
            try:
                seq = self.get_today_seq(asset_id)
                self.create_ticket(record, seq)
                created += 1
            except Exception as e:
                logger.error(f"[派单] 资产 {asset_id} 工单创建失败：{e}")

        logger.info(f"派单 Agent 完成：新建 {created} 条，跳过重复 {skipped} 条")
