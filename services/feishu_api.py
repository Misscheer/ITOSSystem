import requests
import json
import time
from config import FEISHU_API_URL, FEISHU_APP_ID, FEISHU_APP_SECRET

# Token 缓存（避免每次请求都重新获取）
_token_cache = {
    "access_token": None,
    "expire_at": 0
}

def get_tenant_access_token():
    """
    自动获取飞书 tenant_access_token。
    Token 有效期约 2 小时，使用缓存避免频繁请求。
    """
    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expire_at"]:
        return _token_cache["access_token"]

    url = f"{FEISHU_API_URL}/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": FEISHU_APP_ID,
        "app_secret": FEISHU_APP_SECRET
    }
    response = requests.post(url, json=payload)
    data = response.json()

    if data.get("code") != 0:
        raise Exception(f"获取 Token 失败: {data.get('msg')}")

    token = data["tenant_access_token"]
    expire = data.get("expire", 7200)

    # 提前 5 分钟过期，保证 Token 有效
    _token_cache["access_token"] = token
    _token_cache["expire_at"] = now + expire - 300

    return token


def _headers():
    """构造带 Token 的请求头"""
    return {
        "Authorization": f"Bearer {get_tenant_access_token()}",
        "Content-Type": "application/json"
    }


def get_bitable_records(app_token, table_id):
    """
    读取多维表格指定表的所有记录。
    :param app_token: 多维表格的 App Token（URL 中的 token 参数）
    :param table_id: 表格 ID（tbl 开头）
    :return: 记录列表
    """
    url = f"{FEISHU_API_URL}/bitable/v1/apps/{app_token}/tables/{table_id}/records"
    all_records = []
    page_token = None

    while True:
        params = {"page_size": 100}
        if page_token:
            params["page_token"] = page_token

        response = requests.get(url, headers=_headers(), params=params)
        data = response.json()

        if data.get("code") != 0:
            raise Exception(f"读取表格记录失败: {data.get('msg')}")

        items = data.get("data", {}).get("items", [])
        all_records.extend(items)

        has_more = data.get("data", {}).get("has_more", False)
        page_token = data.get("data", {}).get("page_token")
        if not has_more:
            break

    return all_records


def create_bitable_record(app_token, table_id, fields: dict):
    """
    在多维表格指定表中创建一条新记录。
    :param app_token: 多维表格的 App Token
    :param table_id: 表格 ID
    :param fields: 字段字典，如 {"ticket_id": "T001", "status": "待处理"}
    :return: 创建结果
    """
    url = f"{FEISHU_API_URL}/bitable/v1/apps/{app_token}/tables/{table_id}/records"
    payload = {"fields": fields}

    response = requests.post(url, headers=_headers(), json=payload)
    data = response.json()

    if data.get("code") != 0:
        raise Exception(f"创建记录失败: {data.get('msg')}")

    return data.get("data", {})


def update_bitable_record(app_token, table_id, record_id, fields: dict):
    """
    更新多维表格中指定记录的字段。
    :param app_token: 多维表格的 App Token
    :param table_id: 表格 ID
    :param record_id: 记录 ID（rec 开头）
    :param fields: 需要更新的字段字典
    :return: 更新结果
    """
    url = f"{FEISHU_API_URL}/bitable/v1/apps/{app_token}/tables/{table_id}/records/{record_id}"
    payload = {"fields": fields}

    response = requests.put(url, headers=_headers(), json=payload)
    data = response.json()

    if data.get("code") != 0:
        raise Exception(f"更新记录失败: {data.get('msg')}")

    return data.get("data", {})
