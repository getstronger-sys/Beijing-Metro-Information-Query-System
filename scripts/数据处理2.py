import json
import os
from pathlib import Path


def transform_data(input_file, output_file):
    # 读取原始 JSON 数据（假设为字典格式，键为站点名称）
    if not os.path.exists(input_file):
        print(f"输入文件 {input_file} 不存在！")
        return

    with open(input_file, "r", encoding="utf-8") as f:
        original_data = json.load(f)

    # 用字典存储转换后的数据，键为站点名称
    new_data_dict = {}

    # 先将原始数据转换为带 "station" 字段的记录
    for station, details in original_data.items():
        new_data_dict[station] = {
            "station": station,
            "neighbors": details.get("neighbors", []),
            "is_transfer": details.get("is_transfer", False)
        }

    # 遍历原始数据，为每个站点的邻居添加反向链接
    for station, details in original_data.items():
        for neighbor in details.get("neighbors", []):
            neighbor_station = neighbor["name"]
            reverse_link = {
                "name": station,
                "distance": neighbor["distance"],  # 此处保持原单位（米）
                "line": neighbor["line"]
            }
            # 如果该邻居站点已经存在于 new_data_dict，则检查是否已有该反向链接
            if neighbor_station in new_data_dict:
                # 如果已有同一条反向链接，则跳过，否则追加
                existing_links = new_data_dict[neighbor_station]["neighbors"]
                if not any(link["name"] == station and link["line"] == neighbor["line"] for link in existing_links):
                    existing_links.append(reverse_link)
            else:
                # 如果该邻居站点尚未存在，则创建一个新记录（设置 is_transfer 为 False，或根据实际情况调整）
                new_data_dict[neighbor_station] = {
                    "station": neighbor_station,
                    "neighbors": [reverse_link],
                    "is_transfer": False
                }

    # 转换为列表形式
    new_data = list(new_data_dict.values())

    # 保存新的 JSON 数据
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(new_data, f, ensure_ascii=False, indent=4)

    print(f"转换完成，新数据保存在 {output_file}")


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    input_json = str((data_dir / "adjusted_subway_data.json").resolve())
    output_json = str((data_dir / "new_adjusted_subway_data.json").resolve())
    transform_data(input_json, output_json)
