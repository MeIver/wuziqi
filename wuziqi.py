#!/usr/bin/python3
# -*- coding: UTF-8 -*-
#wuziqi.py
#Author:fengqi

import tkinter as tk
from tkinter import messagebox
import time

num = [[0 for a in range(16)] for a in range(16)]
dx = [1,1,0,-1,-1,-1,0,1]
dy = [0,1,1,1,0,-1,-1,-1]
is_end = False
go_first = 1
start = 1
ai = 1
L1_max=-100000
L2_min=100000
move_count = 0
ai_strength = 2
current_board = 1

class WuziqiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("五子棋")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        
        self.board_style = tk.IntVar(value=1)
        self.ai_strength_var = tk.IntVar(value=2)
        
        self.create_widgets()
        self.init_data()
        self.draw_board()
        
    def create_widgets(self):
        self.canvas = tk.Canvas(self.root, width=600, height=600, bg='#F0D9B5')
        self.canvas.pack(side=tk.LEFT)
        self.canvas.bind("<Button-1>", self.on_click)
        
        control_frame = tk.Frame(self.root, width=200, height=600, bg='#E6E6FA')
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        control_frame.pack_propagate(False)
        
        top_frame = tk.Frame(control_frame, bg='#E6E6FA')
        top_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        button_frame = tk.Frame(control_frame, bg='#E6E6FA', height=160)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X)
        button_frame.pack_propagate(False)
        
        tk.Label(top_frame, text="五子棋游戏", font=("微软雅黑", 16, "bold"), bg='#E6E6FA').pack(pady=10)
        
        tk.Label(top_frame, text="棋盘风格:", font=("微软雅黑", 12), bg='#E6E6FA').pack(pady=5)
        tk.Radiobutton(top_frame, text="传统棋盘", variable=self.board_style, value=1, command=self.change_board, bg='#E6E6FA', font=("微软雅黑", 10)).pack(anchor=tk.W, padx=20)
        tk.Radiobutton(top_frame, text="水晶棋盘", variable=self.board_style, value=2, command=self.change_board, bg='#E6E6FA', font=("微软雅黑", 10)).pack(anchor=tk.W, padx=20)
        tk.Radiobutton(top_frame, text="蓝色棋盘", variable=self.board_style, value=3, command=self.change_board, bg='#E6E6FA', font=("微软雅黑", 10)).pack(anchor=tk.W, padx=20)
        
        tk.Label(top_frame, text="AI强度:", font=("微软雅黑", 12), bg='#E6E6FA').pack(pady=(15,5))
        tk.Radiobutton(top_frame, text="简单", variable=self.ai_strength_var, value=1, command=self.set_ai_strength, bg='#E6E6FA', font=("微软雅黑", 10)).pack(anchor=tk.W, padx=20)
        tk.Radiobutton(top_frame, text="中等", variable=self.ai_strength_var, value=2, command=self.set_ai_strength, bg='#E6E6FA', font=("微软雅黑", 10)).pack(anchor=tk.W, padx=20)
        tk.Radiobutton(top_frame, text="困难", variable=self.ai_strength_var, value=3, command=self.set_ai_strength, bg='#E6E6FA', font=("微软雅黑", 10)).pack(anchor=tk.W, padx=20)
        
        self.move_label = tk.Label(top_frame, text="当前手数: 0", font=("微软雅黑", 12), bg='#E6E6FA')
        self.move_label.pack(pady=10)
        
        self.notice_label = tk.Label(top_frame, text="请选择先手", font=("微软雅黑", 11), bg='#E6E6FA', fg='red')
        self.notice_label.pack(pady=5)
        
        self.last_ai_label = tk.Label(top_frame, text="", font=("微软雅黑", 10), bg='#E6E6FA', justify=tk.LEFT, height=2)
        self.last_ai_label.pack(pady=2, padx=10, anchor=tk.W)
        
        self.last_man_label = tk.Label(top_frame, text="", font=("微软雅黑", 10), bg='#E6E6FA', justify=tk.LEFT, height=2)
        self.last_man_label.pack(pady=2, padx=10, anchor=tk.W)
        tk.Button(button_frame, text="AI先手", command=self.ai_first, bg='#4CAF50', fg='white', font=("微软雅黑", 10), width=12).pack(pady=5)
        tk.Button(button_frame, text="玩家先手", command=self.man_first, bg='#2196F3', fg='white', font=("微软雅黑", 10), width=12).pack(pady=5)
        tk.Button(button_frame, text="重新开始", command=self.restart, bg='#FF9800', fg='white', font=("微软雅黑", 10), width=12).pack(pady=5)
        tk.Button(button_frame, text="退出游戏", command=self.quit_game, bg='#f44336', fg='white', font=("微软雅黑", 10), width=12).pack(pady=5)
        
    def init_data(self):
        global is_end, start, go_first, move_count, num
        is_end=False
        start=1
        go_first=1
        move_count=0
        for i in range(16):
            for j in range(16):
                if(num[i][j]!=0):
                    num[i][j]=0
        self.pieces = []
        self.update_move_count()
        self.last_ai_label.config(text="")
        self.last_man_label.config(text="")
        
    def update_move_count(self):
        self.move_label.config(text=f"当前手数: {move_count}")
        
    def change_board(self):
        style = self.board_style.get()
        if style == 1:
            self.canvas.config(bg='#F0D9B5')
        elif style == 2:
            self.canvas.config(bg='#D0F0FF')
        elif style == 3:
            self.canvas.config(bg='#E3F2FD')
        self.draw_board()
        self.redraw_pieces()
        
    def set_ai_strength(self):
        global ai_strength
        ai_strength = self.ai_strength_var.get()
        
    def draw_board(self):
        self.canvas.delete("grid")
        style = self.board_style.get()
        
        if style == 1:
            line_color = '#000000'
        elif style == 2:
            line_color = '#4682B4'
        else:
            line_color = '#1976D2'
            
        for i in range(16):
            self.canvas.create_line(30 + i*35, 30, 30 + i*35, 555, fill=line_color, tags="grid")
            self.canvas.create_line(30, 30 + i*35, 555, 30 + i*35, fill=line_color, tags="grid")
        
        if style == 1:
            star_points = [(3,3), (3,11), (7,7), (11,3), (11,11)]
            for px, py in star_points:
                self.canvas.create_oval(28+px*35, 28+py*35, 32+px*35, 32+py*35, fill=line_color, tags="grid")
        
    def redraw_pieces(self):
        for piece in self.pieces:
            self.canvas.delete(piece)
        self.pieces = []
        for i in range(16):
            for j in range(16):
                if num[i][j] == 1:
                    self.draw_piece(i, j, 'black')
                elif num[i][j] == 2:
                    self.draw_piece(i, j, 'white')
                    
    def draw_piece(self, x, y, color):
        px = 30 + x * 35
        py = 30 + y * 35
        style = self.board_style.get()
        
        if style == 2:
            if color == 'black':
                piece = self.canvas.create_oval(px-14, py-14, px+14, py+14, fill='#000000', outline='#888888', width=2)
            else:
                piece = self.canvas.create_oval(px-14, py-14, px+14, py+14, fill='#FFFFFF', outline='#CCCCCC', width=2)
                self.canvas.create_oval(px-10, py-10, px+10, py+10, fill='#FFFFFF', outline='#FFFFFF')
        elif style == 3:
            if color == 'black':
                piece = self.canvas.create_oval(px-14, py-14, px+14, py+14, fill='#263238', outline='#37474F', width=2)
            else:
                piece = self.canvas.create_oval(px-14, py-14, px+14, py+14, fill='#ECEFF1', outline='#CFD8DC', width=2)
        else:
            if color == 'black':
                piece = self.canvas.create_oval(px-14, py-14, px+14, py+14, fill='black')
            else:
                piece = self.canvas.create_oval(px-14, py-14, px+14, py+14, fill='white')
        self.pieces.append(piece)
        
    def ai_first(self):
        global start, go_first
        start = 1
        go_first = 1
        self.notice_label.config(text="AI执黑, 玩家执白")
        self.game_loop()
        
    def man_first(self):
        global start, go_first
        start = 2
        go_first = 2
        self.notice_label.config(text="玩家执黑, AI执白")
        
    def restart(self):
        self.init_data()
        self.draw_board()
        self.notice_label.config(text="请选择先手")
        
    def quit_game(self):
        self.root.quit()
        
    def on_click(self, event):
        global start
        if is_end:
            return
        if go_first == 0:
            return
        if start != 3 - ai:
            return
            
        x = round((event.x - 30) / 35)
        y = round((event.y - 30) / 35)
        
        if 0 <= x <= 15 and 0 <= y <= 15 and num[x][y] == 0:
            self.go(x, y)
            self.root.update()
            if not is_end:
                self.game_loop()
                
    def game_loop(self):
        global start
        while not is_end:
            if start == ai:
                self.notice_label.config(text="AI正在思考...")
                self.root.update()
                self.AI1()
            else:
                self.notice_label.config(text="请您下棋...")
                break
                
    def go(self, x, y):
        global is_end, start, move_count
        if start == ai:
            num[x][y] = ai
            self.last_ai_label.config(text=f"AI落子:\n({x},{y})")
            if go_first == ai:
                self.draw_piece(x, y, 'black')
            else:
                self.draw_piece(x, y, 'white')
        else:
            num[x][y] = 3 - ai
            self.last_man_label.config(text=f"玩家落子:\n({x},{y})")
            if go_first == ai:
                self.draw_piece(x, y, 'white')
            else:
                self.draw_piece(x, y, 'black')
        
        move_count += 1
        self.update_move_count()
        
        if self.ban(x, y):
            if start == ai:
                self.notice_label.config(text="AI禁手,玩家赢!")
            else:
                self.notice_label.config(text="玩家禁手,AI赢!")
            is_end = True
        elif self.gameOver(x, y):
            if start == ai:
                self.notice_label.config(text="AI赢!")
            else:
                self.notice_label.config(text="玩家赢!")
            is_end = True
        
        start = 3 - start
        
    def inBoard(self, x, y):
        if(x>=0 and x<=15 and y>=0 and y<=15): return True
        else: return False
        
    def downOk(self, x, y):
        if(self.inBoard(x,y) and num[x][y]==0): return True
        else: return False
        
    def sameColor(self, x, y, i):
        if(self.inBoard(x,y) and num[x][y]==i): return True
        else: return False
        
    def numInline(self, x, y, v):
        i=x+dx[v]; j=y+dy[v]
        s=0; ref=num[x][y]
        if(ref==0): return 0
        while(self.sameColor(i,j,ref)):
            s=s+1; i=i+dx[v]; j=j+dy[v]
        return s
        
    def liveFour(self, x, y):
        key=num[x][y]; s=0
        for u in range(4):
            samekey=1
            samekey,i=self.numofSamekey(x,y,u,1,key,samekey)
            if(not self.downOk(x+dx[u]*i,y+dy[u]*i)):
                continue
            samekey,i=self.numofSamekey(x,y,u,-1,key,samekey)
            if(not self.downOk(x+dx[u]*i,y+dy[u]*i)):
                continue
            if(samekey==4):
                s=s+1
        return s
        
    def chongFour(self, x, y):
        key=num[x][y]; s=0
        for u in range(8):
            samekey=0; flag=True; i=1
            while(self.sameColor(x+dx[u]*i,y+dy[u]*i,key) or flag):
                if(not self.sameColor(x+dx[u]*i,y+dy[u]*i,key)):
                    if(flag and self.inBoard(x+dx[u]*i,y+dy[u]*i) and num[x+dx[u]*i][y+dy[u]*i]!=0):
                        samekey-=10
                    flag=False
                samekey+=1
                i+=1
            i-=1
            if(not self.inBoard(x+dx[u]*i,y+dy[u]*i)):
                continue
            samekey,i=self.numofSamekey(x,y,u,-1,key,samekey)
            if(samekey==4):
                s+=1
        return s-self.liveFour(x,y)*2
        
    def liveThree(self, x, y):
        key=num[x][y]; s=0
        for u in range(4):
            samekey=1
            samekey,i=self.numofSamekey(x,y,u,1,key,samekey)
            if(not self.downOk(x+dx[u]*i,y+dy[u]*i)):
                continue
            if(not self.downOk(x+dx[u]*(i+1),y+dy[u]*(i+1))):
                continue
            samekey,i=self.numofSamekey(x,y,u,-1,key,samekey)
            if(not self.downOk(x+dx[u]*i,y+dy[u]*i)):
                continue
            if(not self.downOk(x+dx[u]*(i-1),y+dy[u]*(i-1))):
                continue
            if(samekey==3):
                s+=1
        for u in range(8):
            samekey=0; flag=True; i=1
            while(self.sameColor(x+dx[u]*i,y+dy[u]*i,key) or flag):
                if(not self.sameColor(x+dx[u]*i,y+dy[u]*i,key)):
                    if(flag and self.inBoard(x+dx[u]*i,y+dy[u]*i) and num[x+dx[u]*i][y+dy[u]*i]!=0):
                        samekey-=10
                    flag=False
                samekey+=1
                i+=1
            if(not self.downOk(x+dx[u]*i,y+dy[u]*i)):
                continue
            if(self.inBoard(x+dx[u]*(i-1),y+dy[u]*(i-1)) and num[x+dx[u]*(i-1)][y+dy[u]*(i-1)]==0):
                continue
            samekey,i=self.numofSamekey(x,y,u,1,key,samekey)
            if(not self.downOk(x+dx[u]*i,y+dy[u]*i)):
                continue
            if(samekey==3):
                s+=1
        return s
        
    def overLine(self, x, y):
        flag=False
        for u in range(4):
            if((self.numInline(x,y,u)+self.numInline(x,y,u+4))>4):
                flag=True
        return flag
        
    def ban(self, x, y):
        if(self.sameColor(x,y,3-go_first)):
            return False
        flag=((self.liveThree(x,y)>1) or (self.overLine(x,y)) or ((self.liveFour(x,y)+self.chongFour(x,y))>1))
        return flag
        
    def numofSamekey(self, x, y, u, i, key, sk):
        if(i==1):
            while(self.sameColor(x+dx[u]*i,y+dy[u]*i,key)):
                sk+=1
                i+=1
        elif(i==-1):
            while(self.sameColor(x+dx[u]*i,y+dy[u]*i,key)):
                sk+=1
                i-=1
        return sk,i
        
    def gameOver(self, x, y):
        global is_end
        for u in range(4):
            if((self.numInline(x,y,u)+self.numInline(x,y,u+4))>=4):
                is_end=True
                return True
        return False
        
    def getPositionScore(self, x, y):
        if num[x][y] != 0:
            return 0
        num[x][y] = ai
        attack = self.getScore(x, y)
        num[x][y] = 3 - ai
        defend = self.getScore(x, y)
        num[x][y] = 0
        return max(attack, defend) + defend * 0.5

    def getScore(self, x, y):
        global is_end
        if(self.ban(x,y)):
            return 0
        if(self.gameOver(x,y)):
            is_end=False
            return 10000
        score=self.liveFour(x,y)*5000+self.chongFour(x,y)*1000+self.liveThree(x,y)*500
        for u in range(8):
            if(self.inBoard(x+dx[u],y+dy[u]) and num[x+dx[u]][y+dy[u]]!=0):
                score=score+1
        return score
        
    def AI1(self):
        global L1_max, ai_strength
        L1_max=-100000
        if(num[8][8]==0 and go_first==ai):
            return self.go(8,8)
        keyi=-1; keyj=-1
        search_positions = self.get_search_positions()
        scored_positions = []
        for (x, y) in search_positions:
            if(not self.downOk(x,y)):
                continue
            num[x][y]=ai
            tempp=self.getScore(x,y)
            num[x][y]=0
            if(tempp>=10000):
                return self.go(x,y)
            num[x][y]=3-ai
            tempd=self.getScore(x,y)
            num[x][y]=0
            if(tempd>=10000):
                return self.go(x,y)
            total = tempp + tempd * 0.9
            scored_positions.append((-total, x, y))
        scored_positions.sort()
        if ai_strength == 1:
            scored_positions = scored_positions[:6]
        elif ai_strength == 2:
            scored_positions = scored_positions[:12]
        else:
            scored_positions = scored_positions[:20]
        for (s, x, y) in scored_positions:
            if keyi == -1:
                keyi=x; keyj=y
            num[x][y]=ai
            tempp=-s
            if ai_strength >= 2:
                tempp=self.AI2()
            num[x][y]=0
            if(tempp>L1_max):
                L1_max=tempp; keyi=x; keyj=y
        self.go(keyi,keyj)
        
    def AI2(self):
        global L2_min, ai_strength
        L2_min=100000
        search_positions = self.get_search_positions()
        if ai_strength == 2:
            search_positions = search_positions[:10]
        else:
            search_positions = search_positions[:15]
        for (x, y) in search_positions:
            if(not self.downOk(x,y)):
                continue
            num[x][y]=3-ai
            tempp=self.getScore(x,y)
            num[x][y]=0
            if(tempp>=10000):
                return -10000
            num[x][y]=3-ai
            if ai_strength >= 3:
                tempp=self.AI3(tempp)
            num[x][y]=0
            if(tempp<L2_min):
                L2_min=tempp
        return L2_min
        
    def AI3(self, p2):
        keyp=-100000
        search_positions = self.get_search_positions()[:10]
        for (x, y) in search_positions:
            if(not self.downOk(x,y)):
                continue
            num[x][y]=ai
            tempp=self.getScore(x,y)
            num[x][y]=0
            if(tempp>=10000):
                return 10000
            num[x][y]=ai
            if(tempp-p2*2>L2_min):
                num[x][y]=0; return 10000
            num[x][y]=0
            if(tempp-p2*2>keyp):
                keyp=tempp-p2*2
        return keyp
        
    def get_search_positions(self):
        positions = set()
        has_pieces = False
        for i in range(16):
            for j in range(16):
                if num[i][j] != 0:
                    has_pieces = True
                    for dx_val in range(-2, 3):
                        for dy_val in range(-2, 3):
                            nx, ny = i + dx_val, j + dy_val
                            if 0 <= nx <= 15 and 0 <= ny <= 15 and num[nx][ny] == 0:
                                positions.add((nx, ny))
        if not has_pieces:
            return [(7,7),(8,7),(7,8),(8,8)]
        result = list(positions)
        result.sort(key=lambda p: self.getPositionScore(p[0], p[1]), reverse=True)
        if ai_strength == 1:
            return result[:15]
        elif ai_strength == 2:
            return result[:25]
        return result[:40]

if __name__=='__main__':
    root = tk.Tk()
    app = WuziqiApp(root)
    root.mainloop()
