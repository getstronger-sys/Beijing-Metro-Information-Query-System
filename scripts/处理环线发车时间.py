import pandas as pd
import json
import re
from pathlib import Path


def process_circular_departure_times(file_path):
    """
    读取包含环线发车时刻的 Excel 文件，并处理成字典格式。

    假定文件中表头类似于：
      二号线(顺时针方向)工作日    二号线(顺时针方向)周末    二号线(逆时针方向)工作日    二号线(逆时针方向)周末
    后续行是具体的发车时刻。
    """
    # 正则表达式：匹配“线路名称(顺时针方向)工作日”这种格式
    pattern = re.compile(r'([\u4e00-\u9fa5A-Za-z\d]+线)\((顺时针|逆时针)方向\)(工作日|周末)')

    df = pd.read_excel(file_path)
    result = {}

    # 遍历所有列
    for col in df.columns:
        col_clean = str(col).strip().replace('（', '(').replace('）', ')')
        match = pattern.match(col_clean)
        if not match:
            print(f"跳过列: {col_clean}（格式无法识别）")
            continue

        line, direction, day_type = match.groups()

        # 初始化字典结构：
        # result[line] -> 字典，键为方向（"顺时针"或"逆时针"）
        # result[line][direction] -> 字典，键为工作日或周末
        result.setdefault(line, {}).setdefault(direction, {})[day_type] = df[col].dropna().astype(str).tolist()

    return result


if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parents[1]
    DATA_DIR = BASE_DIR / "data"
    input_file = str((DATA_DIR / "地铁环线.xlsx").resolve())
    output_path = str((DATA_DIR / "circular_departure_times.json").resolve())

    departure_data = process_circular_departure_times(input_file)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(departure_data, f, ensure_ascii=False, indent=2)

    print(f"转换完成，已保存为 {output_path}")
