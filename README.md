## 北京地铁线路查询系统（课程设计）

本项目提供一个基于 Tkinter 的北京地铁线路查询可视化系统，支持最短时间与最少换乘两种策略，并整合了发车时刻、环线发车时刻、线路顺序等辅助数据的离线处理脚本。

### 目录结构

```
.
├─ app/                   # 应用入口
│  └─ main.py             # Tkinter 图形界面（登录 + 查询）
├─ scripts/               # 数据处理脚本（离线一次性执行）
│  ├─ 处理发车时间.py         # 将地铁.xlsx 转成 data/subway_times.json
│  ├─ 处理环线发车时间.py       # 将地铁环线.xlsx 转成 data/circular_departure_times.json
│  ├─ 处理地铁信息.py         # 将原始“距离”文本转为 data/processed_subway_data.json
│  ├─ 站点信息处理.py         # processed_subway_data.json → adjusted_subway_data.json
│  ├─ 数据处理2.py           # adjusted_subway_data.json → new_adjusted_subway_data.json
│  ├─ 站点顺序处理.py         # 由“距离”文本生成 data/line_orders.json
│  ├─ 测试.py / ceshi.py / 铁路.py  # 小脚本与调试验证
├─ data/                  # 数据与原始资料
│  ├─ 地铁.xlsx
│  ├─ 地铁环线.xlsx
│  ├─ 距离                  # 原始线路与站点顺序文本
│  ├─ processed_subway_data.json
│  ├─ adjusted_subway_data.json
│  ├─ new_adjusted_subway_data.json
│  ├─ subway_times.json
│  ├─ circular_departure_times.json
│  └─ line_orders.json
├─ assets/
│  └─ logo.png
└─ README.md
```

### 运行环境

- Python 3.9+
- Windows（已在 Windows 下测试）

建议安装依赖：

```
pip install -r requirements.txt
```

### 快速开始

1) 准备数据（如已有 `data/*.json` 可跳过）

- 将原始 Excel 放在 `data/`：`地铁.xlsx`、`地铁环线.xlsx`
- 将原始“距离”文本目录放在 `data/距离`
- 运行以下脚本依次生成数据：

```
python scripts/处理地铁信息.py        # 生成 processed_subway_data.json
python scripts/站点信息处理.py        # 生成 adjusted_subway_data.json
python scripts/数据处理2.py          # 生成 new_adjusted_subway_data.json
python scripts/站点顺序处理.py        # 生成 line_orders.json
python scripts/处理发车时间.py        # 生成 subway_times.json
python scripts/处理环线发车时间.py      # 生成 circular_departure_times.json
```

2) 启动应用

```
python app/main.py
```

登录账号：`2023213677`  密码：`我爱bupt`

### 功能说明

- 最短时间与最少换乘两种路径策略
- 显示换乘等待时间、累计时间、距离与票价估算
- 支持在线编辑并保存发车时刻 JSON（环线/非环线）

### 开发说明

- 所有路径已改为项目内相对路径，请保持目录结构不变
- 如需替换数据，只需更新 `data/` 下对应文件

### 依赖

运行脚本需要：
- pandas
- openpyxl（用于读取 Excel）

图形界面：
- Tkinter（Python 标准库）

### 常见问题

- 如果 logo 无法显示，检查 `assets/logo.png` 是否存在
- 如果找不到数据文件，确认 `data/` 下是否包含对应 json


