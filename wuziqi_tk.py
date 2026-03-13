#!/usr/bin/python3
# -*- coding: UTF-8 -*-
import tkinter as tk
from tkinter import messagebox, ttk
import math

BOARD_SIZE = 15
CELL_SIZE = 35
MARGIN = 30
INFO_WIDTH = 200

class WuziqiGame:
    def __init__(self, root):
        self.root = root
        self.root.title("五子棋 - Tkinter版")
        self.root.resizable(False, False)
        
        self.board_theme = "traditional"
        self.themes = {
            "traditional": {
                "name": "传统棋盘",
                "bg": "#DEB887",
                "line": "#8B4513",
                "black": "#000000",
                "white": "#FFFFFF",
                "highlight": "#FF6347"
            },
            "crystal": {
                "name": "水晶棋盘",
                "bg": "#E0FFFF",
                "line": "#4682B4",
                "black": "#2F4F4F",
                "white": "#F0FFFF",
                "highlight": "#FFD700"
            },
            "blue": {
                "name": "蓝色棋盘",
                "bg": "#4169E1",
                "line": "#FFFFFF",
                "black": "#000000",
                "white": "#F5F5F5",
                "highlight": "#FF4500"
            }
        }
        
        self.ai_strength = 1.0
        self.strength_levels = {
            0.5: "简单",
            1.0: "普通",
            1.5: "困难",
            2.0: "大师"
        }
        
        self.num = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.dx = [1, 1, 0, -1, -1, -1, 0, 1]
        self.dy = [0, 1, 1, 1, 0, -1, -1, -1]
        
        self.is_end = False
        self.go_first = 1
        self.start = 1
        self.ai = 1
        self.move_count = 0
        self.move_history = []
        
        self.L1_max = -100000
        self.L2_min = 100000
        
        self.pieces = []
        self.last_move = None
        self.last_move_marker = None
        
        self.setup_ui()
        self.draw_board()
        
    def setup_ui(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(side=tk.LEFT)
        
        canvas_size = CELL_SIZE * (BOARD_SIZE - 1) + MARGIN * 2
        self.canvas = tk.Canvas(
            self.main_frame, 
            width=canvas_size, 
            height=canvas_size,
            bg=self.themes[self.board_theme]["bg"],
            highlightthickness=0
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)
        
        self.info_frame = tk.Frame(self.root, width=INFO_WIDTH, bg="#F5F5F5")
        self.info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        self.info_frame.pack_propagate(False)
        
        title_label = tk.Label(
            self.info_frame, 
            text="五子棋", 
            font=("微软雅黑", 18, "bold"),
            bg="#F5F5F5",
            fg="#333333"
        )
        title_label.pack(pady=15)
        
        self.move_count_label = tk.Label(
            self.info_frame,
            text="当前手数: 0",
            font=("微软雅黑", 12),
            bg="#F5F5F5",
            fg="#666666"
        )
        self.move_count_label.pack(pady=5)
        
        self.turn_label = tk.Label(
            self.info_frame,
            text="请选择先手",
            font=("微软雅黑", 11),
            bg="#F5F5F5",
            fg="#CC0000"
        )
        self.turn_label.pack(pady=5)
        
        separator1 = ttk.Separator(self.info_frame, orient='horizontal')
        separator1.pack(fill='x', padx=10, pady=10)
        
        theme_label = tk.Label(
            self.info_frame,
            text="棋盘样式",
            font=("微软雅黑", 10),
            bg="#F5F5F5"
        )
        theme_label.pack(pady=5)
        
        self.theme_var = tk.StringVar(value="traditional")
        for key, theme in self.themes.items():
            rb = tk.Radiobutton(
                self.info_frame,
                text=theme["name"],
                variable=self.theme_var,
                value=key,
                command=self.change_theme,
                bg="#F5F5F5",
                font=("微软雅黑", 9)
            )
            rb.pack(anchor='w', padx=20)
        
        separator2 = ttk.Separator(self.info_frame, orient='horizontal')
        separator2.pack(fill='x', padx=10, pady=10)
        
        strength_label = tk.Label(
            self.info_frame,
            text="AI难度",
            font=("微软雅黑", 10),
            bg="#F5F5F5"
        )
        strength_label.pack(pady=5)
        
        self.strength_var = tk.DoubleVar(value=1.0)
        strength_scale = tk.Scale(
            self.info_frame,
            from_=0.5,
            to=2.0,
            resolution=0.5,
            orient=tk.HORIZONTAL,
            variable=self.strength_var,
            command=self.change_strength,
            bg="#F5F5F5",
            length=150,
            showvalue=False
        )
        strength_scale.pack(pady=5)
        
        self.strength_label = tk.Label(
            self.info_frame,
            text="普通",
            font=("微软雅黑", 9),
            bg="#F5F5F5",
            fg="#666666"
        )
        self.strength_label.pack()
        
        separator3 = ttk.Separator(self.info_frame, orient='horizontal')
        separator3.pack(fill='x', padx=10, pady=10)
        
        btn_frame = tk.Frame(self.info_frame, bg="#F5F5F5")
        btn_frame.pack(pady=10)
        
        self.ai_first_btn = tk.Button(
            btn_frame,
            text="AI先手",
            font=("微软雅黑", 10),
            width=8,
            command=lambda: self.set_first(1)
        )
        self.ai_first_btn.pack(pady=5)
        
        self.man_first_btn = tk.Button(
            btn_frame,
            text="我先手",
            font=("微软雅黑", 10),
            width=8,
            command=lambda: self.set_first(2)
        )
        self.man_first_btn.pack(pady=5)
        
        self.restart_btn = tk.Button(
            btn_frame,
            text="重新开始",
            font=("微软雅黑", 10),
            width=8,
            command=self.restart_game
        )
        self.restart_btn.pack(pady=5)
        
        separator4 = ttk.Separator(self.info_frame, orient='horizontal')
        separator4.pack(fill='x', padx=10, pady=10)
        
        self.last_ai_label = tk.Label(
            self.info_frame,
            text="AI落子: --",
            font=("微软雅黑", 9),
            bg="#F5F5F5",
            fg="#333333"
        )
        self.last_ai_label.pack(pady=3)
        
        self.last_man_label = tk.Label(
            self.info_frame,
            text="玩家落子: --",
            font=("微软雅黑", 9),
            bg="#F5F5F5",
            fg="#333333"
        )
        self.last_man_label.pack(pady=3)
        
    def draw_board(self):
        self.canvas.delete("all")
        theme = self.themes[self.board_theme]
        self.canvas.configure(bg=theme["bg"])
        
        for i in range(BOARD_SIZE):
            x = MARGIN + i * CELL_SIZE
            y = MARGIN + i * CELL_SIZE
            self.canvas.create_line(
                MARGIN, y, 
                MARGIN + (BOARD_SIZE - 1) * CELL_SIZE, y,
                fill=theme["line"],
                width=1
            )
            self.canvas.create_line(
                x, MARGIN,
                x, MARGIN + (BOARD_SIZE - 1) * CELL_SIZE,
                fill=theme["line"],
                width=1
            )
        
        star_points = [(3, 3), (3, 11), (11, 3), (11, 11), (7, 7)]
        for px, py in star_points:
            x = MARGIN + px * CELL_SIZE
            y = MARGIN + py * CELL_SIZE
            self.canvas.create_oval(
                x - 4, y - 4, x + 4, y + 4,
                fill=theme["line"],
                outline=theme["line"]
            )
        
        for i in range(BOARD_SIZE):
            x = MARGIN + i * CELL_SIZE
            y = MARGIN - 15
            self.canvas.create_text(
                x, y,
                text=chr(ord('A') + i),
                fill=theme["line"],
                font=("微软雅黑", 9)
            )
            y = MARGIN + i * CELL_SIZE
            x = MARGIN - 15
            self.canvas.create_text(
                x, y,
                text=str(BOARD_SIZE - i),
                fill=theme["line"],
                font=("微软雅黑", 9)
            )
        
        self.redraw_pieces()
        
    def redraw_pieces(self):
        theme = self.themes[self.board_theme]
        for piece in self.pieces:
            x, y, color = piece
            cx = MARGIN + x * CELL_SIZE
            cy = MARGIN + y * CELL_SIZE
            radius = 14
            
            if color == 1:
                fill_color = theme["black"]
                outline_color = "#333333"
            else:
                fill_color = theme["white"]
                outline_color = "#CCCCCC"
            
            self.canvas.create_oval(
                cx - radius, cy - radius,
                cx + radius, cy + radius,
                fill=fill_color,
                outline=outline_color,
                width=2
            )
        
        if self.last_move:
            x, y = self.last_move
            cx = MARGIN + x * CELL_SIZE
            cy = MARGIN + y * CELL_SIZE
            self.canvas.create_oval(
                cx - 5, cy - 5,
                cx + 5, cy + 5,
                fill=theme["highlight"],
                outline=theme["highlight"]
            )
            
    def change_theme(self):
        self.board_theme = self.theme_var.get()
        self.draw_board()
        
    def change_strength(self, value):
        self.ai_strength = float(value)
        self.strength_label.config(text=self.strength_levels.get(self.ai_strength, "普通"))
        
    def set_first(self, who):
        if not self.is_end and self.move_count > 0:
            return
            
        self.go_first = who
        self.start = who
        self.ai = 1
        
        if who == 1:
            self.turn_label.config(text="AI执黑, AI下棋...")
            self.ai_first_btn.config(state=tk.DISABLED)
            self.man_first_btn.config(state=tk.DISABLED)
            self.root.after(300, self.ai_move)
        else:
            self.turn_label.config(text="玩家执黑, 请下棋...")
            self.ai_first_btn.config(state=tk.DISABLED)
            self.man_first_btn.config(state=tk.DISABLED)
            
    def on_click(self, event):
        if self.is_end:
            return
            
        if self.start == self.ai:
            return
            
        x = round((event.x - MARGIN) / CELL_SIZE)
        y = round((event.y - MARGIN) / CELL_SIZE)
        
        if self.is_valid_move(x, y):
            self.make_move(x, y, 3 - self.ai)
            self.last_man_label.config(text=f"玩家落子: ({x}, {y})")
            
            if not self.is_end:
                self.turn_label.config(text="AI下棋...")
                self.root.after(300, self.ai_move)
                
    def is_valid_move(self, x, y):
        return 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE and self.num[x][y] == 0
        
    def make_move(self, x, y, player):
        self.num[x][y] = player
        self.move_count += 1
        self.move_history.append((x, y, player))
        self.pieces.append((x, y, player))
        self.last_move = (x, y)
        
        self.move_count_label.config(text=f"当前手数: {self.move_count}")
        self.draw_board()
        
        if self.is_ban(x, y, player):
            self.is_end = True
            if player == self.ai:
                self.turn_label.config(text="AI禁手! 玩家赢!")
            else:
                self.turn_label.config(text="玩家禁手! AI赢!")
            messagebox.showinfo("游戏结束", self.turn_label.cget("text"))
            return
            
        if self.check_win(x, y, player):
            self.is_end = True
            if player == self.ai:
                self.turn_label.config(text="AI赢!")
            else:
                self.turn_label.config(text="玩家赢!")
            messagebox.showinfo("游戏结束", self.turn_label.cget("text"))
            return
            
    def check_win(self, x, y, player):
        for u in range(4):
            count = 1
            for i in range(1, 5):
                nx, ny = x + self.dx[u] * i, y + self.dy[u] * i
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and self.num[nx][ny] == player:
                    count += 1
                else:
                    break
            for i in range(1, 5):
                nx, ny = x + self.dx[u + 4] * i, y + self.dy[u + 4] * i
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and self.num[nx][ny] == player:
                    count += 1
                else:
                    break
            if count >= 5:
                return True
        return False
        
    def is_ban(self, x, y, player):
        if player != (3 - self.go_first):
            return False
        return self.count_live_three(x, y, player) > 1 or self.is_overline(x, y, player)
        
    def count_live_three(self, x, y, player):
        count = 0
        for u in range(4):
            line_count = 1
            blocked = 0
            
            for i in range(1, 5):
                nx, ny = x + self.dx[u] * i, y + self.dy[u] * i
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                    if self.num[nx][ny] == player:
                        line_count += 1
                    elif self.num[nx][ny] != 0:
                        blocked += 1
                        break
                    else:
                        break
                else:
                    blocked += 1
                    break
                    
            for i in range(1, 5):
                nx, ny = x + self.dx[u + 4] * i, y + self.dy[u + 4] * i
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                    if self.num[nx][ny] == player:
                        line_count += 1
                    elif self.num[nx][ny] != 0:
                        blocked += 1
                        break
                    else:
                        break
                else:
                    blocked += 1
                    break
                    
            if line_count == 3 and blocked == 0:
                count += 1
        return count
        
    def is_overline(self, x, y, player):
        for u in range(4):
            count = 1
            for i in range(1, 6):
                nx, ny = x + self.dx[u] * i, y + self.dy[u] * i
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and self.num[nx][ny] == player:
                    count += 1
                else:
                    break
            for i in range(1, 6):
                nx, ny = x + self.dx[u + 4] * i, y + self.dy[u + 4] * i
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and self.num[nx][ny] == player:
                    count += 1
                else:
                    break
            if count > 5:
                return True
        return False
        
    def ai_move(self):
        if self.is_end:
            return
            
        if self.num[7][7] == 0 and self.go_first == self.ai:
            self.make_move(7, 7, self.ai)
            self.last_ai_label.config(text="AI落子: (7, 7)")
            if not self.is_end:
                self.turn_label.config(text="请下棋...")
            return
            
        best_move = self.find_best_move()
        if best_move:
            x, y = best_move
            self.make_move(x, y, self.ai)
            self.last_ai_label.config(text=f"AI落子: ({x}, {y})")
            if not self.is_end:
                self.turn_label.config(text="请下棋...")
                
    def find_best_move(self):
        best_score = -100000
        best_move = None
        
        candidates = self.get_candidate_moves()
        
        for x, y in candidates:
            self.num[x][y] = self.ai
            score = self.evaluate_position(x, y, self.ai) * self.ai_strength
            
            if score >= 10000 * self.ai_strength:
                self.num[x][y] = 0
                return (x, y)
                
            opponent_score = self.evaluate_position(x, y, 3 - self.ai)
            score += opponent_score * 0.8
            
            self.num[x][y] = 0
            
            if score > best_score:
                best_score = score
                best_move = (x, y)
                
        return best_move
        
    def get_candidate_moves(self):
        candidates = []
        for x in range(BOARD_SIZE):
            for y in range(BOARD_SIZE):
                if self.num[x][y] == 0:
                    has_neighbor = False
                    for dx in range(-2, 3):
                        for dy in range(-2, 3):
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                                if self.num[nx][ny] != 0:
                                    has_neighbor = True
                                    break
                        if has_neighbor:
                            break
                    if has_neighbor or self.move_count == 0:
                        candidates.append((x, y))
        return candidates
        
    def evaluate_position(self, x, y, player):
        score = 0
        
        for u in range(4):
            line_score = self.evaluate_line(x, y, u, player)
            score += line_score
            
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                    if self.num[nx][ny] != 0:
                        score += 1
                        
        return score
        
    def evaluate_line(self, x, y, direction, player):
        count = 1
        open_ends = 0
        
        for i in range(1, 5):
            nx = x + self.dx[direction] * i
            ny = y + self.dy[direction] * i
            if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                if self.num[nx][ny] == player:
                    count += 1
                elif self.num[nx][ny] == 0:
                    open_ends += 1
                    break
                else:
                    break
            else:
                break
                
        for i in range(1, 5):
            nx = x + self.dx[direction + 4] * i
            ny = y + self.dy[direction + 4] * i
            if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                if self.num[nx][ny] == player:
                    count += 1
                elif self.num[nx][ny] == 0:
                    open_ends += 1
                    break
                else:
                    break
            else:
                break
                
        if count >= 5:
            return 10000
        elif count == 4:
            if open_ends == 2:
                return 5000
            elif open_ends == 1:
                return 500
        elif count == 3:
            if open_ends == 2:
                return 200
            elif open_ends == 1:
                return 50
        elif count == 2:
            if open_ends == 2:
                return 20
            elif open_ends == 1:
                return 5
        elif count == 1:
            return 1
            
        return 0
        
    def restart_game(self):
        self.num = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.is_end = False
        self.go_first = 1
        self.start = 1
        self.ai = 1
        self.move_count = 0
        self.move_history = []
        self.pieces = []
        self.last_move = None
        
        self.move_count_label.config(text="当前手数: 0")
        self.turn_label.config(text="请选择先手")
        self.last_ai_label.config(text="AI落子: --")
        self.last_man_label.config(text="玩家落子: --")
        
        self.ai_first_btn.config(state=tk.NORMAL)
        self.man_first_btn.config(state=tk.NORMAL)
        
        self.draw_board()


def main():
    root = tk.Tk()
    game = WuziqiGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
