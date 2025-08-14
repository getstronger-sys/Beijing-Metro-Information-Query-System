import re
import json
from pathlib import Path

# 原始数据文件路径（改为项目相对路径 data/）
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / 'data'
data_file = str((DATA_DIR / '距离').resolve())
output_file = str((DATA_DIR / 'processed_subway_data.json').resolve())

# 读取并处理数据
def process_subway_data(file_path):
    subway_data = {}
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            parts = line.strip().split(' ')
            if len(parts) < 3:
                continue
            line_name = parts[0]  # 地铁线路名
            stations = parts[1:]  # 剩余部分为站点及距离
            for i in range(0, len(stations) - 2, 2):
                station1 = stations[i]
                station2 = stations[i + 2]
                try:
                    distance = int(stations[i + 1])
                except ValueError:
                    continue  # 跳过非数值数据

                if station1 not in subway_data:
                    subway_data[station1] = []
                if station2 not in subway_data:
                    subway_data[station2] = []
                subway_data[station1].append((station2, distance, line_name))
                subway_data[station2].append((station1, distance, line_name))
    return subway_data

# 保存为 JSON 格式
def save_to_json(data, output_path):
    with open(output_path, 'w', encoding='utf-8') as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=4)

# 执行数据处理并保存
data = process_subway_data(data_file)
save_to_json(data, output_file)
print(f"数据已处理并保存至 {output_file}")
