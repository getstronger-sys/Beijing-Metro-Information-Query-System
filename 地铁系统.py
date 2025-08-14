import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import heapq
import os
from datetime import datetime, timedelta
from heapq import heappush, heappop
import time

# 数据文件路径
SUBWAY_TIMES_PATH = r"E:\Desktop\项目\数据结构课程设计大作业_2023213677_李炜仪\数据结构课程设计大作业_2023213677_李炜仪_源码\subway_times.json"
CIRCULAR_TIMES_PATH = r"E:\Desktop\项目\数据结构课程设计大作业_2023213677_李炜仪\数据结构课程设计大作业_2023213677_李炜仪_源码\circular_departure_times.json"
SUBWAY_DATA_PATH = r"E:\Desktop\项目\数据结构课程设计大作业_2023213677_李炜仪\数据结构课程设计大作业_2023213677_李炜仪_源码\new_adjusted_subway_data.json"
LINE_ORDERS_PATH = r"E:\Desktop\项目\数据结构课程设计大作业_2023213677_李炜仪\数据结构课程设计大作业_2023213677_李炜仪_源码\line_orders.json"
LOGO_PATH = r"E:\Desktop\项目\数据结构课程设计大作业_2023213677_李炜仪\数据结构课程设计大作业_2023213677_李炜仪_源码\logo.png"


import heapq  # 用于优先队列，支持路径搜索中按时间或换乘数排序

# 居中显示窗口（用于 Tkinter GUI 窗口）
def center_window(win):
    win.update_idletasks()  # 强制刷新以获取当前窗口尺寸
    width = win.winfo_width()
    height = win.winfo_height()
    x = (win.winfo_screenwidth() // 2) - (width // 2)  # 计算水平居中位置
    y = (win.winfo_screenheight() // 2) - (height // 2)  # 计算垂直居中位置
    win.geometry(f"{width}x{height}+{x}+{y}")  # 设置窗口位置


# 根据总行驶距离计算票价（北京地铁分段计费规则）
def calculate_fare(distance_km):
    if distance_km <= 6:
        return 3  # 0-6km，3元
    elif distance_km <= 12:
        return 4  # 6-12km，4元
    elif distance_km <= 22:
        return 5  # 12-22km，5元
    elif distance_km <= 32:
        return 6  # 22-32km，6元
    else:
        # 超出32km部分，每20km加1元（不足20km也加1元）
        extra = distance_km - 32
        extra_cost = int(extra / 20) + (1 if extra % 20 > 0 else 0)
        return 6 + extra_cost


# 表示某个站点的邻接站（连接信息）
class Neighbor:
    def __init__(self, name, distance, line):
        self.name = name            # 邻接站名称
        self.distance = distance    # 距离（单位：米）
        self.line = line            # 所在线路名


# 表示一个地铁站，包括是否为换乘站和它的所有邻接站
class Station:
    def __init__(self, name, is_transfer):
        self.name = name                  # 站点名
        self.is_transfer = is_transfer    # 是否为换乘站（布尔）
        self.neighbors = []               # 邻接站列表（Neighbor 对象）

    def add_neighbor(self, name, distance, line):
        # 添加一条邻接关系
        self.neighbors.append(Neighbor(name, distance, line))


# 表示路径查询结果，包括路径、值（时间/换乘数）、以及路径细节段落
class PathResult:
    def __init__(self, path, value, segments):
        self.path = path              # 路径站点列表
        self.value = value            # 总时间或换乘数
        self.segments = segments      # 每段路径信息（用于展示）


# 路径搜索中使用的节点对象（封装当前路径状态）
class PathNode:
    def __init__(self, station, time_cost, path, current_line, segments):
        self.station = station            # 当前站点
        self.time_cost = time_cost        # 累计时间（分钟）
        self.path = path                  # 当前经过的路径（站点名列表）
        self.current_line = current_line  # 当前所在的线路
        self.segments = segments          # 路径的详细段落信息

    def __lt__(self, other):
        # 用于堆排序，按时间升序排列
        return self.time_cost < other.time_cost


# 地铁图类（核心）：负责建图、路径搜索等功能
def center_window(win):
    win.update_idletasks()
    width = win.winfo_width()
    height = win.winfo_height()
    x = (win.winfo_screenwidth() // 2) - (width // 2)
    y = (win.winfo_screenheight() // 2) - (height // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")

def calculate_fare(distance_km):
    if distance_km <= 6:
        return 3
    elif distance_km <= 12:
        return 4
    elif distance_km <= 22:
        return 5
    elif distance_km <= 32:
        return 6
    else:
        extra = distance_km - 32
        extra_cost = int(extra / 20) + (1 if extra % 20 > 0 else 0)
        return 6 + extra_cost


class Neighbor:
    def __init__(self, name, distance, line):
        self.name = name
        self.distance = distance
        self.line = line


class Station:
    def __init__(self, name, is_transfer):
        self.name = name
        self.is_transfer = is_transfer
        self.neighbors = []

    def add_neighbor(self, name, distance, line):
        self.neighbors.append(Neighbor(name, distance, line))


class PathResult:
    def __init__(self, path, value, segments):
        self.path = path
        self.value = value
        self.segments = segments


class PathNode:
    def __init__(self, station, time_cost, path, current_line, segments):
        self.station = station
        self.time_cost = time_cost
        self.path = path
        self.current_line = current_line
        self.segments = segments

    def __lt__(self, other):
        return self.time_cost < other.time_cost


class MetroGraph:
    def __init__(self):
        self.graph = {}

    def add_station(self, name, is_transfer):
        if name not in self.graph:
            self.graph[name] = Station(name, is_transfer)

    def add_line(self, station1, station2, distance, line):
        if station1 in self.graph and station2 in self.graph:
            self.graph[station1].add_neighbor(station2, distance, line)
            self.graph[station2].add_neighbor(station1, distance, line)

    def remove_line(self, line, station1, station2):
        if station1 in self.graph:
            self.graph[station1].neighbors = [
                n for n in self.graph[station1].neighbors if not (n.name == station2 and n.line == line)]
        if station2 in self.graph:
            self.graph[station2].neighbors = [
                n for n in self.graph[station2].neighbors if not (n.name == station1 and n.line == line)]

    def shortest_time_path(self, start, end, speeds, transfer_time, stay_time):
        initial_node = PathNode(start, 0, [start], "", [])
        heap = [(initial_node.time_cost, initial_node)]
        visited = set()
        while heap:
            cur_cost, node = heapq.heappop(heap)
            if node.station == end:
                return PathResult(node.path, node.time_cost, node.segments)
            state = f"{node.station}#{node.current_line}"
            if state in visited:
                continue
            visited.add(state)
            if node.station not in self.graph:
                continue
            for neighbor in self.graph[node.station].neighbors:
                speed = speeds.get(neighbor.line, 40.0)
                travel_time = (neighbor.distance / 1000) / speed * 60
                transfer_flag = False
                if node.current_line and neighbor.line != node.current_line:
                    travel_time += transfer_time
                    transfer_flag = True
                segment = {
                    "from": node.station,
                    "to": neighbor.name,
                    "line": neighbor.line,
                    "distance": neighbor.distance / 1000,
                    "time": travel_time,
                    "transfer": transfer_flag
                }
                new_segments = node.segments + [segment]
                new_path = node.path + [neighbor.name]
                new_time = node.time_cost + travel_time + stay_time
                new_node = PathNode(neighbor.name, new_time, new_path, neighbor.line, new_segments)
                heapq.heappush(heap, (new_node.time_cost, new_node))
        return None

    def min_transfer_path(self, start, end):
        heap = []
        heappush(heap, (0, 0.0, start, [start], "", []))
        visited = set()
        while heap:
            transfers, total_distance, station, path, current_line, segments = heappop(heap)
            if station == end:
                return PathResult(path, transfers, segments)
            state = f"{station}#{current_line}"
            if state in visited:
                continue
            visited.add(state)
            if station not in self.graph:
                continue
            for neighbor in self.graph[station].neighbors:
                new_transfers = transfers if (not current_line or neighbor.line == current_line) else transfers + 1
                is_transfer = (current_line != "" and neighbor.line != current_line)
                segment = {
                    "from": station,
                    "to": neighbor.name,
                    "line": neighbor.line,
                    "transfer": is_transfer,
                    "distance": neighbor.distance
                }
                new_segments = segments + [segment]
                new_path = path + [neighbor.name]
                new_distance = total_distance + neighbor.distance
                heappush(heap, (new_transfers, new_distance, neighbor.name, new_path, neighbor.line, new_segments))
        return None

    def get_distance_along_line(self, line, start_station, end_station, reverse=False):
        order = LINE_STATION_ORDERS.get(line)
        if not order:
            return None
        if reverse:
            order = order[::-1]
        try:
            start_idx = order.index(start_station)
            end_idx = order.index(end_station)
        except ValueError:
            return None
        if start_idx > end_idx:
            return None
        total_distance = 0
        for i in range(start_idx, end_idx):
            s = order[i]
            t = order[i + 1]
            found = False
            if s in self.graph:
                for neighbor in self.graph[s].neighbors:
                    if neighbor.name == t and neighbor.line == line:
                        total_distance += neighbor.distance
                        found = True
                        break
            if not found:
                return None
        return total_distance

    def get_line_distance(self, line, start, end):
        distances = {start: 0}
        heap = [(0, start)]
        while heap:
            cur_dist, cur_station = heapq.heappop(heap)
            if cur_station == end:
                return cur_dist
            if cur_station not in self.graph:
                continue
            for neighbor in self.graph[cur_station].neighbors:
                if neighbor.line == line:
                    nd = cur_dist + neighbor.distance
                    if neighbor.name not in distances or nd < distances[neighbor.name]:
                        distances[neighbor.name] = nd
                        heapq.heappush(heap, (nd, neighbor.name))
        return None


# 全局线路顺序数据，加载自 LINE_ORDERS_PATH。如果文件不存在，则为空字典。
LINE_STATION_ORDERS = {}


def determine_segment_direction(line, current_station, next_station):
    order = LINE_STATION_ORDERS.get(line)
    if order is None:
        return None
    try:
        idx_current = order.index(current_station)
        idx_next = order.index(next_station)
    except ValueError:
        return None
    return (order[-1] + "方向") if idx_next > idx_current else (order[0] + "方向")


def parse_departure_times(text):

    try:
        result = json.loads(text)
        return result
    except Exception as e:
        messagebox.showerror("解析错误", f"发车时刻输入格式错误：{e}")
        return {}


def show_input_example():
    example = (
        "【环线示例】\n\n"
        "{\n"
        '  "十号线": {\n'
        '    "顺时针": {\n'
        '      "工作日": ["04:51:00","04:57:00","05:03:00"],\n'
        '      "周末": ["04:55:00","05:01:00","05:07:00"]\n'
        "    },\n"
        '    "逆时针": {\n'
        '      "工作日": ["04:53:00","04:59:00","05:05:00"],\n'
        '      "周末": ["04:57:00","05:03:00","05:09:00"]\n'
        "    }\n"
        "  }\n"
        "}\n\n"
        "【非环线示例】\n\n"
        "{\n"
        '  "二号线": { \n'
        '    "积水潭": {\n'
        '      "工作日": ["05:09:00","05:17:00","05:23:00"],\n'
        '      "周末": ["05:12:00","05:20:00","05:26:00"]\n'
        "    }\n"
        "  }\n"
        "}\n"
    )
    win = tk.Toplevel()
    win.title("发车时刻输入示例")
    tk.Label(win, text=example, justify="left", padx=10, pady=10).pack()
    ttk.Button(win, text="关闭", command=win.destroy).pack(pady=5)


def open_departure_schedule_editor(master, schedule, file_path):
    editor = tk.Toplevel(master)
    editor.title("编辑发车时刻")
    editor.geometry("500x400")
    text_area = scrolledtext.ScrolledText(editor, width=60, height=20)
    text_area.pack(expand=True, fill="both", padx=10, pady=10)
    try:
        json_text = json.dumps(schedule, ensure_ascii=False, indent=2)
    except Exception:
        json_text = "{}"
    text_area.insert(tk.END, json_text)

    def save_schedule():
        try:
            new_schedule = json.loads(text_area.get("1.0", tk.END))
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(new_schedule, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("保存成功", "发车时刻已更新！")
            editor.destroy()
        except Exception as e:
            messagebox.showerror("错误", f"JSON 格式错误: {e}")

    save_btn = ttk.Button(editor, text="保存发车时刻", command=save_schedule)
    save_btn.pack(pady=5)


class MetroSystemGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("北京地铁线路查询系统")
        self.graph = MetroGraph()
        self.load_data()  # 从 SUBWAY_DATA_PATH 加载站点数据

        # 加载非环线发车时刻数据
        self.departure_schedule = {}
        if os.path.exists(SUBWAY_TIMES_PATH):
            try:
                with open(SUBWAY_TIMES_PATH, "r", encoding="utf-8") as f:
                    self.departure_schedule = json.load(f)
            except Exception as e:
                messagebox.showerror("加载发车时间数据错误", f"加载发车时间数据时出错：{e}")

        # 加载环线发车时刻数据
        self.circular_departure_schedule = {}
        if os.path.exists(CIRCULAR_TIMES_PATH):
            try:
                with open(CIRCULAR_TIMES_PATH, "r", encoding="utf-8") as f:
                    self.circular_departure_schedule = json.load(f)
            except Exception as e:
                messagebox.showerror("加载环线发车时间数据错误", f"加载环线发车时间数据时出错：{e}")

        # 加载线路顺序数据
        global LINE_STATION_ORDERS
        if os.path.exists(LINE_ORDERS_PATH):
            try:
                with open(LINE_ORDERS_PATH, "r", encoding="utf-8") as f:
                    LINE_STATION_ORDERS = json.load(f)
            except Exception as e:
                messagebox.showerror("加载线路顺序数据错误", f"加载线路顺序数据时出错：{e}")
        else:
            LINE_STATION_ORDERS = {}

        self.speeds = {
            "一号线": 37.5, "二号线": 40.0, "四号线": 45.0, "五号线": 40.0,
            "六号线": 50.0, "七号线": 40.0, "八号线": 40.0, "九号线": 40.0,
            "十号线": 40.0, "十二号线": 40.0, "十三号线": 37.5, "十四号线": 37.5,
            "十五号线": 40.0, "十六号线": 40.0, "昌平线": 50.0, "房山线": 50.0,
            "亦庄线": 40.0, "机场线": 45.0, "八通线": 35.0
        }
        self.transfer_time = 5  # 换乘延迟（分钟）
        self.stay_time = 1
        self.create_widgets()
        # 调用更新时间
        self.update_time()


    def create_widgets(self):
        # 顶部区域增加 Logo、欢迎文字和右侧当前时间
        top_logo_frame = ttk.Frame(self.master, padding=10)
        top_logo_frame.grid(row=0, column=0, columnspan=3, sticky="ew")

        # 配置三列，其中中间列扩展填充
        top_logo_frame.columnconfigure(0, weight=0)
        top_logo_frame.columnconfigure(1, weight=1)
        top_logo_frame.columnconfigure(2, weight=0)

        try:
            self.logo_img = tk.PhotoImage(file=LOGO_PATH)
            logo_label = tk.Label(top_logo_frame, image=self.logo_img)
            logo_label.grid(row=0, column=0, padx=(0, 15), pady=5, sticky="w")
        except Exception as e:
            messagebox.showwarning("图片加载错误", f"加载logo图片失败：{e}")

        # 第二列，欢迎文字
        welcome_label = tk.Label(top_logo_frame, text="用户2023213677\n北京地铁线路查询系统欢迎您！",
                                 font=("Arial", 20, "bold"))
        welcome_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # 第三列，右侧当前时间
        self.time_label = tk.Label(top_logo_frame, font=("Arial", 14), anchor="e")
        self.time_label.grid(row=0, column=2, padx=10, pady=5, sticky="e")

        try:
            self.logo_img = tk.PhotoImage(file=LOGO_PATH)
            logo_label = tk.Label(top_logo_frame, image=self.logo_img)
            # 第一列，Logo放在左边，右侧间距15像素
            logo_label.grid(row=0, column=0, padx=(0, 15), pady=5, sticky="w")
        except Exception as e:
            messagebox.showwarning("图片加载错误", f"加载logo图片失败：{e}")

        # 第二列，欢迎文字，左对齐
        welcome_label = tk.Label(top_logo_frame, text="用户2023213677\n北京地铁线路查询系统欢迎您！", font=("Arial", 20, "bold"))
        welcome_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")


        # 其余控件放在下面区域
        top_frame = ttk.Frame(self.master, padding="10")
        top_frame.grid(row=1, column=0, columnspan=3, sticky="ew")
        ttk.Label(top_frame, text="起点:").grid(row=0, column=0, padx=5, pady=5)
        self.start_entry = ttk.Entry(top_frame, width=15)
        self.start_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(top_frame, text="终点:").grid(row=0, column=2, padx=5, pady=5)
        self.end_entry = ttk.Entry(top_frame, width=15)
        self.end_entry.grid(row=0, column=3, padx=5, pady=5)
        ttk.Label(top_frame, text="策略:").grid(row=0, column=4, padx=5, pady=5)
        self.strategy_combo = ttk.Combobox(top_frame, values=["最短时间", "最少换乘次数"], state="readonly", width=12)
        self.strategy_combo.current(0)
        self.strategy_combo.grid(row=0, column=5, padx=5, pady=5)
        edit_non_circular_btn = ttk.Button(top_frame, text="编辑非环线发车时刻",
                                           command=lambda: open_departure_schedule_editor(self.master,
                                                                                          self.departure_schedule,
                                                                                          SUBWAY_TIMES_PATH))
        edit_non_circular_btn.grid(row=0, column=6, padx=5, pady=5)
        edit_circular_btn = ttk.Button(top_frame, text="编辑环线发车时刻",
                                       command=lambda: open_departure_schedule_editor(self.master,
                                                                                      self.circular_departure_schedule,
                                                                                      CIRCULAR_TIMES_PATH))
        edit_circular_btn.grid(row=0, column=7, padx=5, pady=5)

        add_frame = ttk.LabelFrame(self.master, text="添加线路", padding="10")
        add_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ns")
        ttk.Label(add_frame, text="站点1:").grid(row=0, column=0, padx=5, pady=5)
        self.add_station1_entry = ttk.Entry(add_frame, width=15)
        self.add_station1_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(add_frame, text="站点2:").grid(row=1, column=0, padx=5, pady=5)
        self.add_station2_entry = ttk.Entry(add_frame, width=15)
        self.add_station2_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(add_frame, text="距离（米）:").grid(row=2, column=0, padx=5, pady=5)
        self.add_distance_entry = ttk.Entry(add_frame, width=15)
        self.add_distance_entry.grid(row=2, column=1, padx=5, pady=5)
        ttk.Label(add_frame, text="线路名称:").grid(row=3, column=0, padx=5, pady=5)
        self.add_line_entry = ttk.Entry(add_frame, width=15)
        self.add_line_entry.grid(row=3, column=1, padx=5, pady=5)
        ttk.Label(add_frame, text="发车时刻（JSON格式）:").grid(row=4, column=0, padx=5, pady=5)
        self.departure_time_entry = ttk.Entry(add_frame, width=15)
        self.departure_time_entry.grid(row=4, column=1, padx=5, pady=5)
        example_btn = ttk.Button(add_frame, text="查看输入示例", command=show_input_example)
        example_btn.grid(row=4, column=2, padx=5, pady=5)
        ttk.Label(add_frame, text="线路类型:").grid(row=5, column=0, padx=5, pady=5)
        self.line_type_combo = ttk.Combobox(add_frame, values=["非环线", "环线"], state="readonly", width=10)
        self.line_type_combo.current(0)
        self.line_type_combo.grid(row=5, column=1, padx=5, pady=5, sticky="w")
        add_btn = ttk.Button(add_frame, text="添加线路", command=self.add_line)
        add_btn.grid(row=6, column=0, columnspan=2, pady=5)

        remove_frame = ttk.LabelFrame(self.master, text="删除线路", padding="10")
        remove_frame.grid(row=2, column=2, padx=10, pady=10, sticky="ns")
        ttk.Label(remove_frame, text="线路名称:").grid(row=0, column=0, padx=5, pady=5)
        self.remove_line_entry = ttk.Entry(remove_frame, width=15)
        self.remove_line_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(remove_frame, text="站点1:").grid(row=1, column=0, padx=5, pady=5)
        self.remove_station1_entry = ttk.Entry(remove_frame, width=15)
        self.remove_station1_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(remove_frame, text="站点2:").grid(row=2, column=0, padx=5, pady=5)
        self.remove_station2_entry = ttk.Entry(remove_frame, width=15)
        self.remove_station2_entry.grid(row=2, column=1, padx=5, pady=5)
        remove_btn = ttk.Button(remove_frame, text="删除线路", command=self.remove_line)
        remove_btn.grid(row=3, column=0, columnspan=2, pady=5)

        result_frame = ttk.Frame(self.master, padding="10")
        result_frame.grid(row=2, column=1, padx=10, pady=10, sticky="nsew")
        self.result_text = scrolledtext.ScrolledText(result_frame, width=50, height=20)
        self.result_text.pack(expand=True, fill="both")

        query_frame = ttk.Frame(self.master, padding="10")
        query_frame.grid(row=3, column=0, columnspan=3)
        query_btn = ttk.Button(query_frame, text="查询", command=self.query)
        query_btn.pack(side="left", padx=10)
        detail_btn = ttk.Button(query_frame, text="路线详情", command=self.show_route_details)
        detail_btn.pack(side="left", padx=10)

        self.master.columnconfigure(1, weight=1)
        self.master.rowconfigure(2, weight=1)
        center_window(self.master)

    def update_time(self):
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=now)
        self.master.after(1000, self.update_time)
    def load_data(self):
        if os.path.exists(SUBWAY_DATA_PATH):
            try:
                with open(SUBWAY_DATA_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for station_obj in data:
                        station_name = station_obj.get("station")
                        is_transfer = station_obj.get("is_transfer", False)
                        self.graph.add_station(station_name, is_transfer)
                        for neighbor in station_obj.get("neighbors", []):
                            neighbor_name = neighbor.get("name")
                            distance = neighbor.get("distance")
                            line = neighbor.get("line")
                            self.graph.add_station(neighbor_name, False)
                            self.graph.add_line(station_name, neighbor_name, distance, line)
            except Exception as e:
                messagebox.showerror("加载数据错误", f"加载站点数据时出错：{e}")

    def update_subway_data(self):
        data = []
        for station in self.graph.graph.values():
            station_dict = {
                "station": station.name,
                "is_transfer": station.is_transfer,
                "neighbors": []
            }
            for n in station.neighbors:
                station_dict["neighbors"].append({
                    "name": n.name,
                    "distance": n.distance,
                    "line": n.line
                })
            data.append(station_dict)
        try:
            with open(SUBWAY_DATA_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("保存数据错误", f"写入站点数据时出错：{e}")

    def update_line_orders(self, line, station1, station2):
        global LINE_STATION_ORDERS
        if line not in LINE_STATION_ORDERS:
            LINE_STATION_ORDERS[line] = [station1, station2]
        else:
            order = LINE_STATION_ORDERS[line]
            if station1 not in order:
                order.append(station1)
            if station2 not in order:
                order.append(station2)
            LINE_STATION_ORDERS[line] = order
        try:
            with open(LINE_ORDERS_PATH, "w", encoding="utf-8") as f:
                json.dump(LINE_STATION_ORDERS, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("保存线路顺序错误", f"写入线路顺序数据时出错：{e}")

    def save_subway_times(self):
        try:
            with open(SUBWAY_TIMES_PATH, "w", encoding="utf-8") as f:
                json.dump(self.departure_schedule, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("保存发车时刻错误", f"写入发车时刻数据时出错：{e}")

    def save_circular_times(self):
        try:
            with open(CIRCULAR_TIMES_PATH, "w", encoding="utf-8") as f:
                json.dump(self.circular_departure_schedule, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("保存环线发车时刻错误", f"写入环线发车时刻数据时出错：{e}")

    def get_segment_direction(self, line, current_station, next_station):
        d = determine_segment_direction(line, current_station, next_station)
        if d is None and line in self.departure_schedule:
            return list(self.departure_schedule[line].keys())[0]
        return d

    def compute_cumulative_time(self, line, direction, boarding_station):
        order = LINE_STATION_ORDERS.get(line)
        if order and boarding_station in order:
            if direction == order[-1] + "方向":
                start_station = order[0]
                cumulative_distance = self.graph.get_distance_along_line(line, start_station, boarding_station)
                if cumulative_distance is None:
                    return 0
                travel_time = cumulative_distance / 1000 / self.speeds[line] * 60
                return travel_time
            elif direction == order[0] + "方向":
                start_station = order[-1]
                cumulative_distance = self.graph.get_distance_along_line(line, start_station, boarding_station,
                                                                         reverse=True)
                if cumulative_distance is None:
                    return 0
                travel_time = cumulative_distance / 1000 / self.speeds[line] * 60
                return travel_time
            else:
                return 0
        else:
            return 0

    def get_boarding_train_info(self, line, direction, boarding_station, current_time, day_type="工作日"):
        if line in self.circular_departure_schedule:
            if direction not in self.circular_departure_schedule[line]:
                direction = "顺时针"
            if isinstance(self.circular_departure_schedule[line][direction], dict):
                departures = self.circular_departure_schedule[line][direction].get(day_type, [])
            else:
                departures = self.circular_departure_schedule[line][direction]
        else:
            if line not in self.departure_schedule:
                return None, 0
            if direction not in self.departure_schedule[line]:
                direction = list(self.departure_schedule[line].keys())[0]
            if isinstance(self.departure_schedule[line][direction], dict):
                departures = self.departure_schedule[line][direction].get(day_type, [])
            else:
                departures = self.departure_schedule[line][direction]
        cumulative_minutes = self.compute_cumulative_time(line, direction, boarding_station)
        if cumulative_minutes is None:
            cumulative_minutes = 0
        today = current_time.date()
        future_arrivals = []
        for dep_str in departures:
            try:
                dep_time = datetime.strptime(dep_str, "%H:%M:%S").time()
                dep_datetime = datetime.combine(today, dep_time)
                if dep_datetime < current_time:
                    dep_datetime += timedelta(days=1)
                arrival_time = dep_datetime + timedelta(minutes=cumulative_minutes)
                if arrival_time >= current_time:
                    future_arrivals.append((arrival_time, (arrival_time - current_time).total_seconds() / 60))
            except Exception:
                continue
        if not future_arrivals:
            return None, 0
        return min(future_arrivals, key=lambda x: x[0])

    def query(self):
        start_station = self.start_entry.get().strip()
        end_station = self.end_entry.get().strip()
        strategy = self.strategy_combo.get()
        if not start_station or not end_station:
            messagebox.showwarning("输入错误", "请输入起点和终点站名！")
            return
        if start_station not in self.graph.graph or end_station not in self.graph.graph:
            messagebox.showwarning("输入错误", "输入的站点名称不存在，请检查！")
            return

        now = datetime.now()
        start_time_str = now.strftime("%H:%M:%S")
        simulated_time = now
        total_waiting = 0.0
        total_distance = 0.0
        total_transfer_time = 0.0

        route_segments = []
        current_line = None
        current_stations = []
        current_waiting = 0.0
        current_header = ""

        if strategy == "最短时间":
            result = self.graph.shortest_time_path(start_station, end_station, self.speeds, self.transfer_time,
                                                   self.stay_time)
        else:
            result = self.graph.min_transfer_path(start_station, end_station)
            if result:
                for seg in result.segments:
                    if seg.get("time") is None:
                        travel_minutes = None
                        for neighbor in self.graph.graph.get(seg["from"], Station(seg["from"], False)).neighbors:
                            if neighbor.name == seg["to"] and neighbor.line == seg["line"]:
                                travel_minutes = (neighbor.distance / 1000) / self.speeds.get(seg["line"], 40.0) * 60
                                break
                        seg["time"] = travel_minutes
        if not result:
            messagebox.showinfo("提示", "未找到可行路径！")
            return

        for seg in result.segments:
            total_distance += seg.get("distance", 0)
            if current_line is None or current_line != seg["line"]:
                if current_line is not None:
                    route_segments.append({
                        "line": current_line,
                        "header": current_header,
                        "stations": " → ".join(current_stations),
                        "waiting": current_waiting
                    })
                simulated_time += timedelta(minutes=self.transfer_time)
                transfer_start_time = simulated_time.strftime('%H:%M:%S')
                seg_direction = self.get_segment_direction(seg["line"], seg["from"], seg["to"])
                arrival_dt, waiting = self.get_boarding_train_info(seg["line"], seg_direction, seg["from"],
                                                                   simulated_time)
                if arrival_dt is None:
                    messagebox.showerror("错误", f"无法获取 {seg['line']} 方向 {seg['from']} 的发车信息！")
                    return
                waiting = max(waiting, 0)
                total_waiting += waiting
                total_transfer_time += self.transfer_time
                simulated_time = arrival_dt
                current_line = seg["line"]
                current_stations = [seg["from"]]
                current_waiting = waiting
                current_header = f"在 {transfer_start_time} 乘 {seg['line']}（{seg_direction}，到站时间: {arrival_dt.strftime('%H:%M:%S')}，等待: {waiting:.1f} 分钟）"
            current_stations.append(seg["to"])
            travel_minutes = seg.get("time")
            if travel_minutes is None:
                messagebox.showerror("错误", f"无法获取 {seg['from']}→{seg['to']} 的行驶时间！")
                return
            simulated_time += timedelta(minutes=travel_minutes)
        if current_line is not None:
            route_segments.append({
                "line": current_line,
                "header": current_header,
                "stations": " → ".join(current_stations),
                "waiting": current_waiting
            })

        estimated_arrival = simulated_time.strftime("%H:%M:%S")
        total_duration = (simulated_time - now).total_seconds() / 60
        if strategy == "最少换乘次数":
            total_distance /= 1000

        original_text = f"出发时间: {start_time_str}\n预计到站时间: {estimated_arrival}\n\n"
        for seg in route_segments:
            original_text += seg["header"] + "\n"
            original_text += seg["stations"] + "\n\n"
        original_text += f"总等待时间: {total_waiting:.1f} 分钟\n总行程时间: {total_duration:.1f} 分钟\n总距离: {total_distance:.2f} km\n票价: ¥{calculate_fare(total_distance)}"
        if strategy != "最短时间":
            original_text += f"\n换乘次数: {result.value} 次"
        original_text += f"\n累计换乘时间: {total_transfer_time:.1f} 分钟"

        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, original_text)

        formatted_win = tk.Toplevel(self.master)
        formatted_win.title("查询结果 - 格式化显示")
        header_lbl = tk.Label(formatted_win, text=f"出发时间: {start_time_str}\n预计到站时间: {estimated_arrival}",
                              font=("Arial", 12))
        header_lbl.pack(pady=5)

        segments_frame = tk.Frame(formatted_win)
        segments_frame.pack(fill="both", expand=True, padx=10, pady=10)
        colors = ["red", "green", "blue", "orange", "purple", "brown"]
        for idx, seg in enumerate(route_segments):
            seg_frame = tk.Frame(segments_frame, bd=2, relief="solid",
                                 highlightbackground=colors[idx % len(colors)],
                                 highlightcolor=colors[idx % len(colors)],
                                 highlightthickness=2, padx=5, pady=5)
            seg_frame.pack(fill="x", pady=5)
            header_seg = tk.Label(seg_frame, text=seg["header"], font=("Arial", 10, "bold"))
            header_seg.pack(anchor="w")
            stations_seg = tk.Label(seg_frame, text=seg["stations"], font=("Arial", 10))
            stations_seg.pack(anchor="w")
        footer_text = (f"总等待时间: {total_waiting:.1f} 分钟\n总行程时间: {total_duration:.1f} 分钟\n"
                       f"总距离: {total_distance:.2f} km\n票价: ¥{calculate_fare(total_distance)}\n累计换乘时间: {total_transfer_time:.1f} 分钟")
        if strategy != "最短时间":
            footer_text += f"\n换乘次数: {result.value} 次"
        footer_lbl = tk.Label(formatted_win, text=footer_text, font=("Arial", 12))
        footer_lbl.pack(pady=5)

    def show_route_details(self):
        start_station = self.start_entry.get().strip()
        end_station = self.end_entry.get().strip()
        if not start_station or not end_station:
            messagebox.showwarning("输入错误", "请输入起点和终点站名！")
            return
        if start_station not in self.graph.graph or end_station not in self.graph.graph:
            messagebox.showwarning("输入错误", "输入的站点名称不存在，请检查！")
            return

        now = datetime.now()
        start_time_str = now.strftime("%H:%M:%S")
        result = self.graph.shortest_time_path(start_station, end_station, self.speeds, self.transfer_time,
                                               self.stay_time)
        if not result:
            messagebox.showinfo("提示", "未找到最短时间路径！")
            return

        simulated_time = now
        detail_lines = [f"出发时间: {start_time_str}"]
        prev_line = None
        total_distance = 0.0
        for seg in result.segments:
            total_distance += seg.get("distance", 0)
            seg_direction = self.get_segment_direction(seg["line"], seg["from"], seg["to"])
            if prev_line is None or prev_line != seg["line"]:
                simulated_time += timedelta(minutes=self.transfer_time)
                arrival_dt, waiting = self.get_boarding_train_info(seg["line"], seg_direction, seg["from"],
                                                                   simulated_time)
                if arrival_dt is None:
                    waiting = 0
                    dep_info = "无班车信息"
                else:
                    dep_info = arrival_dt.strftime("%H:%M:%S")
                detail_lines.append(
                    f"在 {simulated_time.strftime('%H:%M:%S')} 乘 {seg['line']}（{seg_direction}，到站时间: {dep_info}，等待: {waiting:.1f} 分钟）")
                simulated_time = arrival_dt
            travel_minutes = seg.get("time")
            if travel_minutes is None:
                for neighbor in self.graph.graph.get(seg["from"], Station(seg["from"], False)).neighbors:
                    if neighbor.name == seg["to"] and neighbor.line == seg["line"]:
                        travel_minutes = (neighbor.distance / 1000) / self.speeds.get(seg["line"], 40.0) * 60
                        break
            simulated_time += timedelta(minutes=travel_minutes)
            detail_lines.append(
                f"{seg['from']} → {seg['to']} 行驶 {travel_minutes:.1f} 分钟，到达: {simulated_time.strftime('%H:%M:%S')}")
            prev_line = seg["line"]

        estimated_arrival = simulated_time.strftime("%H:%M:%S")
        total_duration = (simulated_time - now).total_seconds() / 60
        transfers_count = sum(1 for seg in result.segments if seg.get("transfer") is True)

        original_detail = f"出发时间: {start_time_str}\n预计到站时间: {estimated_arrival}\n\n"
        original_detail += "\n".join(detail_lines)
        original_detail += f"\n\n总行程时间: {total_duration:.1f} 分钟\n总距离: {total_distance:.2f} km\n票价: ¥{calculate_fare(total_distance)}\n换乘次数: {transfers_count} 次"

        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, original_detail)

        detail_win = tk.Toplevel(self.master)
        detail_win.title("路线详情 - 格式化显示")
        header_lbl = tk.Label(detail_win, text=f"出发时间: {start_time_str}\n预计到站时间: {estimated_arrival}",
                              font=("Arial", 12))
        header_lbl.pack(pady=5)
        text_area = scrolledtext.ScrolledText(detail_win, width=60, height=25, font=("Arial", 10))
        text_area.pack(expand=True, fill="both", padx=10, pady=10)
        text_area.insert(tk.END, original_detail)
        footer_text = f"总距离: {total_distance:.2f} km\n票价: ¥{calculate_fare(total_distance)}\n换乘次数: {transfers_count} 次"
        footer_lbl = tk.Label(detail_win, text=footer_text, font=("Arial", 12))
        footer_lbl.pack(pady=5)

    def add_line(self):
        station1 = self.add_station1_entry.get().strip()
        station2 = self.add_station2_entry.get().strip()
        distance_text = self.add_distance_entry.get().strip()
        line = self.add_line_entry.get().strip()
        dep_time_text = self.departure_time_entry.get().strip()
        if not station1 or not station2 or not distance_text or not line:
            messagebox.showwarning("输入错误", "请输入完整的线路信息！")
            return
        try:
            distance = float(distance_text)
            self.graph.add_station(station1, False)
            self.graph.add_station(station2, False)
            self.graph.add_line(station1, station2, distance, line)
            self.update_line_orders(line, station1, station2)
            messagebox.showinfo("提示", "线路添加成功！")
            if dep_time_text:
                dep_schedule = parse_departure_times(dep_time_text)
                if not dep_schedule:
                    messagebox.showwarning("格式错误", "请检查发车时刻输入格式是否正确！")
                else:
                    if self.line_type_combo.get() == "环线":
                        self.circular_departure_schedule[line] = dep_schedule.get(line, dep_schedule)
                        self.save_circular_times()
                    else:
                        self.departure_schedule[line] = dep_schedule.get(line, dep_schedule)
                        self.save_subway_times()
            self.update_subway_data()
        except ValueError:
            messagebox.showerror("输入错误", "距离必须是数字！")

    def remove_line(self):
        line = self.remove_line_entry.get().strip()
        station1 = self.remove_station1_entry.get().strip()
        station2 = self.remove_station2_entry.get().strip()
        if not line or not station1 or not station2:
            messagebox.showwarning("输入错误", "请完整输入线路名称、站点1和站点2！")
            return
        self.graph.remove_line(line, station1, station2)
        messagebox.showinfo("提示", "删除线路成功！")
        self.update_subway_data()
        if line in self.departure_schedule:
            del self.departure_schedule[line]
            self.save_subway_times()
        if line in self.circular_departure_schedule:
            del self.circular_departure_schedule[line]
            self.save_circular_times()
        global LINE_STATION_ORDERS
        if line in LINE_STATION_ORDERS:
            del LINE_STATION_ORDERS[line]
            try:
                with open(LINE_ORDERS_PATH, "w", encoding="utf-8") as f:
                    json.dump(LINE_STATION_ORDERS, f, ensure_ascii=False, indent=2)
            except Exception as e:
                messagebox.showerror("保存线路顺序错误", f"写入线路顺序数据时出错：{e}")


# 登录界面
class LoginWindow:
    def __init__(self, master):
        self.master = master
        self.master.title("登录")
        self.master.geometry("400x300")
        try:
            self.logo_img = tk.PhotoImage(file=LOGO_PATH)
            logo_label = tk.Label(self.master, image=self.logo_img)
            logo_label.pack(pady=10)
        except Exception as e:
            messagebox.showwarning("图片加载错误", f"加载logo图片失败：{e}")
        frame = ttk.Frame(self.master, padding="10")
        frame.pack(pady=10)
        ttk.Label(frame, text="员工编号:").grid(row=0, column=0, padx=5, pady=5)
        self.emp_entry = ttk.Entry(frame, width=25)
        self.emp_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(frame, text="密码:").grid(row=1, column=0, padx=5, pady=5)
        self.pwd_entry = ttk.Entry(frame, width=25, show="*")
        self.pwd_entry.grid(row=1, column=1, padx=5, pady=5)
        login_btn = ttk.Button(self.master, text="登录", command=self.check_login)
        login_btn.pack(pady=10)
        center_window(self.master)

    def check_login(self):
        emp_id = self.emp_entry.get().strip()
        pwd = self.pwd_entry.get().strip()
        # 简单验证，实际可扩展为数据库验证
        if emp_id == "2023213677" and pwd == "我爱bupt":
            self.master.destroy()
            main_app = tk.Tk()
            MetroSystemGUI(main_app)
            main_app.mainloop()
        else:
            messagebox.showerror("登录失败", "员工编号或密码错误！")


if __name__ == "__main__":
    # 先显示登录窗口，登录成功后再进入主界面
    login_root = tk.Tk()
    LoginWindow(login_root)
    login_root.mainloop()
