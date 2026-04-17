def calculate_risk_score(cpu_usage, memory_usage, warranty_expiry, current_date):
    warranty_risk = 1 if warranty_expiry < current_date else 0
    risk_score = (0.4 * cpu_usage) + (0.3 * memory_usage) + (0.3 * warranty_risk)
    return risk_score

def assess_asset_risk(asset):
    cpu_usage = asset.get('cpu_usage', 0)
    memory_usage = asset.get('memory_usage', 0)
    warranty_expiry = asset.get('warranty_expiry', None)
    current_date = asset.get('current_date', None)

    if warranty_expiry is None or current_date is None:
        return None

    risk_score = calculate_risk_score(cpu_usage, memory_usage, warranty_expiry, current_date)
    return risk_score