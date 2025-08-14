import json
from pathlib import Path


def process_line_info(file_path):
    """
    读取包含线路及站点信息的文件，并处理成字典：
    key 为线路名，value 为该线路的站点顺序列表（不含距离）。

    文件中每一行格式类似：
    一号线 古城 1921 八角游乐园 1953 八宝山 1479 玉泉路 ... 环球度假区  #
    """
    orders = {}
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # 按空格拆分，每个 token 包括站点名称和距离（最后一个为 '#'）
            tokens = line.split()
            # 移除末尾的 '#' 标记
            if tokens and tokens[-1] == "#":
                tokens = tokens[:-1]
            if not tokens:
                continue
            # 第一项为线路名称
            line_name = tokens[0]
            stations = []
            # 后续 token 交替为站点名称和距离，站点名称在索引 1,3,5,...
            for i in range(1, len(tokens), 2):
                stations.append(tokens[i])
            orders[line_name] = stations
    return orders


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    file_path = str((data_dir / "距离").resolve())
    line_orders = process_line_info(file_path)

    # 将处理后的结果保存到 JSON 文件中
    output_path = str((data_dir / "line_orders.json").resolve())
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(line_orders, f, ensure_ascii=False, indent=2)

    print(f"已将站点顺序保存到 {output_path}")
