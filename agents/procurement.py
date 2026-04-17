from datetime import datetime
from loguru import logger
from services.feishu_api import get_bitable_records, create_bitable_record
from services.llm_client import generate_procurement_advice
from config import BITABLE_APP_TOKEN, TABLE_INVENTORY, TABLE_PROCUREMENT


class ProcurementAgent:
    def __init__(self):
        self.app_token = BITABLE_APP_TOKEN
        self.inventory_table = TABLE_INVENTORY
        self.procurement_table = TABLE_PROCUREMENT

    def create_suggestion(self, fields: dict):
        item = fields.get("item_name", "未知物品")
        current = float(fields.get("current_stock", 0))
        threshold = float(fields.get("safe_threshold", 0))
        avg_price = float(fields.get("avg_price", 0))
        lowest_price = float(fields.get("lowest_price", 0))
        supplier = fields.get("supplier", "待确认")

        suggested_qty = max(threshold - current, 1)

        # 调用 LLM 生成采购决策建议
        price_analysis = generate_procurement_advice(
            item, current, threshold, avg_price, lowest_price, supplier
        )

        suggestion_fields = {
            "item_name": item,
            "suggested_quantity": suggested_qty,
            "price_analysis": price_analysis,
            "supplier": supplier,
            "created_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        create_bitable_record(self.app_token, self.procurement_table, suggestion_fields)
        logger.info(f"[采购] 已生成采购建议：{item}，建议采购量：{suggested_qty}，供应商：{supplier}")

    def run(self):
        logger.info("========== 采购 Agent 开始执行 ==========")
        records = get_bitable_records(self.app_token, self.inventory_table)
        logger.info(f"共读取到 {len(records)} 条库存记录")

        triggered = 0
        for record in records:
            fields = record.get("fields", {})
            item = fields.get("item_name", "未知")
            current = float(fields.get("current_stock", 0))
            threshold = float(fields.get("safe_threshold", 0))

            if current < threshold:
                logger.warning(f"[采购] {item} 库存不足（当前：{current}，阈值：{threshold}），触发采购建议")
                try:
                    self.create_suggestion(fields)
                    triggered += 1
                except Exception as e:
                    logger.error(f"[采购] {item} 采购建议创建失败：{e}")
            else:
                logger.info(f"[采购] {item} 库存充足（当前：{current}，阈值：{threshold}）")

        logger.info(f"采购 Agent 完成，共触发 {triggered} 条采购建议")
