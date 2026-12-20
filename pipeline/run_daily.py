"""每日流水线总入口：拉数据 → 筛选 → 生成文案 → 写入 data/latest.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from fetch_products import get_fetcher, today_str
from filter import run as filter_run, load_config
from copy_gen import generate, add_risk_check

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(BASE, "data")

def main():
    cfg = load_config()
    products = get_fetcher().fetch()
    picked = filter_run(products)
    for p in picked:
        p["copy"] = generate(p, cfg)
        full = p["copy"]["hook"] + p["copy"]["demo"] + p["copy"]["cta"]
        p["risk"] = add_risk_check(full, cfg["risk_control"]["banned_words"])
        p["status"] = "待生成视频"
    result = {"date": today_str(), "source": get_fetcher().name,
              "max_publish_per_day": cfg["risk_control"]["max_publish_per_day"],
              "items": picked}
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, "latest.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    # 归档历史
    with open(os.path.join(DATA, f"data-{today_str()}.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"完成：{len(picked)} 个商品入选，已写入 data/latest.json")

if __name__ == "__main__":
    main()
