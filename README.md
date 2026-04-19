# 高德地图 POI 搜索工具

基于高德地图 API 的通用商家/地点信息采集工具，支持按城市、关键词、评分等条件搜索，自动获取电话、地址、评分、人均价格等字段。

## 安装

```bash
cd /Users/jago/Documents/docker/project/amap-poi
./.venv/bin/pip install -r requirements.txt
```

## 运行

```bash
cd /Users/jago/Documents/docker/project/amap-poi
AMAP_API_KEY=你的KEY .venv/bin/python amap_poi.py "婚纱摄影" "太原"
```

## API Key 配置

**方式一（推荐）**：设置环境变量

```bash
export AMAP_API_KEY=你的KEY
```

**方式二**：运行时传入

```bash
.venv/bin/python amap_poi.py "婚纱摄影" "太原" --api-key 你的KEY
```

## 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `keywords` | **必填** | 搜索关键词 |
| `city` | **必填** | 城市名 |
| `--min-rating` | `0` | 最低评分过滤 |
| `--sort-by` | `rating` | 排序字段：`rating` / `cost` / `name` |
| `--max-results` | `200` | 最大结果数（受 API 限制最多 200） |
| `--output` | `md,json` | 输出格式，支持 `md` / `json` / `table`，逗号分隔多种 |
| `--output-dir` | - | 输出目录，不指定则仅输出到终端 |
| `--delay` | `0.3` | 请求间隔（秒），防限流 |

## 示例

```bash
# 基本用法（必填：关键词 + 城市）
.venv/bin/python amap_poi.py "婚纱摄影" "太原"

# 指定评分过滤
.venv/bin/python amap_poi.py "婚纱摄影" "太原" --min-rating 4.0

# 仅输出 JSON
.venv/bin/python amap_poi.py "火锅" "成都" --output json

# 指定输出目录（默认保存到 AI婚纱 知识库）
.venv/bin/python amap_poi.py "婚纱摄影" "太原" --output-dir "/Users/jago/Documents/docker/data/obsidian/一以贯之/2026项目-(04.18) AI婚纱"

# 自定义排序
.venv/bin/python amap_poi.py "婚纱摄影" "太原" --sort-by name

# 完整参数示例
AMAP_API_KEY=你的KEY .venv/bin/python amap_poi.py "婚纱摄影" "太原" \
  --min-rating 4.0 \
  --sort-by rating \
  --max-results 200 \
  --output md,json \
  --output-dir "/Users/jago/Documents/docker/data/obsidian/一以贯之/2026项目-(04.18) AI婚纱"
```

## 输出文件

- `md` 格式：生成 Obsidian 友好的 Markdown 表格
- `json` 格式：完整原始数据，便于程序二次处理

**文件命名**：`{日期}_{城市}_{关键词}.{格式}`，如 `20260419_太原_婚纱摄影.md`

## 项目结构

```
amap-poi/
├── .venv/              # 虚拟环境
├── amap_poi.py         # 主脚本
├── requirements.txt    # 依赖
├── SKILL.md           # Skill 入口
└── README.md          # 本文档
```
