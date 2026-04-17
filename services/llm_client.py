"""
通义千问 LLM 统一调用客户端
支持三类调用：异常分析、工单描述生成、采购建议生成
"""
import requests
from loguru import logger
from config import DASHSCOPE_API_KEY

DASHSCOPE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
DEFAULT_MODEL = "qwen-turbo"


def _call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 300) -> str:
    """
    通用 LLM 调用入口，失败时返回空字符串，不抛异常（保证主流程不中断）。
    """
    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": DEFAULT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7,
    }
    try:
        resp = requests.post(DASHSCOPE_URL, headers=headers, json=payload, timeout=15)
        data = resp.json()
        content = data["choices"][0]["message"]["content"].strip()
        return content
    except Exception as e:
        logger.warning(f"[LLM] 调用失败，降级为规则输出：{e}")
        return ""


# ──────────────────────────────────────────────
# 对外接口（三个 Agent 各自调用对应函数）
# ──────────────────────────────────────────────

def analyze_asset_anomaly(asset_id: str, cpu: float, memory: float, risk_score: float) -> str:
    """
    监控 Agent 调用：生成资产异常健康摘要（≤60字）
    """
    system = (
        "你是一名IT运维专家，请用简洁专业的中文输出资产健康摘要，"
        "不超过60字，直接给出摘要内容，不要加序号或标题。"
    )
    user = (
        f"资产编号：{asset_id}\n"
        f"CPU使用率：{cpu}%\n"
        f"内存使用率：{memory}%\n"
        f"综合风险评分：{risk_score}（满分1.0）\n"
        "请输出该资产的健康状态摘要。"
    )
    result = _call_llm(system, user, max_tokens=120)
    if not result:
        result = f"资产 {asset_id} CPU {cpu}%、内存 {memory}%，风险评分 {risk_score}，建议人工排查。"
    logger.info(f"[LLM-监控] {asset_id} 摘要：{result}")
    return result


def generate_ticket_description(asset_id: str, cpu: float, memory: float,
                                 risk_score: float, priority: str) -> str:
    """
    派单 Agent 调用：生成规范化工单问题描述（≤100字）
    """
    system = (
        "你是一名IT运维工单系统，请根据故障信息生成一条规范的工单问题描述，"
        "要求语言专业、信息完整、不超过100字，直接输出描述内容。"
    )
    user = (
        f"故障资产：{asset_id}\n"
        f"CPU使用率：{cpu}%\n"
        f"内存使用率：{memory}%\n"
        f"综合风险评分：{risk_score}\n"
        f"工单优先级：{priority}\n"
        "请生成工单问题描述。"
    )
    result = _call_llm(system, user, max_tokens=200)
    if not result:
        result = (
            f"资产 {asset_id} 检测到性能异常，CPU使用率 {cpu}%，"
            f"内存使用率 {memory}%，风险评分 {risk_score}，"
            f"优先级【{priority}】，请IT运维组尽快排查处理。"
        )
    logger.info(f"[LLM-派单] {asset_id} 工单描述生成完成")
    return result


def generate_procurement_advice(item: str, current_stock: float, threshold: float,
                                  avg_price: float, lowest_price: float, supplier: str) -> str:
    """
    采购 Agent 调用：生成采购决策建议（≤80字）
    """
    system = (
        "你是一名企业采购分析师，请根据库存和价格数据给出简洁的采购决策建议，"
        "不超过80字，直接输出建议内容。"
    )
    price_diff = round(avg_price - lowest_price, 2)
    user = (
        f"物品名称：{item}\n"
        f"当前库存：{current_stock} 件（安全阈值：{threshold} 件）\n"
        f"当前均价：{avg_price} 元\n"
        f"历史最低价：{lowest_price} 元（差价：{price_diff} 元）\n"
        f"推荐供应商：{supplier}\n"
        "请给出采购建议。"
    )
    result = _call_llm(system, user, max_tokens=160)
    if not result:
        if avg_price <= lowest_price:
            result = f"{item} 当前均价处于历史低位，建议立即向 {supplier} 采购，补充至安全库存。"
        else:
            result = f"{item} 库存不足，当前均价高于历史最低 {price_diff} 元，建议与 {supplier} 议价后采购。"
    logger.info(f"[LLM-采购] {item} 采购建议生成完成")
    return result
