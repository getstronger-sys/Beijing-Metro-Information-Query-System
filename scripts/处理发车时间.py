import pandas as pd
import json
import re
from pathlib import Path

# 加载 Excel 文件（改为相对路径 data/地铁.xlsx）
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
file_path = str((DATA_DIR / '地铁.xlsx').resolve())
df = pd.read_excel(file_path)

# 正则表达式提取“线路”“方向”“日制”，支持多种格式
pattern = re.compile(r'([\u4e00-\u9fa5A-Za-z\d]+线\d*)\((.*?)方向\)(工作日|周末)')

result = {}

for col in df.columns:
    col_clean = str(col).strip().replace('（', '(').replace('）', ')')
    match = pattern.match(col_clean)
    if not match:
        print(f"跳过列: {col}（格式无法识别）")
        continue

    line, direction, day_type = match.groups()

    # 初始化字典结构
    result.setdefault(line, {}).setdefault(direction, {})[day_type] = df[col].dropna().astype(str).tolist()

# 输出 JSON 文件到 data 目录
output_path = str((DATA_DIR / 'subway_times.json').resolve())
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"转换完成，已保存为 {output_path}")
