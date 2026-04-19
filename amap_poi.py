#!/usr/bin/env python3
"""
高德地图 POI 搜索工具

Usage:
    python amap_poi.py "婚纱摄影" "太原"
    python amap_poi.py "火锅" "成都" --min-rating 4.0
"""

import os
import sys
import json
import time
import argparse
import requests
from datetime import datetime


# ========== 配置 ==========

API_KEY = os.environ.get("AMAP_API_KEY", "")
BASE_SEARCH_URL = "https://restapi.amap.com/v5/place/text"
BASE_DETAIL_URL = "https://restapi.amap.com/v3/place/detail"
DEFAULT_DELAY = 0.3
DEFAULT_MAX_RESULTS = 200
PAGE_SIZE = 25


# ========== 工具函数 ==========

def parse_args():
    parser = argparse.ArgumentParser(
        description="高德地图 POI 搜索工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("keywords", help="搜索关键词")
    parser.add_argument("city", help="城市名")
    parser.add_argument("--min-rating", type=float, default=0, help="最低评分过滤（默认 0）")
    parser.add_argument(
        "--sort-by",
        default="rating",
        choices=["rating", "cost", "name"],
        help="排序字段（默认 rating）",
    )
    parser.add_argument(
        "--max-results", type=int, default=DEFAULT_MAX_RESULTS, help="最大结果数（默认 200）"
    )
    parser.add_argument(
        "--output",
        default="md,json",
        help="输出格式，逗号分隔（默认 md,json）；支持 md / json / table",
    )
    parser.add_argument("--output-dir", default="", help="输出目录，不指定则仅输出到终端")
    parser.add_argument("--api-key", default=API_KEY, help="高德 API Key（默认读取环境变量 AMAP_API_KEY）")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY, help="请求间隔秒数（默认 0.3）")

    args = parser.parse_args()
    if not args.api_key:
        sys.exit("错误：未设置 API Key，请通过 --api-key 传入或设置环境变量 AMAP_API_KEY")
    return args


def search_poi_ids(api_key, keywords, city, max_results, delay):
    """搜索 POI ID 列表"""
    ids = []
    max_pages = (min(max_results, DEFAULT_MAX_RESULTS) + PAGE_SIZE - 1) // PAGE_SIZE

    for page in range(1, max_pages + 1):
        params = {
            "key": api_key,
            "keywords": keywords,
            "city": city,
            "citylimit": "true",
            "page_size": PAGE_SIZE,
            "page_num": page,
        }
        r = requests.get(BASE_SEARCH_URL, params=params, timeout=10)
        data = r.json()
        pois = data.get("pois", [])
        if not pois:
            break
        ids.extend([p["id"] for p in pois])
        if len(ids) >= max_results:
            break
        time.sleep(delay)

    return ids[:max_results]


def fetch_details(api_key, poi_ids, delay):
    """批量获取 POI 详情"""
    all_details = []
    for i in range(0, len(poi_ids), 10):
        batch = poi_ids[i : i + 10]
        params = {
            "key": api_key,
            "id": "|".join(batch),
            "extensions": "all",
        }
        r = requests.get(BASE_DETAIL_URL, params=params, timeout=10)
        data = r.json()
        pois = data.get("pois", [])
        all_details.extend(pois)
        time.sleep(delay)
    return all_details


def parse_shops(pois):
    """解析 POI 列表为商家数据"""
    shops = []
    for p in pois:
        tel = p.get("tel", "")
        rating = ""
        cost = ""
        biz_ext = p.get("biz_ext", {})
        if biz_ext:
            rating = biz_ext.get("rating", "")
            cost = biz_ext.get("cost", "")
        shops.append(
            {
                "name": p.get("name", ""),
                "address": p.get("address", ""),
                "tel": tel if tel else "",
                "rating": rating,
                "cost": cost,
                "opentime": biz_ext.get("opentime2", ""),
                "tag": p.get("atag", ""),
                "location": p.get("location", ""),
                "id": p.get("id", ""),
            }
        )
    return shops


def filter_and_sort(shops, min_rating, sort_by):
    """过滤评分、排序"""
    result = [s for s in shops if s.get("tel")]

    if min_rating > 0:
        result = [
            s for s in result if s.get("rating") and float(s["rating"]) >= min_rating
        ]

    def sort_key(s):
        if sort_by == "rating":
            return float(s["rating"]) if s.get("rating") else 0
        elif sort_by == "cost":
            return float(s["cost"]) if s.get("cost") else 0
        else:
            return s.get("name", "")

    result.sort(key=sort_key, reverse=(sort_by != "name"))
    return result


# ========== 输出格式 ==========

def format_table(shops):
    """输出终端表格"""
    if not shops:
        print("未找到符合条件的商家")
        return

    print(f"\n共找到 {len(shops)} 家商家\n")
    print(f"{'店名':<32} {'电话':<22} {'评分':<6} {'人均':<8} {'地址'}")
    print("-" * 110)
    for s in shops:
        rating = s["rating"] if s["rating"] else "-"
        cost = s["cost"] if s["cost"] else "-"
        addr = (s["address"] or "-")[:30]
        name = s["name"][:30]
        tel = (s["tel"] or "-")[:20]
        print(f"{name:<32} {tel:<22} {rating:<6} {cost:<8} {addr}")


def format_markdown(shops, keywords, city):
    """生成 Markdown 表格"""
    date = datetime.now().strftime("%Y-%m-%d")
    lines = [
        f"# {city} - {keywords}",
        "",
        f"> 生成时间: {date}",
        f"> 共 {len(shops)} 家商家",
        "",
        "| 店名 | 电话 | 评分 | 人均 | 地址 |",
        "|------|------|------|------|------|",
    ]
    for s in shops:
        rating = s["rating"] if s["rating"] else "-"
        cost = s["cost"] if s["cost"] else "-"
        addr = (s["address"] or "-").replace("|", "\\|")
        lines.append(
            f"| {s['name']} | {s['tel'] or '-'} | {rating} | {cost} | {addr} |"
        )
    return "\n".join(lines)


def save_file(content, filename, output_dir):
    """保存文件"""
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    else:
        filepath = filename
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"已保存: {filepath}")


def build_filename(keywords, city, fmt):
    """生成文件名"""
    date = datetime.now().strftime("%Y%m%d")
    kw = keywords.replace(" ", "_")
    city_clean = city.replace(" ", "_")
    return f"{date}_{city_clean}_{kw}.{fmt}"


# ========== 主流程 ==========

def main():
    args = parse_args()

    # 1. 搜索 POI ID
    print(f"正在搜索「{args.city} + {args.keywords}」...")
    poi_ids = search_poi_ids(args.api_key, args.keywords, args.city, args.max_results, args.delay)
    print(f"共找到 {len(poi_ids)} 个 POI，正在获取详情...")

    # 2. 批量获取详情
    pois = fetch_details(args.api_key, poi_ids, args.delay)
    shops = parse_shops(pois)
    print(f"获取详情完成，共 {len(shops)} 条数据")

    # 3. 过滤 & 排序
    shops = filter_and_sort(shops, args.min_rating, args.sort_by)
    print(f"过滤后 {len(shops)} 家（评分≥{args.min_rating}，有电话）")

    # 4. 输出
    formats = [f.strip() for f in args.output.split(",")]
    filename_base = build_filename(args.keywords, args.city, "").rstrip(".")

    for fmt in formats:
        if fmt == "table":
            format_table(shops)
        elif fmt == "md":
            content = format_markdown(shops, args.keywords, args.city)
            filename = filename_base + ".md"
            if args.output_dir or len(shops) > 0:
                save_file(content, filename, args.output_dir)
            else:
                print(content)
        elif fmt == "json":
            content = json.dumps(shops, ensure_ascii=False, indent=2)
            filename = filename_base + ".json"
            if args.output_dir or len(shops) > 0:
                save_file(content, filename, args.output_dir)
            else:
                print(content)


if __name__ == "__main__":
    main()
