import json
from collections import defaultdict
import os
from pathlib import Path


def adjust_data_format(original_data):
    """
    将原始数据调整为支持换乘点的新格式。

    :param original_data: 原始数据，格式为 { "站点名称": [("相邻站点", 距离, "线路名称"), ...] }
    :return: 调整后的数据，格式为 { "站点名称": { "neighbors": [{"name": "相邻站点", "distance": 距离, "line": "线路名称"}], "is_transfer": true/false } }
    """
    adjusted_data = {}

    # 第一步：遍历原始数据，构建调整后的数据结构
    for station, neighbors in original_data.items():
        adjusted_data[station] = {
            "neighbors": [],
            "is_transfer": False  # 默认不是换乘点
        }
        for neighbor in neighbors:
            neighbor_name, distance, line = neighbor
            adjusted_data[station]["neighbors"].append({
                "name": neighbor_name,
                "distance": distance,
                "line": line
            })

    # 第二步：标记换乘点
    # 如果一个站点属于多条线路，则标记为换乘点
    station_lines = defaultdict(set)  # 记录每个站点所属的线路
    for station, data in adjusted_data.items():
        for neighbor in data["neighbors"]:
            line = neighbor["line"]
            station_lines[station].add(line)

    for station, lines in station_lines.items():
        if len(lines) > 1:
            adjusted_data[station]["is_transfer"] = True  # 标记为换乘点

    return adjusted_data


def main():
    # 文件路径（改为项目相对路径 data/）
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    input_file = str((data_dir / "processed_subway_data.json").resolve())
    output_file = str((data_dir / "adjusted_subway_data.json").resolve())

    # 检查文件是否存在
    if not os.path.exists(input_file):
        print(f"错误：文件 '{input_file}' 不存在！")
        return

    # 加载原始数据
    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            original_data = json.load(file)
    except Exception as e:
        print(f"加载文件时出错：{e}")
        return

    # 调整数据格式
    adjusted_data = adjust_data_format(original_data)

    # 保存调整后的数据
    try:
        with open(output_file, 'w', encoding='utf-8') as file:
            json.dump(adjusted_data, file, ensure_ascii=False, indent=4)
        print(f"数据格式调整完成，已保存到 {output_file}")
    except Exception as e:
        print(f"保存文件时出错：{e}")


if __name__ == "__main__":
    main()