# 抖音带货每日选品看板

每天自动：筛品 → 生成AI视频文案指令 → 更新看板。人审后复制文案去生成视频、上传抖音挂车。

## 现状与路线

| 阶段 | 数据源 | 发布方式 | 状态 |
|---|---|---|---|
| 1（当前） | 演示种子数据 | 看板出素材，人工上传 | ✅ 可用 |
| 2 | 精选联盟开放平台API | 看板一键发布（官方授权） | ⏳ 等资质 |

## 本地运行

```bash
pip install pyyaml
python pipeline/run_daily.py          # 生成 data/latest.json
python -m http.server 8000            # 打开 http://localhost:8000 查看看板
```

## 部署（GitHub，免费）

1. 推送到你的 GitHub 仓库
2. Settings → Pages → 选择 main 分支根目录，开启 GitHub Pages
3. 每天北京时间 8:00，GitHub Actions 自动跑流水线并提交结果，看板自动更新
4. 在仓库 Secrets 里配置 `LLM_API_KEY`（火山方舟，用于AI文案），联盟资质下来后配置 `ALLIANCE_APP_ID/ALLIANCE_APP_SECRET`

## 精选联盟资质申请（你需要做的）

1. 抖音APP → 我 → 右上角菜单 → 创作者服务中心 → 开通「商品分享功能」（需1000粉丝或缴纳500元保证金，新号可走保证金通道）
2. 开通后访问 [精选联盟开放平台](https://union.open.oceanengine.com) 申请API权限
3. 把 appid/secret 配到 GitHub Secrets，系统自动切换真实数据源

## 风控说明（内置）

- ❌ 不做自动登录账号、不做风控对抗
- ✅ 每条视频发布前需在看板点「已审核」
- ✅ 内置敏感词过滤（绝对化用语、医疗功效类）
- ✅ 每日发布上限提醒（新号 ≤3条/天）

## 目录结构

```
index.html                  # 看板前端（GitHub Pages 托管）
config/filter_config.yml    # 筛选规则、打分权重、风控配置
pipeline/fetch_products.py  # 数据适配层（种子数据/联盟API可切换）
pipeline/filter.py          # 筛选打分引擎
pipeline/copy_gen.py        # AI文案生成（LLM）+ 敏感词过滤
pipeline/run_daily.py       # 每日流水线入口
data/latest.json            # 看板读取的每日结果
.github/workflows/daily.yml # 定时任务
```
