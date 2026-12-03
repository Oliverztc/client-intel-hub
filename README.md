# client-intel-hub · 头客大事件中间站

每日采集客户「过去 24 小时（周一回溯到上周五）新发生、对投放判断有信息量」的事件，按天落盘为结构化文件。只做采集和归类，不含投放建议或主观评价。原始客户清单（含广告流水）**不在本仓库**。

## 目录
```
data/
  index.json                         # 按日索引（最新日期、每日文件路径、扫描数、命中数、各类型条数、参考文件路径）
  events/events_YYYYMMDD.jsonl       # 每日事件，UTF-8，每行一条 JSON
  runs/run_YYYYMMDD.json             # 每日运行报告
  reference/listing_check.json       # 上市状态核实（首次运行，一次性）
  reference/calendar_overseas.json   # 海外上市客户下次财报/业绩会日期（每月更新）
scripts/
  build_index.py                     # 校验 JSON/JSONL 字段与枚举，重建 index.json
  validate_and_push.sh               # 校验 → 重建索引 → commit → push origin main
```

## 事件字段（events_YYYYMMDD.jsonl）
| 字段 | 说明 |
|---|---|
| client_id | 客户 id（子品牌事件归母客户） |
| brand / sub_brand | 客户名 / 子品牌名（无则空） |
| date | 原文发布日期 YYYY-MM-DD |
| type | 产品 \| 营销 \| 渠道 \| 组织 \| 业绩 \| 风险 \| 战略 |
| title | ≤40 字事实性标题 |
| summary | 50–120 字，只复述原文 |
| url / source | 原文链接 / 媒体或官方名称 |
| source_kind | official \| media |
| confidence | 已读原文 \| 仅见标题（后者下游不入库） |
| direction | 利好 \| 中性 \| 承压 \| 利空（只依据原文，拿不准写中性） |
| follow_ups | 同品牌 7 天内相似事件的跟进，合并到首条 |

不记录：股价/行情、券商评级与目标价、金价类通稿、导购/测评、广告软文、UGC、同一事件的多家转载。

## 运行报告（run_YYYYMMDD.json）
`扫描客户数`、`命中事件数`、`各类型条数`、`失败客户及原因`、`耗时`，另附剔除候选与说明。

## 按日拉取
```bash
BASE=https://raw.githubusercontent.com/Oliverztc/client-intel-hub/main
curl -s $BASE/data/index.json                       # 先读索引拿 latest_date
curl -s $BASE/data/events/events_20261203.jsonl     # 再拉当天事件
curl -s $BASE/data/runs/run_20261203.json
```

## 节奏
每个工作日北京时间 9:00 前更新；周一额外覆盖 weekly 客户（回溯 7 天）；`calendar_overseas.json` 每月首个工作日更新。
