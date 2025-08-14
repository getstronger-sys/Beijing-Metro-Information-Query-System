import json
import heapq
from collections import deque, defaultdict
import time

class MetroSystem:
    def __init__(self, data_file):
        with open(data_file, 'r', encoding='utf-8') as file:
            self.graph = json.load(file)  # 加载处理后的地铁数据

        # 线路时速（单位：km/h）
        self.speeds = {
            "1号线": 37.5, "2号线": 40, "4号线": 45, "5号线": 40, "6号线": 50,
            "7号线": 40, "8号线": 40, "9号线": 40, "10号线": 40, "12号线": 40,
            "13号线": 37.5, "14号线": 37.5, "15号线": 40, "16号线": 40,
            "昌平线": 50, "房山线": 50, "亦庄线": 40, "机场线": 45, "八通线": 35
        }
        self.transfer_time = 5  # 换乘时间，单位：分钟
        self.stay_time = 1  # 每站停留时间，单位：分钟

    def add_line(self, station1, station2, distance, line_name):
        """添加线路"""
        if station1 not in self.graph:
            self.graph[station1] = {"neighbors": [], "is_transfer": False}
        if station2 not in self.graph:
            self.graph[station2] = {"neighbors": [], "is_transfer": False}
        self.graph[station1]["neighbors"].append({"name": station2, "distance": distance / 1000, "line": line_name})  # 将距离转换为千米
        self.graph[station2]["neighbors"].append({"name": station1, "distance": distance / 1000, "line": line_name})  # 将距离转换为千米
        # 更新换乘点信息
        if len({n["line"] for n in self.graph[station1]["neighbors"]}) > 1:
            self.graph[station1]["is_transfer"] = True
        if len({n["line"] for n in self.graph[station2]["neighbors"]}) > 1:
            self.graph[station2]["is_transfer"] = True

    def remove_line(self, station1, station2):
        """删除线路"""
        if station1 in self.graph:
            self.graph[station1]["neighbors"] = [
                n for n in self.graph[station1]["neighbors"] if n["name"] != station2
            ]
            # 更新换乘点信息
            if len({n["line"] for n in self.graph[station1]["neighbors"]}) <= 1:
                self.graph[station1]["is_transfer"] = False
        if station2 in self.graph:
            self.graph[station2]["neighbors"] = [
                n for n in self.graph[station2]["neighbors"] if n["name"] != station1
            ]
            # 更新换乘点信息
            if len({n["line"] for n in self.graph[station2]["neighbors"]}) <= 1:
                self.graph[station2]["is_transfer"] = False

    def shortest_time_path(self, start, end):
        """最短时间路径"""
        pq = [(0, start, [], None)]  # (累计时间, 当前站, 路径, 当前线路)
        visited = set()
        while pq:
            time_cost, station, path, current_line = heapq.heappop(pq)
            if station in visited:
                continue
            path = path + [station]
            if station == end:
                return path, time_cost
            visited.add(station)
            for neighbor in self.graph.get(station, {}).get("neighbors", []):
                neighbor_name = neighbor["name"]
                distance = neighbor["distance"] / 10
                line = neighbor["line"]
                speed = self.speeds.get(line, 40)  # 默认速度为40 km/h
                travel_time = (distance / speed)  # 计算行驶时间（单位：分钟）
                if line != current_line and current_line is not None:
                    travel_time += self.transfer_time  # 换乘时间
                heapq.heappush(pq, (time_cost + travel_time + self.stay_time, neighbor_name, path, line))
        return None, float("inf")

    def min_transfer_path(self, start, end):
        """最少换乘次数路径"""
        queue = deque([(start, [], None, 0)])  # (当前站, 路径, 当前线路, 换乘次数)
        visited = set()
        while queue:
            station, path, current_line, transfers = queue.popleft()
            if station in visited:
                continue
            path = path + [station]
            if station == end:
                return path, transfers
            visited.add(station)
            for neighbor in self.graph.get(station, {}).get("neighbors", []):
                neighbor_name = neighbor["name"]
                line = neighbor["line"]
                new_transfers = transfers if line == current_line else transfers + 1
                queue.append((neighbor_name, path, line, new_transfers))
        return None, float("inf")

    def query(self, start, end, strategy):
        """查询路线"""
        current_time = time.localtime()
        print(f"当前时间: {current_time.tm_hour}:{current_time.tm_min}")
        if strategy == "最短时间":
            path, cost = self.shortest_time_path(start, end)
        else:
            path, cost = self.min_transfer_path(start, end)
        if path:
            print(f"建议路线: {' -> '.join(path)}")
            print(f"总时间: {round(cost, 2)} 分钟" if strategy == "最短时间" else f"换乘次数: {cost}")
        else:
            print("未找到合适的路径")

# 初始化系统并加载数据
metro = MetroSystem('adjusted_subway_data.json')

# 交互示例
while True:
    print("\n===== 北京地铁线路查询系统 =====")
    print("1. 查询路线")
    print("2. 添加线路")
    print("3. 删除线路")
    print("4. 退出")
    choice = input("请选择操作: ")
    if choice == "1":
        start = input("请输入起点: ")
        end = input("请输入终点: ")
        strategy = input("选择策略（最短时间/最少换乘次数）: ")
        metro.query(start, end, strategy)
    elif choice == "2":
        station1 = input("请输入站点1: ")
        station2 = input("请输入站点2: ")
        distance = float(input("请输入距离（米）: "))  # 用户输入距离（米）
        line_name = input("请输入线路名称: ")
        metro.add_line(station1, station2, distance, line_name)
        print("线路添加成功！")
    elif choice == "3":
        station1 = input("请输入站点1: ")
        station2 = input("请输入站点2: ")
        metro.remove_line(station1, station2)
        print("线路删除成功！")
    elif choice == "4":
        break
    else:
        print("无效选择，请重新输入！")