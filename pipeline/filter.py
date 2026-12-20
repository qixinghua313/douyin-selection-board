"""筛选引擎：按 config/filter_config.yml 规则打分排序"""
import os, yaml

CONFIG = os.path.join(os.path.dirname(__file__), "..", "config", "filter_config.yml")

def load_config():
    with open(CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)

def score_product(p, cfg):
    w = cfg["score_weights"]
    score = 0
    # 价格带适配：落在19.9~69.9给满分，越偏越低
    price = p["price"]
    if 19.9 <= price <= 69.9:
        score += w["price_fit"]
    elif cfg["min_price"] <= price <= cfg["max_price"]:
        score += w["price_fit"] * 0.6
    # 佣金率（演示数据阶段用估算值）
    score += min(p.get("commission_rate", 0) / 40, 1.0) * w["commission"]
    # 销量增速：演示阶段用 sales_7d_growth 字段（联盟接入后取真实增速）
    score += min(p.get("sales_7d_growth", 0) / 100, 1.0) * w["sales_growth"]
    # 竞争度：挂车视频数越少越好
    score += max(0, 1 - p.get("cart_video_count", 50) / 200) * w["competition"]
    # 演示性
    score += w["demo_appeal"] if p.get("demo_friendly") else 0
    return round(score, 1)

def run(products):
    cfg = load_config()
    passed = [
        p for p in products
        if cfg["min_price"] <= p["price"] <= cfg["max_price"]
        and p["sales"] >= cfg["min_sales"]
        and p.get("commission_rate", 0) >= cfg["min_commission_rate"]
    ]
    for p in passed:
        p["score"] = score_product(p, cfg)
    passed.sort(key=lambda x: -x["score"])
    return passed[: cfg["max_items_per_day"]]
