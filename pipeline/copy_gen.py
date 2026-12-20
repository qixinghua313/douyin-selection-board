"""
AI文案生成：为每个入选商品产出「视频生成指令」（可直接复制去豆包/即梦生成视频）。
未配置LLM密钥时，退化为内置模板，保证看板永远有产出。
"""
import os, json, urllib.request

def _call_llm(prompt, cfg):
    key = os.environ.get("LLM_API_KEY", "")
    body = json.dumps({
        "model": cfg["llm"]["model"],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": cfg["llm"]["temperature"],
    }).encode()
    req = urllib.request.Request(
        cfg["llm"]["base_url"].rstrip("/") + "/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["choices"][0]["message"]["content"]

PROMPT_TMPL = """你是抖音带货短视频编导。为以下商品写一条竖版带货视频的生成指令，要求：
1. 开头3秒钩子（痛点或悬念，二选一，禁止夸张医疗、绝对化用语）
2. 中段：一个核心卖点 + 生活化演示场景
3. 结尾：行动号召，引导点击购物车
4. 全文200字以内，口语化，可直接作为AI视频生成的提示词
5. 输出三段，用【钩子】【演示】【号召】标注
商品：{title}，价格{price}元，卖点：{selling_point}"""

def _template_copy(p):
    hooks = ["这个厨房难题，90%的人都踩过坑", "还在为这事每天烦？一个东西搞定", "后悔没早点知道，早买早享受"]
    return {
        "hook": hooks[hash(p["product_id"]) % len(hooks)],
        "demo": f"实拍演示：用{p['title'][:12]}处理一个真实场景，突出{p['selling_point']}",
        "cta": f"现在只要{p['price']}元，点购物车就能带走，链接就在下方",
    }

def generate(p, cfg):
    try:
        text = _call_llm(PROMPT_TMPL.format(
            title=p["title"], price=p["price"], selling_point=p["selling_point"]), cfg)
        segs = {}
        for tag in ("钩子", "演示", "号召"):
            if f"【{tag}】" in text:
                seg = text.split(f"【{tag}】")[1]
                seg = seg.split("【")[0].strip()
                segs[{"钩子": "hook", "演示": "demo", "号召": "cta"}[tag]] = seg
        if len(segs) == 3:
            return segs
    except Exception:
        pass
    return _template_copy(p)

def add_risk_check(copy_text, banned_words):
    hits = [w for w in banned_words if w in copy_text]
    return {"clean": not hits, "hit_words": hits}
