import json
import os
from pathlib import Path

# 文件路径（改为项目相对路径 data/subway_times.json）
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
file_path = str((DATA_DIR / "subway_times.json").resolve())

# 检查文件是否存在
if not os.path.exists(file_path):
    print("找不到 JSON 文件，请确认路径是否正确")
else:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            print("JSON 文件读取成功！")

            # 示例访问一号线的环球度假村工作日首班车时间
            line = "一号线"
            station = "环球度假村"
            day_type = "工作日"

            times = data.get(line, {}).get(station, {}).get(day_type, [])
            if times:
                print(f"{line} - {station} - {day_type} 的发车时间：")
                for t in times:
                    print(t)
            else:
                print("找不到对应的线路、车站或时间类型")

    except json.JSONDecodeError as e:
        print("JSON 文件格式错误：", e)
