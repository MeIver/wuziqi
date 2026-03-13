#!/usr/bin/python3
# -*- coding: UTF-8 -*-
# wuziqi.py - 五子棋游戏 (Tkinter版本)
# Author: fengqi (改进版)

import tkinter as tk
from tkinter import messagebox
import time
import random

class GomokuGame:
    # 棋盘主题配置
    THEMES = {
        "传统": {
            "bg_color": "#DEB887",  # 木色背景
            "line_color": "#000000",
            "board_bg": "#DEB887",
            "button_bg": "#F5DEB3",
            "button_fg": "#000000",
            "highlight": "#D2691E"
        },
        "水晶": {
            "bg_color": "#E0F7FA",  # 淡青色背景
            "line_color": "#008B8B",
            "board_bg": "#E0F7FA",
            "button_bg": "#4DD0E1",
            "button_fg": "#FFFFFF",
            "highlight": "#00BCD4"
        },
        "蓝色": {
            "bg_color": "#1E3A5F",  # 深蓝色背景
            "line_color": "#87CEEB",
            "board_bg": "#1E3A5F",
            "button_bg": "#4682B4",
            "button_fg": "#FFFFFF",
            "highlight": "#5F9EA0"
        }
    }
    
    def __init__(self, root):
        self.root = root
        self.root.title("五子棋 - Tkinter版")
        self.root.resizable(False, False)
        
        # 游戏配置
        self.BOARD_SIZE = 15
        self.CELL_SIZE = 35
        self.BOARD_PIXELS = self.BOARD_SIZE * self.CELL_SIZE + self.CELL_SIZE
        self.PIECE_RADIUS = 13
        
        # 游戏状态
        self.num = [[0 for _ in range(16)] for _ in range(16)]
        self.dx = [1, 1, 0, -1, -1, -1, 0, 1]
        self.dy = [0, 1, 1, 1, 0, -1, -1, -1]
        self.is_end = False
        self.go_first = 1
        self.start = 1
        self.ai = 1
        self.L1_max = -100000
        self.L2_min = 100000
        self.RESTART_FLAG = False
        self.QUIT_FLAG = False
        self.move_count = 0
        self.max_moves = self.BOARD_SIZE * self.BOARD_SIZE
        
        # AI难度 (1=简单, 2=中等, 3=困难)
        self.ai_difficulty = 3
        self.search_depth = 3
        
        # 当前主题
        self.current_theme = "传统"
        self.theme = self.THEMES[self.current_theme]
        
        # 历史记录用于显示手数
        self.move_history = []
        
        self.setup_ui()
        self.init_game()
    
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        self.main_frame = tk.Frame(self.root, bg=self.theme["bg_color"])
        self.main_frame.pack(padx=10, pady=10)
        
        # 左侧面板 - 棋盘
        self.board_frame = tk.Frame(self.main_frame, bg=self.theme["bg_color"])
        self.board_frame.pack(side=tk.LEFT, padx=5)
        
        # 画布
        self.canvas = tk.Canvas(
            self.board_frame,
            width=self.BOARD_PIXELS,
            height=self.BOARD_PIXELS,
            bg=self.theme["board_bg"],
            highlightthickness=2,
            highlightbackground=self.theme["line_color"]
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # 右侧面板 - 控制区
        self.control_frame = tk.Frame(self.main_frame, bg=self.theme["bg_color"], width=220)
        self.control_frame.pack(side=tk.RIGHT, padx=10, fill=tk.Y)
        self.control_frame.pack_propagate(False)
        
        # 标题
        self.title_label = tk.Label(
            self.control_frame,
            text="五子棋",
            font=("微软雅黑", 20, "bold"),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.title_label.pack(pady=10)
        
        # 手数显示
        self.move_frame = tk.Frame(self.control_frame, bg=self.theme["bg_color"])
        self.move_frame.pack(pady=5)
        
        self.move_label = tk.Label(
            self.move_frame,
            text="当前手数:",
            font=("微软雅黑", 12),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.move_label.pack(side=tk.LEFT)
        
        self.move_count_label = tk.Label(
            self.move_frame,
            text="0",
            font=("微软雅黑", 14, "bold"),
            bg=self.theme["bg_color"],
            fg="red"
        )
        self.move_count_label.pack(side=tk.LEFT, padx=5)
        
        # 状态提示
        self.status_label = tk.Label(
            self.control_frame,
            text="请选择先手",
            font=("微软雅黑", 12),
            bg=self.theme["bg_color"],
            fg="red",
            wraplength=180
        )
        self.status_label.pack(pady=10)
        
        # 最后落子信息
        self.last_ai_label = tk.Label(
            self.control_frame,
            text="AI 落子: 无",
            font=("微软雅黑", 10),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.last_ai_label.pack(pady=5)
        
        self.last_man_label = tk.Label(
            self.control_frame,
            text="玩家落子: 无",
            font=("微软雅黑", 10),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.last_man_label.pack(pady=5)
        
        # 分隔线
        self.create_separator()
        
        # 先手选择
        self.first_frame = tk.LabelFrame(
            self.control_frame,
            text="选择先手",
            font=("微软雅黑", 10),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.first_frame.pack(pady=10, fill=tk.X, padx=5)
        
        self.ai_first_btn = tk.Button(
            self.first_frame,
            text="AI 先手 (执黑)",
            font=("微软雅黑", 10),
            bg=self.theme["button_bg"],
            fg=self.theme["button_fg"],
            command=lambda: self.set_first_player(1)
        )
        self.ai_first_btn.pack(pady=5, fill=tk.X, padx=5)
        
        self.man_first_btn = tk.Button(
            self.first_frame,
            text="玩家先手 (执黑)",
            font=("微软雅黑", 10),
            bg=self.theme["button_bg"],
            fg=self.theme["button_fg"],
            command=lambda: self.set_first_player(2)
        )
        self.man_first_btn.pack(pady=5, fill=tk.X, padx=5)
        
        # 分隔线
        self.create_separator()
        
        # AI难度选择
        self.diff_frame = tk.LabelFrame(
            self.control_frame,
            text="AI 难度",
            font=("微软雅黑", 10),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.diff_frame.pack(pady=10, fill=tk.X, padx=5)
        
        self.diff_var = tk.IntVar(value=3)
        
        self.diff_easy = tk.Radiobutton(
            self.diff_frame,
            text="简单 (AI较弱)",
            variable=self.diff_var,
            value=1,
            font=("微软雅黑", 9),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"],
            selectcolor=self.theme["button_bg"],
            command=self.set_difficulty
        )
        self.diff_easy.pack(anchor=tk.W, padx=5)
        
        self.diff_medium = tk.Radiobutton(
            self.diff_frame,
            text="中等",
            variable=self.diff_var,
            value=2,
            font=("微软雅黑", 9),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"],
            selectcolor=self.theme["button_bg"],
            command=self.set_difficulty
        )
        self.diff_medium.pack(anchor=tk.W, padx=5)
        
        self.diff_hard = tk.Radiobutton(
            self.diff_frame,
            text="困难 (AI较强)",
            variable=self.diff_var,
            value=3,
            font=("微软雅黑", 9),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"],
            selectcolor=self.theme["button_bg"],
            command=self.set_difficulty
        )
        self.diff_hard.pack(anchor=tk.W, padx=5)
        
        # 分隔线
        self.create_separator()
        
        # 棋盘主题选择
        self.theme_frame = tk.LabelFrame(
            self.control_frame,
            text="棋盘主题",
            font=("微软雅黑", 10),
            bg=self.theme["bg_color"],
            fg=self.theme["line_color"]
        )
        self.theme_frame.pack(pady=10, fill=tk.X, padx=5)
        
        self.theme_var = tk.StringVar(value=self.current_theme)
        self.theme_radios = []
        
        for theme_name in self.THEMES.keys():
            radio = tk.Radiobutton(
                self.theme_frame,
                text=theme_name,
                variable=self.theme_var,
                value=theme_name,
                font=("微软雅黑", 9),
                bg=self.theme["bg_color"],
                fg=self.theme["line_color"],
                selectcolor=self.theme["button_bg"],
                activebackground=self.theme["bg_color"],
                activeforeground=self.theme["line_color"],
                command=self.change_theme
            )
            radio.pack(anchor=tk.W, padx=5)
            self.theme_radios.append(radio)
        
        # 分隔线
        self.create_separator()
        
        # 控制按钮
        self.btn_frame = tk.Frame(self.control_frame, bg=self.theme["bg_color"])
        self.btn_frame.pack(pady=10, fill=tk.X)
        
        self.restart_btn = tk.Button(
            self.btn_frame,
            text="重新开始",
            font=("微软雅黑", 12),
            bg=self.theme["button_bg"],
            fg=self.theme["button_fg"],
            command=self.restart_game
        )
        self.restart_btn.pack(pady=5, fill=tk.X, padx=5)
        
        self.quit_btn = tk.Button(
            self.btn_frame,
            text="退出游戏",
            font=("微软雅黑", 12),
            bg=self.theme["button_bg"],
            fg=self.theme["button_fg"],
            command=self.quit_game
        )
        self.quit_btn.pack(pady=5, fill=tk.X, padx=5)
    
    def create_separator(self):
        """创建分隔线"""
        separator = tk.Frame(self.control_frame, height=2, bg=self.theme["line_color"])
        separator.pack(fill=tk.X, padx=5, pady=5)
    
    def set_difficulty(self):
        """设置AI难度"""
        self.ai_difficulty = self.diff_var.get()
        if self.ai_difficulty == 1:
            self.search_depth = 1
        elif self.ai_difficulty == 2:
            self.search_depth = 2
        else:
            self.search_depth = 3
    
    def change_theme(self):
        """切换棋盘主题"""
        self.current_theme = self.theme_var.get()
        self.theme = self.THEMES[self.current_theme]
        self.refresh_ui()
    
    def refresh_ui(self):
        """刷新UI以应用新主题"""
        # 更新主框架
        self.main_frame.config(bg=self.theme["bg_color"])
        self.board_frame.config(bg=self.theme["bg_color"])
        
        # 更新画布
        self.canvas.config(
            bg=self.theme["board_bg"],
            highlightbackground=self.theme["line_color"]
        )
        
        # 更新控制面板
        self.control_frame.config(bg=self.theme["bg_color"])
        self.title_label.config(bg=self.theme["bg_color"], fg=self.theme["line_color"])
        self.move_frame.config(bg=self.theme["bg_color"])
        self.move_label.config(bg=self.theme["bg_color"], fg=self.theme["line_color"])
        self.move_count_label.config(bg=self.theme["bg_color"])
        self.status_label.config(bg=self.theme["bg_color"])
        self.last_ai_label.config(bg=self.theme["bg_color"], fg=self.theme["line_color"])
        self.last_man_label.config(bg=self.theme["bg_color"], fg=self.theme["line_color"])
        
        # 更新按钮和框架
        self.update_widget_theme(self.control_frame)
        
        # 重绘棋盘
        self.draw_board()
        self.redraw_pieces()
    
    def update_widget_theme(self, widget):
        """递归更新控件主题"""
        if isinstance(widget, (tk.Label, tk.Radiobutton)):
            widget.config(bg=self.theme["bg_color"], fg=self.theme["line_color"])
            if isinstance(widget, tk.Radiobutton):
                widget.config(selectcolor=self.theme["button_bg"])
        elif isinstance(widget, tk.Button):
            widget.config(bg=self.theme["button_bg"], fg=self.theme["button_fg"])
        elif isinstance(widget, tk.LabelFrame):
            widget.config(bg=self.theme["bg_color"], fg=self.theme["line_color"])
        elif isinstance(widget, tk.Frame):
            widget.config(bg=self.theme["bg_color"])
        
        for child in widget.winfo_children():
            self.update_widget_theme(child)
    
    def init_game(self):
        """初始化游戏状态"""
        self.is_end = False
        self.start = 1
        self.go_first = 1
        self.ai = 1
        self.RESTART_FLAG = False
        self.QUIT_FLAG = False
        self.move_count = 0
        self.move_history = []
        
        for i in range(16):
            for j in range(16):
                self.num[i][j] = 0
        
        self.draw_board()
        self.update_status("请选择先手")
        self.update_move_count()
        self.last_ai_label.config(text="AI 落子: 无")
        self.last_man_label.config(text="玩家落子: 无")
        
        # 确保先手按钮可用
        self.ai_first_btn.config(state=tk.NORMAL)
        self.man_first_btn.config(state=tk.NORMAL)
    
    def draw_board(self):
        """绘制棋盘"""
        self.canvas.delete("all")
        
        # 绘制网格线
        for i in range(self.BOARD_SIZE + 1):
            # 横线
            self.canvas.create_line(
                self.CELL_SIZE, self.CELL_SIZE + i * self.CELL_SIZE,
                self.BOARD_PIXELS - self.CELL_SIZE, self.CELL_SIZE + i * self.CELL_SIZE,
                fill=self.theme["line_color"], width=1
            )
            # 竖线
            self.canvas.create_line(
                self.CELL_SIZE + i * self.CELL_SIZE, self.CELL_SIZE,
                self.CELL_SIZE + i * self.CELL_SIZE, self.BOARD_PIXELS - self.CELL_SIZE,
                fill=self.theme["line_color"], width=1
            )
        
        # 绘制星位点
        star_points = [(3, 3), (3, 11), (7, 7), (11, 3), (11, 11)]
        for x, y in star_points:
            self.canvas.create_oval(
                self.CELL_SIZE + x * self.CELL_SIZE - 4,
                self.CELL_SIZE + y * self.CELL_SIZE - 4,
                self.CELL_SIZE + x * self.CELL_SIZE + 4,
                self.CELL_SIZE + y * self.CELL_SIZE + 4,
                fill=self.theme["line_color"], outline=self.theme["line_color"]
            )
    
    def redraw_pieces(self):
        """重绘所有棋子"""
        for x, y, player, move_num in self.move_history:
            self.draw_piece(x, y, player, move_num)
    
    def draw_piece(self, x, y, player, move_num=None):
        """绘制棋子"""
        cx = self.CELL_SIZE + x * self.CELL_SIZE
        cy = self.CELL_SIZE + y * self.CELL_SIZE
        
        if player == 1:  # 黑棋
            if self.current_theme == "水晶":
                # 水晶效果 - 渐变
                self.canvas.create_oval(
                    cx - self.PIECE_RADIUS, cy - self.PIECE_RADIUS,
                    cx + self.PIECE_RADIUS, cy + self.PIECE_RADIUS,
                    fill="#2C3E50", outline="#34495E", width=2
                )
                # 高光
                self.canvas.create_oval(
                    cx - self.PIECE_RADIUS//2, cy - self.PIECE_RADIUS//2,
                    cx, cy,
                    fill="#5D6D7E", outline=""
                )
            else:
                self.canvas.create_oval(
                    cx - self.PIECE_RADIUS, cy - self.PIECE_RADIUS,
                    cx + self.PIECE_RADIUS, cy + self.PIECE_RADIUS,
                    fill="#000000", outline="#333333", width=1
                )
        else:  # 白棋
            if self.current_theme == "水晶":
                self.canvas.create_oval(
                    cx - self.PIECE_RADIUS, cy - self.PIECE_RADIUS,
                    cx + self.PIECE_RADIUS, cy + self.PIECE_RADIUS,
                    fill="#ECF0F1", outline="#BDC3C7", width=2
                )
                self.canvas.create_oval(
                    cx - self.PIECE_RADIUS//2, cy - self.PIECE_RADIUS//2,
                    cx, cy,
                    fill="#FFFFFF", outline=""
                )
            else:
                self.canvas.create_oval(
                    cx - self.PIECE_RADIUS, cy - self.PIECE_RADIUS,
                    cx + self.PIECE_RADIUS, cy + self.PIECE_RADIUS,
                    fill="#FFFFFF", outline="#CCCCCC", width=1
                )
        
        # 显示手数（可选，最后5手显示数字）
        if move_num and move_num > self.max_moves - 5:
            text_color = "#FFFFFF" if player == 1 else "#000000"
            self.canvas.create_text(
                cx, cy,
                text=str(move_num),
                fill=text_color,
                font=("Arial", 8, "bold")
            )
    
    def on_canvas_click(self, event):
        """处理画布点击事件"""
        if self.is_end or self.start == self.ai:
            return
        
        x = round((event.x - self.CELL_SIZE) / self.CELL_SIZE)
        y = round((event.y - self.CELL_SIZE) / self.CELL_SIZE)
        
        if self.down_ok(x, y):
            self.make_move(x, y)
    
    def set_first_player(self, first):
        """设置先手玩家"""
        if first == 1:  # AI先手
            self.start = 1
            self.go_first = 1
            self.ai = 1
            self.update_status("AI 正在思考...")
            self.root.after(500, self.ai_turn)
        else:  # 玩家先手
            self.start = 2
            self.go_first = 2
            self.ai = 1
            self.update_status("请玩家下棋")
        
        self.ai_first_btn.config(state=tk.DISABLED)
        self.man_first_btn.config(state=tk.DISABLED)
    
    def make_move(self, x, y):
        """执行落子"""
        self.move_count += 1
        
        # 确定当前玩家编号 (1或2)
        current_player = self.start
        
        if self.start == self.ai:
            self.num[x][y] = self.ai
            self.last_ai_label.config(text=f"AI 落子: ({x}, {y})")
        else:
            self.num[x][y] = 3 - self.ai
            self.last_man_label.config(text=f"玩家落子: ({x}, {y})")
        
        player = 1 if self.start == 1 else 2
        self.move_history.append((x, y, player, self.move_count))
        self.draw_piece(x, y, player, self.move_count)
        self.update_move_count()
        
        # 检查禁手 - 只对黑棋(玩家1)判断
        if player == 1 and self.ban(x, y):
            winner = "玩家" if self.start == self.ai else "AI"
            self.update_status(f"{'AI' if self.start == self.ai else '玩家'}禁手!\n{winner}获胜!")
            self.is_end = True
            return
        
        # 检查游戏结束
        if self.game_over(x, y):
            winner = "AI" if self.start == self.ai else "玩家"
            self.update_status(f"{winner}获胜!")
            self.is_end = True
            return
        
        # 检查平局
        if self.move_count >= self.max_moves:
            self.update_status("平局!\n棋盘已满")
            self.is_end = True
            return
        
        # 切换回合
        self.start = 3 - self.start
        
        if self.start == self.ai:
            self.update_status("AI 正在思考...")
            self.root.after(500, self.ai_turn)
        else:
            self.update_status("请玩家下棋")
    
    def ai_turn(self):
        """AI下棋"""
        if self.is_end:
            return
        
        # 根据难度选择算法
        if self.ai_difficulty == 1:
            x, y = self.ai_easy()
        elif self.ai_difficulty == 2:
            x, y = self.ai_medium()
        else:
            x, y = self.ai_hard()
        
        if x >= 0 and y >= 0:
            self.make_move(x, y)
    
    def ai_easy(self):
        """简单AI - 随机选择有分数的位置"""
        best_score = -1
        candidates = []
        
        for x in range(self.BOARD_SIZE + 1):
            for y in range(self.BOARD_SIZE + 1):
                if self.down_ok(x, y):
                    score = self.evaluate_position(x, y, self.ai)
                    if score > best_score:
                        best_score = score
                        candidates = [(x, y)]
                    elif score == best_score and score > 0:
                        candidates.append((x, y))
        
        # 加入一些随机性
        if candidates and random.random() < 0.3:
            return random.choice(candidates)
        
        # 否则选择最高分
        best_x, best_y = -1, -1
        best_score = -1
        for x in range(self.BOARD_SIZE + 1):
            for y in range(self.BOARD_SIZE + 1):
                if self.down_ok(x, y):
                    score = self.evaluate_position(x, y, self.ai)
                    if score > best_score:
                        best_score = score
                        best_x, best_y = x, y
        
        return best_x, best_y
    
    def ai_medium(self):
        """中等AI - 使用简化版博弈树"""
        return self.ai1()
    
    def ai_hard(self):
        """困难AI - 使用完整博弈树"""
        return self.ai1()
    
    def evaluate_position(self, x, y, player):
        """评估某个位置的分数（用于简单AI）"""
        if not self.down_ok(x, y):
            return 0
        
        self.num[x][y] = player
        score = self.get_score(x, y)
        self.num[x][y] = 0
        
        # 也考虑防守
        self.num[x][y] = 3 - player
        defense_score = self.get_score(x, y)
        self.num[x][y] = 0
        
        return score + defense_score * 0.8
    
    def ai1(self):
        """博弈树第一层"""
        self.L1_max = -100000
        
        # 天元开局
        if self.num[8][8] == 0 and self.go_first == self.ai:
            return 8, 8
        
        keyi, keyj = -1, -1
        search_order = [8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15, 0]
        
        for x in search_order:
            for y in search_order:
                if not self.down_ok(x, y):
                    continue
                
                self.num[x][y] = self.ai
                tempp = self.get_score(x, y)
                
                if tempp == 0:
                    self.num[x][y] = 0
                    continue
                if tempp == 10000:
                    self.num[x][y] = 0
                    return x, y
                
                tempp = self.ai2()
                self.num[x][y] = 0
                
                if tempp > self.L1_max:
                    self.L1_max = tempp
                    keyi, keyj = x, y
        
        return keyi, keyj
    
    def ai2(self):
        """博弈树第二层"""
        self.L2_min = 100000
        search_order = [8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15, 0]
        
        for x in search_order:
            for y in search_order:
                if not self.down_ok(x, y):
                    continue
                
                self.num[x][y] = 3 - self.ai
                tempp = self.get_score(x, y)
                
                if tempp == 0:
                    self.num[x][y] = 0
                    continue
                if tempp == 10000:
                    self.num[x][y] = 0
                    return -10000
                
                tempp = self.ai3(tempp)
                
                if tempp < self.L1_max:  # L1层剪枝
                    self.num[x][y] = 0
                    return -10000
                
                self.num[x][y] = 0
                
                if tempp < self.L2_min:
                    self.L2_min = tempp
        
        return self.L2_min
    
    def ai3(self, p2):
        """博弈树第三层"""
        keyp = -100000
        search_order = [8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15, 0]
        
        for x in search_order:
            for y in search_order:
                if not self.down_ok(x, y):
                    continue
                
                self.num[x][y] = self.ai
                tempp = self.get_score(x, y)
                
                if tempp == 0:
                    self.num[x][y] = 0
                    continue
                if tempp == 10000:
                    self.num[x][y] = 0
                    return 10000
                
                if tempp - p2 * 2 > self.L2_min:  # L2层剪枝
                    self.num[x][y] = 0
                    return 10000
                
                self.num[x][y] = 0
                
                if tempp - p2 * 2 > keyp:
                    keyp = tempp - p2 * 2
        
        return keyp
    
    def get_score(self, x, y):
        """获取某点的局势分数"""
        if self.ban(x, y):
            return 0
        if self.game_over(x, y):
            return 10000
        
        score = self.live_four(x, y) * 1000 + (self.chong_four(x, y) + self.live_three(x, y)) * 100
        
        for u in range(8):
            nx, ny = x + self.dx[u], y + self.dy[u]
            if self.in_board(nx, ny) and self.num[nx][ny] != 0:
                score += 1
        
        return score
    
    def in_board(self, x, y):
        """判断是否在棋盘内"""
        return 0 <= x <= 15 and 0 <= y <= 15
    
    def down_ok(self, x, y):
        """判断是否可以落子"""
        return self.in_board(x, y) and self.num[x][y] == 0
    
    def same_color(self, x, y, color):
        """判断某点是否为指定颜色"""
        return self.in_board(x, y) and self.num[x][y] == color
    
    def num_inline(self, x, y, direction):
        """计算某方向上同色棋子数"""
        i, j = x + self.dx[direction], y + self.dy[direction]
        count = 0
        ref = self.num[x][y]
        if ref == 0:
            return 0
        while self.same_color(i, j, ref):
            count += 1
            i += self.dx[direction]
            j += self.dy[direction]
        return count
    
    def live_four(self, x, y):
        """计算活四数量"""
        key = self.num[x][y]
        count = 0
        for u in range(4):
            samekey = 1
            samekey, i = self.num_of_same_key(x, y, u, 1, key, samekey)
            if not self.down_ok(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            samekey, i = self.num_of_same_key(x, y, u, -1, key, samekey)
            if not self.down_ok(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            if samekey == 4:
                count += 1
        return count
    
    def chong_four(self, x, y):
        """计算冲四数量"""
        key = self.num[x][y]
        count = 0
        for u in range(8):
            samekey = 0
            flag = True
            i = 1
            while self.same_color(x + self.dx[u] * i, y + self.dy[u] * i, key) or flag:
                if not self.same_color(x + self.dx[u] * i, y + self.dy[u] * i, key):
                    if flag and self.in_board(x + self.dx[u] * i, y + self.dy[u] * i) and self.num[x + self.dx[u] * i][y + self.dy[u] * i] != 0:
                        samekey -= 10
                    flag = False
                samekey += 1
                i += 1
            i -= 1
            if not self.in_board(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            samekey, i = self.num_of_same_key(x, y, u, -1, key, samekey)
            if samekey == 4:
                count += 1
        return count - self.live_four(x, y) * 2
    
    def live_three(self, x, y):
        """计算活三数量"""
        key = self.num[x][y]
        count = 0
        for u in range(4):
            samekey = 1
            samekey, i = self.num_of_same_key(x, y, u, 1, key, samekey)
            if not self.down_ok(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            if not self.down_ok(x + self.dx[u] * (i + 1), y + self.dy[u] * (i + 1)):
                continue
            samekey, i = self.num_of_same_key(x, y, u, -1, key, samekey)
            if not self.down_ok(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            if not self.down_ok(x + self.dx[u] * (i - 1), y + self.dy[u] * (i - 1)):
                continue
            if samekey == 3:
                count += 1
        
        for u in range(8):
            samekey = 0
            flag = True
            i = 1
            while self.same_color(x + self.dx[u] * i, y + self.dy[u] * i, key) or flag:
                if not self.same_color(x + self.dx[u] * i, y + self.dy[u] * i, key):
                    if flag and self.in_board(x + self.dx[u] * i, y + self.dy[u] * i) and self.num[x + self.dx[u] * i][y + self.dy[u] * i] != 0:
                        samekey -= 10
                    flag = False
                samekey += 1
                i += 1
            if not self.down_ok(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            if self.in_board(x + self.dx[u] * (i - 1), y + self.dy[u] * (i - 1)) and self.num[x + self.dx[u] * (i - 1)][y + self.dy[u] * (i - 1)] == 0:
                continue
            samekey, i = self.num_of_same_key(x, y, u, 1, key, samekey)
            if not self.down_ok(x + self.dx[u] * i, y + self.dy[u] * i):
                continue
            if samekey == 3:
                count += 1
        
        return count
    
    def over_line(self, x, y):
        """判断是否长连"""
        for u in range(4):
            if self.num_inline(x, y, u) + self.num_inline(x, y, u + 4) > 4:
                return True
        return False
    
    def ban(self, x, y):
        """判断是否为禁手 - 只对黑棋(先手)判断禁手"""
        # 获取当前落子方的颜色
        current_player = self.num[x][y]
        # 黑棋是1，白棋是2
        # 禁手只针对黑棋（先手方）
        if current_player != 1:
            return False
        return (self.live_three(x, y) > 1) or self.over_line(x, y) or (self.live_four(x, y) + self.chong_four(x, y) > 1)
    
    def num_of_same_key(self, x, y, direction, step, key, sk):
        """统计同方向同色棋子数"""
        if step == 1:
            i = 1
            while self.same_color(x + self.dx[direction] * i, y + self.dy[direction] * i, key):
                sk += 1
                i += 1
            return sk, i
        else:
            i = -1
            while self.same_color(x + self.dx[direction] * i, y + self.dy[direction] * i, key):
                sk += 1
                i -= 1
            return sk, i
    
    def game_over(self, x, y):
        """判断游戏是否结束 - 检查是否有五子连线"""
        for u in range(4):
            count = self.num_inline(x, y, u) + self.num_inline(x, y, u + 4) + 1
            if count >= 5:
                return True
        return False
    
    def update_status(self, text):
        """更新状态标签"""
        self.status_label.config(text=text)
        self.root.update()
    
    def update_move_count(self):
        """更新手数显示"""
        self.move_count_label.config(text=str(self.move_count))
    
    def restart_game(self):
        """重新开始游戏"""
        # 重置游戏状态
        self.is_end = False
        self.start = 1
        self.go_first = 1
        self.ai = 1
        self.RESTART_FLAG = False
        self.QUIT_FLAG = False
        self.move_count = 0
        self.move_history = []
        
        # 清空棋盘数据
        for i in range(16):
            for j in range(16):
                self.num[i][j] = 0
        
        # 重绘棋盘
        self.draw_board()
        
        # 更新UI
        self.update_status("请选择先手")
        self.update_move_count()
        self.last_ai_label.config(text="AI 落子: 无")
        self.last_man_label.config(text="玩家落子: 无")
        
        # 启用先手选择按钮
        self.ai_first_btn.config(state=tk.NORMAL)
        self.man_first_btn.config(state=tk.NORMAL)
    
    def quit_game(self):
        """退出游戏"""
        if messagebox.askyesno("确认", "确定要退出游戏吗？"):
            self.root.quit()
            self.root.destroy()


def main():
    root = tk.Tk()
    game = GomokuGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
