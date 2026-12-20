"""
商品数据适配层。
当前阶段：从 data/seed_products.json 读取演示数据（来自抖音电商真实在售商品）。
资质开通后：实现 AllianceFetcher，走精选联盟开放平台API拉取真实佣金/销量数据。
"""
import json, os, datetime

SEED_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "seed_products.json")

class SeedFetcher:
    name = "seed"
    def fetch(self) -> list:
        with open(SEED_PATH, encoding="utf-8") as f:
            return json.load(f)

class AllianceFetcher:
    """精选联盟开放平台API适配器（资质开通后填入 appid/secret 即启用）"""
    name = "alliance"
    def __init__(self):
        self.app_id = os.environ.get("ALLIANCE_APP_ID", "")
        self.app_secret = os.environ.get("ALLIANCE_APP_SECRET", "")
        if not self.app_id:
            raise RuntimeError("缺少精选联盟API凭证，请先开通资质并配置 Secrets")
    def fetch(self) -> list:
        # TODO: 调用联盟选品库接口 /  coupon/list、product/list，字段映射到统一结构
        raise NotImplementedError("资质开通后实现此方法")

def get_fetcher():
    if os.environ.get("ALLIANCE_APP_ID"):
        return AllianceFetcher()
    return SeedFetcher()

def today_str():
    return datetime.date.today().isoformat()
