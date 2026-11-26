# -*- coding: utf-8 -*-
"""Шахматы, шашки и крестики-нолики против ботов — tkinter."""
import tkinter as tk

from games import ChessGame, CheckersGame, TicTacToeGame
from ai import make_bot, BOT_NAMES

# ---------- Цвета ----------
BG_DARK = '#1e2229'
BG_PANEL = '#282d37'
BG_CARD = '#323946'
BG_BOARD_LIGHT = '#f0dfc0'
BG_BOARD_DARK = '#b58863'
BOARD_BORDER = '#5c1a1a'
COLOR_TEXT = '#e8eaed'
COLOR_SUB = '#9aa5b1'
COLOR_WHITE_PIECE = '#f5f0e6'
COLOR_BLACK_PIECE = '#161616'
ACCENT = '#4a9e5c'
ACCENT_HOVER = '#3d8a4d'
CHECK_COL = '#ff6b6b'
EXIT_COL = '#c0392b'
EXIT_HOVER = '#a93226'
BOT_COL = '#e08a2e'
BOT_HOVER = '#c8791f'
HOVER_TINT = '#3b4354'
SEL_COLOR = '#ffe066'
HINT_COLOR = '#8ed98e'
HINT_DOT = '#4a9a4a'
HINT_RING = '#4a9a4a'

CELL = 64
N = 8
TTT_CELL = 130
PIECE_R = CELL // 2 - 8


# ==================== Рисование шахматных фигур ====================
def draw_chess_piece(canvas, cx, cy, kind, color):
    is_white = (color == 'w')
    fill = COLOR_WHITE_PIECE if is_white else COLOR_BLACK_PIECE
    outline = '#4a3a2a' if is_white else '#000000'
    r = PIECE_R

    if kind == 'P':
        canvas.create_oval(cx - r//3, cy - r, cx + r//3, cy - r//4,
                           fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//4, cy - r//4, cx + r//4, cy,
                                fill=fill, outline=outline, width=1)
        canvas.create_rectangle(cx - r//2, cy, cx + r//2, cy + r//6,
                                fill=fill, outline=outline, width=2)
        canvas.create_polygon(cx - r//2, cy + r//6, cx - r//3, cy + r//2,
                              cx + r//3, cy + r//2, cx + r//2, cy + r//6,
                              fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//2, cy + r//2, cx + r//2, cy + r,
                                fill=fill, outline=outline, width=2)

    elif kind == 'R':
        tw = r // 4
        for i in range(-1, 2):
            x = cx + i * tw * 2
            canvas.create_rectangle(x - tw//2, cy - r, x + tw//2, cy - r + r//3,
                                    fill=fill, outline=outline, width=2)
        for i in range(-1, 1):
            x = cx + i * tw * 2 + tw
            canvas.create_rectangle(x - tw//2, cy - r + r//3, x + tw//2, cy - r + r//2,
                                    fill=outline, outline=outline, width=1)
        canvas.create_rectangle(cx - r//2, cy - r//2, cx + r//2, cy + r//2,
                                fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//2 - 2, cy + r//2, cx + r//2 + 2, cy + r,
                                fill=fill, outline=outline, width=2)

    elif kind == 'N':
        canvas.create_polygon(
            cx - r//2, cy + r//2, cx - r//2, cy - r//4,
            cx - r//4, cy - r, cx + r//6, cy - r//2,
            cx + r//2, cy - r//6, cx + r//2, cy + r//6,
            cx + r//4, cy + r//3, cx + r//2, cy + r//2,
            fill=fill, outline=outline, width=2)
        canvas.create_oval(cx - r//8, cy - r//3, cx + r//16, cy - r//4,
                           fill=outline, outline='')
        canvas.create_rectangle(cx - r//2, cy + r//2, cx + r//2, cy + r,
                                fill=fill, outline=outline, width=2)

    elif kind == 'B':
        canvas.create_oval(cx - r//6, cy - r - r//8, cx + r//6, cy - r + r//6,
                           fill=fill, outline=outline, width=2)
        canvas.create_polygon(cx, cy - r + r//6, cx - r//2, cy + r//4,
                              cx + r//2, cy + r//4,
                              fill=fill, outline=outline, width=2)
        canvas.create_line(cx, cy - r + r//3, cx, cy + r//6,
                           fill=outline, width=2)
        canvas.create_rectangle(cx - r//3, cy + r//4, cx + r//3, cy + r//2,
                                fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//2, cy + r//2, cx + r//2, cy + r,
                                fill=fill, outline=outline, width=2)

    elif kind == 'Q':
        crown_y = cy - r + r//4
        for i in range(5):
            x = cx - r//2 + i * r//2
            canvas.create_oval(x - r//10, crown_y - r//8, x + r//10, crown_y + r//16,
                               fill=fill, outline=outline, width=1)
        canvas.create_polygon(cx - r//2, crown_y + r//4, cx + r//2, crown_y + r//4,
                              cx + r//3, cy + r//2, cx - r//3, cy + r//2,
                              fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//2, cy + r//2, cx + r//2, cy + r,
                                fill=fill, outline=outline, width=2)

    elif kind == 'K':
        cross_y = cy - r
        canvas.create_line(cx, cross_y, cx, cross_y + r//3, fill=outline, width=3)
        canvas.create_line(cx - r//5, cross_y + r//6, cx + r//5, cross_y + r//6,
                           fill=outline, width=3)
        crown_y = cy - r + r//3
        canvas.create_polygon(cx - r//2, crown_y + r//4, cx + r//2, crown_y + r//4,
                              cx + r//3, cy + r//2, cx - r//3, cy + r//2,
                              fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//3, cy + r//4, cx + r//3, cy + r//2,
                                fill=fill, outline=outline, width=2)
        canvas.create_rectangle(cx - r//2, cy + r//2, cx + r//2, cy + r,
                                fill=fill, outline=outline, width=2)


# ==================== Рисование шашек ====================
def draw_checker(canvas, cx, cy, kind, color):
    is_white = (color == 'w')
    fill = COLOR_WHITE_PIECE if is_white else COLOR_BLACK_PIECE
    ring1 = '#888888' if is_white else '#555555'
    ring2 = '#aaaaaa' if is_white else '#333333'
    r = PIECE_R
    canvas.create_oval(cx - r + 2, cy - r + 2, cx + r + 2, cy + r + 2,
                       fill='#333333', outline='')
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                       fill=fill, outline=ring1, width=3)
    canvas.create_oval(cx - r//2 - 2, cy - r//2 - 2, cx + r//2 + 2, cy + r//2 + 2,
                       fill='', outline=ring2, width=3)
    canvas.create_oval(cx - r//4, cy - r//4, cx + r//4, cy + r//4,
                       fill='', outline=ring1, width=2)
    if kind.isupper():
        # Королева — звезда из линий
        import math
        pts = []
        for i in range(10):
            ang = math.pi / 2 + i * math.pi / 5
            rad = r // 2 if i % 2 == 0 else r // 5
            pts.extend([cx + rad * math.cos(ang), cy - rad * math.sin(ang)])
        canvas.create_polygon(pts, fill='#e8b830', outline='#a07818', width=1)
    else:
        canvas.create_oval(cx - r//8, cy - r//8, cx + r//8, cy + r//8,
                           fill=ring1, outline='')


# ==================== Кнопка с эффектом наведения ====================
class HoverButton(tk.Frame):
    """Плоская кнопка с подсветкой при наведении и нажатием."""
    def __init__(self, master, text, command=None, bg=BG_CARD, hover=None,
                 fg=COLOR_TEXT, font=('Segoe UI', 12, 'bold'), height=None,
                 **kw):
        super().__init__(master, bg=bg, cursor='hand2', **kw)
        self._bg = bg
        self._hover = hover or HOVER_TINT
        self._command = command
        if height:
            self.configure(height=height)
        self.lbl = tk.Label(self, text=text, font=font, bg=bg, fg=fg,
                            cursor='hand2')
        self.lbl.pack(expand=True, fill=tk.BOTH, padx=2, pady=2)
        for w in (self, self.lbl):
            w.bind('<Enter>', self._enter)
            w.bind('<Leave>', self._leave)
            w.bind('<ButtonPress-1>', self._press)
            w.bind('<ButtonRelease-1>', self._release)

    def _enter(self, e=None):
        self.configure(bg=self._hover)
        self.lbl.configure(bg=self._hover)

    def _leave(self, e=None):
        self.configure(bg=self._bg)
        self.lbl.configure(bg=self._bg)

    def _press(self, e=None):
        if self._command:
            self._command()

    def _release(self, e=None):
        pass


# ==================== Приложение ====================
class GameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Шахматы, шашки, крестики-нолики")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)
        self.root.geometry('960x780')

        self.game_kind = 'chess'
        self.color = 'w'
        self.bot_level = 1
        self.game = None
        self.bot = None
        self.selected = None
        self.legal = []
        self._bot_scheduled = False
        self.board_size = N
        self.cell_size = CELL

        self._build_menu()
        self._build_game_frame()
        self._center()
        self.show_menu()

    # ---------- утилиты ----------
    def _center(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'{w}x{h}+{x}+{y}')

    def _screen_coord(self, lr, lc):
        if self.color == 'b':
            return self.board_size - 1 - lr, self.board_size - 1 - lc
        return lr, lc

    def _logical_from_screen(self, sr, sc):
        if self.color == 'b':
            return self.board_size - 1 - sr, self.board_size - 1 - sc
        return sr, sc

    # ==================== МЕНЮ ====================
    def _build_menu(self):
        self.menu_frame = tk.Frame(self.root, bg=BG_DARK)

        wrap = tk.Frame(self.menu_frame, bg=BG_DARK, width=720, height=640)
        wrap.place(relx=0.5, rely=0.5, anchor='center')
        wrap.pack_propagate(False)

        # --- Заголовок ---
        tk.Label(wrap, text="ШАХМАТЫ  И  ШАШКИ",
                 font=('Segoe UI', 32, 'bold'), bg=BG_DARK, fg=COLOR_TEXT
                 ).pack(pady=(24, 0))
        tk.Label(wrap, text="и крестики-нолики  —  играйте против ботов",
                 font=('Segoe UI', 13), bg=BG_DARK, fg=COLOR_SUB
                 ).pack(pady=(4, 0))

        # --- Выбор игры: три карточки ---
        tk.Label(wrap, text="ВЫБЕРИТЕ ИГРУ",
                 font=('Segoe UI', 11, 'bold'), bg=BG_DARK, fg=COLOR_SUB
                 ).pack(pady=(24, 8))

        cards_row = tk.Frame(wrap, bg=BG_DARK)
        cards_row.pack()

        self.game_var = tk.StringVar(value='chess')
        self._game_cards = {}
        for kind, title, sub in [
            ('chess', 'Шахматы', '64 клетки, все фигуры'),
            ('checkers', 'Шашки', 'русские, с битьём'),
            ('tictactoe', 'Крестики-нолики', 'быстрая партия 3x3'),
        ]:
            card = tk.Frame(cards_row, bg=BG_CARD, width=210, height=138,
                            cursor='hand2',
                            highlightbackground='#444b5c', highlightthickness=1)
            card.pack(side=tk.LEFT, padx=8)
            card.pack_propagate(False)
            icon = {'chess': 'K', 'checkers': '8', 'tictactoe': 'X'}[kind]
            tk.Label(card, text=icon, font=('Segoe UI Symbol', 28, 'bold'),
                     bg=BG_CARD, fg=COLOR_SUB).pack(pady=(14, 0))
            tk.Label(card, text=title, font=('Segoe UI', 14, 'bold'),
                     bg=BG_CARD, fg=COLOR_TEXT).pack()
            tk.Label(card, text=sub, font=('Segoe UI', 10),
                     bg=BG_CARD, fg=COLOR_SUB).pack()
            card.bind('<Button-1>', lambda e, k=kind: self._pick_game(k))
            for ch in card.winfo_children():
                ch.bind('<Button-1>', lambda e, k=kind: self._pick_game(k))
            self._game_cards[kind] = card

        # --- Настройки ---
        panel = tk.Frame(wrap, bg=BG_PANEL, highlightbackground='#444b5c',
                         highlightthickness=1)
        panel.pack(fill=tk.X, pady=(20, 0), padx=40)

        self.color_var = tk.StringVar(value='w')
        self.lvl_var = tk.IntVar(value=1)

        # Цвет
        row_c = tk.Frame(panel, bg=BG_PANEL)
        row_c.pack(fill=tk.X, padx=24, pady=(16, 6))
        tk.Label(row_c, text="ВЫ ИГРАЕТЕ ЗА",
                 font=('Segoe UI', 11, 'bold'), bg=BG_PANEL, fg=COLOR_SUB,
                 width=16, anchor='w').pack(side=tk.LEFT)
        for val, txt in [('w', 'Белые'), ('b', 'Чёрные')]:
            b = tk.Radiobutton(row_c, text=txt, variable=self.color_var,
                               value=val, bg=BG_CARD, fg=COLOR_TEXT,
                               selectcolor=ACCENT, font=('Segoe UI', 13, 'bold'),
                               activebackground=BG_PANEL,
                               activeforeground=COLOR_TEXT,
                               indicatoron=0, width=10, pady=7,
                               relief=tk.FLAT, cursor='hand2')
            b.pack(side=tk.LEFT, padx=5)

        # Сложность
        row_l = tk.Frame(panel, bg=BG_PANEL)
        row_l.pack(fill=tk.X, padx=24, pady=(6, 6))
        tk.Label(row_l, text="СЛОЖНОСТЬ БОТА",
                 font=('Segoe UI', 11, 'bold'), bg=BG_PANEL, fg=COLOR_SUB,
                 width=16, anchor='w').pack(side=tk.LEFT)

        lvl_row = tk.Frame(panel, bg=BG_PANEL)
        lvl_row.pack(fill=tk.X, padx=24, pady=(0, 6))
        self._lvl_btns = []
        for i in range(1, 6):
            b = tk.Radiobutton(lvl_row, text=f'{i}',
                               variable=self.lvl_var, value=i,
                               bg=BG_CARD, fg=COLOR_TEXT, selectcolor=ACCENT,
                               font=('Segoe UI', 16, 'bold'),
                               activebackground=BG_PANEL,
                               activeforeground=COLOR_TEXT,
                               indicatoron=0, width=4, pady=6,
                               relief=tk.FLAT, cursor='hand2')
            b.pack(side=tk.LEFT, padx=4, expand=True, fill=tk.X)
            self._lvl_btns.append(b)

        names_row = tk.Frame(panel, bg=BG_PANEL)
        names_row.pack(fill=tk.X, padx=24, pady=(0, 4))
        for i in range(1, 6):
            tk.Label(names_row, text=BOT_NAMES[i],
                     font=('Segoe UI', 9), bg=BG_PANEL, fg=COLOR_SUB,
                     width=4).pack(side=tk.LEFT, padx=4, expand=True, fill=tk.X)

        self.info_lbl = tk.Label(panel, text='', font=('Segoe UI', 11),
                                 bg=BG_PANEL, fg='#7fbf7f', pady=12)
        self.info_lbl.pack(fill=tk.X)

        for var in (self.color_var, self.lvl_var):
            var.trace_add('write', lambda *_: self._update_info())

        # Кнопка старта
        self.btn_start = HoverButton(wrap, text='НАЧАТЬ ИГРУ',
                                     command=self.start_game,
                                     bg=ACCENT, hover=ACCENT_HOVER,
                                     fg='white',
                                     font=('Segoe UI', 17, 'bold'))
        self.btn_start.pack(fill=tk.X, padx=40, pady=(20, 10), ipady=10)

        self._pick_game('chess')

    def _pick_game(self, kind):
        self.game_var.set(kind)
        for k, card in self._game_cards.items():
            if k == kind:
                card.configure(bg='#3a4f3e', highlightbackground=ACCENT)
                for ch in card.winfo_children():
                    ch.configure(bg='#3a4f3e')
            else:
                card.configure(bg=BG_CARD, highlightbackground='#444b5c')
                for ch in card.winfo_children():
                    ch.configure(bg=BG_CARD)
        # Для ттт цвет не нужен
        self._update_info()

    def _update_info(self):
        kind = self.game_var.get()
        lvl = self.lvl_var.get()
        col = self.color_var.get()
        gname = {'chess': 'Шахматы', 'checkers': 'Шашки',
                 'tictactoe': 'Крестики-нолики'}[kind]
        if kind == 'tictactoe':
            txt = f'{gname}  -  Бот: {BOT_NAMES.get(lvl)} (ур. {lvl})'
        else:
            cname = 'белыми' if col == 'w' else 'чёрными'
            txt = f'{gname}  -  Вы за {cname}  -  Бот: {BOT_NAMES.get(lvl)} (ур. {lvl})'
        self.info_lbl.configure(text=txt)

    # ==================== ИГРОВОЕ ОКНО ====================
    def _build_game_frame(self):
        self.game_frame = tk.Frame(self.root, bg=BG_DARK)

        # Доска слева
        self.board_wrap = tk.Frame(self.game_frame, bg=BOARD_BORDER,
                                   padx=5, pady=5)
        self.board_wrap.pack(side=tk.LEFT, padx=(14, 6), pady=12)

        top = tk.Frame(self.board_wrap, bg=BOARD_BORDER)
        top.pack()
        self.coord_top = []
        for c in range(N):
            lbl = tk.Label(top, text='', font=('Segoe UI', 11, 'bold'),
                           bg=BOARD_BORDER, fg='#f0d9b5', width=2)
            lbl.pack(side=tk.LEFT, padx=(CELL // 2, CELL // 2))
            self.coord_top.append(lbl)

        self.canvas = tk.Canvas(self.board_wrap, width=CELL * N,
                                height=CELL * N, highlightthickness=0,
                                bg=BG_DARK)
        self.canvas.pack()
        self.canvas.bind('<Button-1>', self.on_click)

        bot = tk.Frame(self.board_wrap, bg=BOARD_BORDER)
        bot.pack()
        self.coord_bot = []
        for r in range(N):
            lbl = tk.Label(bot, text='', font=('Segoe UI', 11, 'bold'),
                           bg=BOARD_BORDER, fg='#f0d9b5', width=2)
            lbl.pack(side=tk.LEFT, padx=(CELL // 2, CELL // 2))
            self.coord_bot.append(lbl)

        # Панель справа
        side = tk.Frame(self.game_frame, bg=BG_PANEL, width=340)
        side.pack(side=tk.RIGHT, fill=tk.Y, padx=(6, 14), pady=12)
        side.pack_propagate(False)

        tk.Label(side, text='ПАРТИЯ', font=('Segoe UI', 13, 'bold'),
                 bg=BG_PANEL, fg=COLOR_SUB, pady=12).pack(fill=tk.X)
        tk.Frame(side, height=1, bg='#3d4452').pack(fill=tk.X)

        self.status_lbl = tk.Label(side, text='', font=('Segoe UI', 16, 'bold'),
                                   bg=BG_PANEL, fg=COLOR_TEXT, pady=14)
        self.status_lbl.pack(fill=tk.X)

        self.check_lbl = tk.Label(side, text='', font=('Segoe UI', 14, 'bold'),
                                  bg=BG_PANEL, fg=CHECK_COL, pady=4)
        self.check_lbl.pack(fill=tk.X)

        tk.Frame(side, height=1, bg='#3d4452').pack(fill=tk.X, pady=8)

        self.bot_lbl = tk.Label(side, text='', font=('Segoe UI', 12),
                                bg=BG_PANEL, fg=COLOR_SUB, pady=6,
                                justify='left', anchor='w')
        self.bot_lbl.pack(fill=tk.X, padx=16)

        tk.Frame(side, height=1, bg='#3d4452').pack(fill=tk.X, pady=8)

        tk.Label(side, text='УПРАВЛЕНИЕ', font=('Segoe UI', 11, 'bold'),
                 bg=BG_PANEL, fg=COLOR_SUB, anchor='w'
                 ).pack(fill=tk.X, padx=16, pady=(4, 8))

        btn_menu = HoverButton(side, text='  В ГЛАВНОЕ МЕНЮ',
                               command=self.return_menu,
                               bg=EXIT_COL, hover=EXIT_HOVER, fg='white',
                               font=('Segoe UI', 13, 'bold'))
        btn_menu.pack(fill=tk.X, padx=16, pady=5, ipady=8)

        btn_bot = HoverButton(side, text='  Ход бота',
                              command=self.force_bot_move,
                              bg=BOT_COL, hover=BOT_HOVER, fg='white',
                              font=('Segoe UI', 12))
        btn_bot.pack(fill=tk.X, padx=16, pady=5, ipady=7)

        btn_new = HoverButton(side, text='  Новая партия',
                              command=self.start_game,
                              bg=BG_CARD, hover=HOVER_TINT, fg=COLOR_TEXT,
                              font=('Segoe UI', 12))
        btn_new.pack(fill=tk.X, padx=16, pady=5, ipady=7)

        tk.Label(side, text='Нажмите на фигуру,\nзатем на клетку для хода',
                 font=('Segoe UI', 10), bg=BG_PANEL, fg='#5c6470',
                 justify='center', pady=14).pack(fill=tk.X)

    def _update_coords(self):
        letters = list('abcdefgh')
        numbers = [str(self.board_size - r) for r in range(self.board_size)]
        if self.color == 'b':
            letters = letters[::-1]
            numbers = numbers[::-1]
        for i in range(self.board_size):
            self.coord_top[i].configure(text=letters[i])
            self.coord_bot[i].configure(text=numbers[i])

    def _hide_coords(self):
        for i in range(N):
            self.coord_top[i].configure(text='')
            self.coord_bot[i].configure(text='')

    # ==================== ОКНО КОНЦА ИГРЫ ====================
    def show_game_over(self, title, message):
        popup = tk.Toplevel(self.root)
        popup.title('Конец партии')
        popup.configure(bg=BG_DARK)
        popup.resizable(False, False)
        popup.transient(self.root)
        popup.grab_set()
        w, h = 470, 270
        x = (popup.winfo_screenwidth() // 2) - (w // 2)
        y = (popup.winfo_screenheight() // 2) - (h // 2)
        popup.geometry(f'{w}x{h}+{x}+{y}')

        win = 'ПОБЕДИЛ' in title
        title_col = '#e8b830' if win else ('#9aa5b1' if 'НИЧЬЯ' in title else CHECK_COL)
        tk.Label(popup, text=title, font=('Segoe UI', 23, 'bold'),
                 bg=BG_DARK, fg=title_col).pack(pady=(42, 10))
        tk.Label(popup, text=message, font=('Segoe UI', 14),
                 bg=BG_DARK, fg=COLOR_TEXT, wraplength=390,
                 justify='center').pack(pady=6)

        btn_row = tk.Frame(popup, bg=BG_DARK)
        btn_row.pack(pady=22)
        HoverButton(btn_row, text='В меню',
                    command=lambda: [popup.destroy(), self.return_menu()],
                    bg=EXIT_COL, hover=EXIT_HOVER, fg='white',
                    font=('Segoe UI', 13, 'bold')).pack(side=tk.LEFT, padx=8, ipadx=14, ipady=6)
        HoverButton(btn_row, text='Ещё раз',
                    command=lambda: [popup.destroy(), self.start_game()],
                    bg=ACCENT, hover=ACCENT_HOVER, fg='white',
                    font=('Segoe UI', 13, 'bold')).pack(side=tk.LEFT, padx=8, ipadx=14, ipady=6)

    # ==================== НАВИГАЦИЯ ====================
    def show_menu(self):
        self.game_frame.pack_forget()
        self.menu_frame.pack(fill=tk.BOTH, expand=True)
        self._center()
        self._update_info()

    def return_menu(self):
        self._bot_scheduled = False
        self.show_menu()

    # ==================== СТАРТ ПАРТИИ ====================
    def start_game(self):
        self.game_kind = self.game_var.get()
        self.color = self.color_var.get()
        self.bot_level = self.lvl_var.get()

        if self.game_kind == 'chess':
            self.game = ChessGame()
            self.board_size = N
            self.cell_size = CELL
        elif self.game_kind == 'checkers':
            self.game = CheckersGame()
            self.board_size = N
            self.cell_size = CELL
        else:
            self.game = TicTacToeGame()
            self.board_size = 3
            self.cell_size = TTT_CELL
            self.color = 'X'

        self.bot = make_bot(self.bot_level, self.game_kind)
        self.selected = None
        self.legal = []
        self._bot_scheduled = False

        # Пересобрать канву под нужный размер
        self.canvas.configure(width=self.cell_size * self.board_size,
                              height=self.cell_size * self.board_size)
        if self.game_kind == 'tictactoe':
            self._hide_coords()
        else:
            self._update_coords()

        self.menu_frame.pack_forget()
        self.game_frame.pack(fill=tk.BOTH, expand=True)
        self._center()
        self.refresh()

        if self.game.side_to_move != self.color:
            self.root.after(600, self.bot_move)

    # ==================== ОТРИСОВКА ====================
    def _draw_board(self):
        game = self.game
        cs = self.cell_size
        bs = self.board_size
        self.canvas.delete('all')

        # Клетки-назначения для подсказок
        legal_dests = set()
        for m in self.legal:
            if isinstance(game, CheckersGame):
                legal_dests.add(m[1][-1])
            elif isinstance(game, ChessGame):
                legal_dests.add(m[1])
            else:
                legal_dests.add(m)

        is_ttt = isinstance(game, TicTacToeGame)

        for r in range(bs):
            for c in range(bs):
                sr, sc = self._screen_coord(r, c)
                x1, y1 = sc * cs, sr * cs
                x2, y2 = x1 + cs, y1 + cs

                if is_ttt:
                    color = BG_CARD if (r + c) % 2 == 0 else BG_PANEL
                else:
                    light = (r + c) % 2 == 0
                    color = BG_BOARD_LIGHT if light else BG_BOARD_DARK

                if (r, c) == self.selected:
                    color = SEL_COLOR
                elif (r, c) in legal_dests:
                    color = HINT_COLOR

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color,
                                             outline='' if not is_ttt else '#444b5c')

                # Подсказка: точка в пустой клетке, обводка вражеской
                if (r, c) in legal_dests and (r, c) != self.selected:
                    piece = game.get_piece(r, c)
                    empty = (not piece) or piece == '  ' or piece == ' '
                    if empty:
                        cx, cy = x1 + cs // 2, y1 + cs // 2
                        rad = 9 if not is_ttt else 16
                        self.canvas.create_oval(cx - rad, cy - rad,
                                                cx + rad, cy + rad,
                                                fill=HINT_DOT, outline='')
                    else:
                        pad = 3 if not is_ttt else 5
                        self.canvas.create_rectangle(x1 + pad, y1 + pad,
                                                     x2 - pad, y2 - pad,
                                                     outline=HINT_RING,
                                                     width=3)

                piece = game.get_piece(r, c)
                if piece and piece not in ('  ', ' '):
                    cx, cy = x1 + cs // 2, y1 + cs // 2
                    if isinstance(game, ChessGame):
                        if len(piece) >= 2:
                            draw_chess_piece(self.canvas, cx, cy,
                                             piece[1], piece[0])
                    elif isinstance(game, CheckersGame):
                        draw_checker(self.canvas, cx, cy, piece, piece[0].lower())
                    elif isinstance(game, TicTacToeGame):
                        self._draw_xo(cx, cy, piece, cs)

    def _draw_xo(self, cx, cy, sym, cs):
        pad = cs // 4
        w = max(5, cs // 18)
        if sym == 'X':
            col = '#e05c5c'
            self.canvas.create_line(cx - pad, cy - pad, cx + pad, cy + pad,
                                    fill=col, width=w, capstyle='round')
            self.canvas.create_line(cx + pad, cy - pad, cx - pad, cy + pad,
                                    fill=col, width=w, capstyle='round')
        else:
            col = '#5c9ce0'
            self.canvas.create_oval(cx - pad, cy - pad, cx + pad, cy + pad,
                                    outline=col, width=w)

    def refresh(self):
        game = self.game
        over = game.is_over()
        self.check_lbl.configure(text='')
        if over:
            self._handle_game_over(game)
            return

        if isinstance(game, TicTacToeGame):
            who = 'Вы (X)' if game.side_to_move == self.color else 'Бот (O)'
            status = f'Ход: {who}'
        else:
            turn = 'Белые' if game.side_to_move == 'w' else 'Чёрные'
            status = f'Ход: {turn}'
            if isinstance(game, ChessGame) and game.in_check(game.side_to_move):
                who = 'ВАС' if game.side_to_move == self.color else 'БОТА'
                self.check_lbl.configure(text=f'ВНИМАНИЕ: ШАХ {who}!')
                status += '  —  ШАХ'

        self.status_lbl.configure(text=status)
        self.bot_lbl.configure(
            text=f'Бот: {self.bot.name if self.bot else "-"}\n'
                 f'Сложность: {self.bot_level} / 5')
        self._draw_board()

        if game.side_to_move != self.color and not self._bot_scheduled:
            self._bot_scheduled = True
            self.root.after(650, self.bot_move)

    def _handle_game_over(self, game):
        self.status_lbl.configure(text='Партия окончена')
        self.check_lbl.configure(text='')
        self._draw_board()

        if isinstance(game, ChessGame):
            if game.is_checkmate(game.side_to_move):
                winner = 'b' if game.side_to_move == 'w' else 'w'
                if winner == self.color:
                    self.show_game_over('ВЫ ПОБЕДИЛИ!', 'Вы поставили шах и мат.')
                else:
                    self.show_game_over('ВЫ ПРОИГРАЛИ', 'Бот поставил шах и мат.')
            elif game.is_stalemate(game.side_to_move):
                self.show_game_over('НИЧЬЯ', 'Пат — ходов нет, но король не под шахом.')
            else:
                self.show_game_over('КОНЕЦ ПАРТИИ', 'Игра завершена.')
        elif isinstance(game, CheckersGame):
            w = game.winner()
            if w == 'draw':
                self.show_game_over('НИЧЬЯ', 'Игра закончилась вничью.')
            elif w == self.color:
                self.show_game_over('ВЫ ПОБЕДИЛИ!', 'Вы обыграли бота в шашки.')
            else:
                self.show_game_over('ВЫ ПРОИГРАЛИ', f'Бот {self.bot.name} победил.')
        else:  # TicTacToe
            w = game.winner()
            if w == 'draw':
                self.show_game_over('НИЧЬЯ', 'Ничья в крестиках-ноликах.')
            elif w == self.color:
                self.show_game_over('ВЫ ПОБЕДИЛИ!', 'Вы выиграли в крестиках-ноликах.')
            else:
                self.show_game_over('ВЫ ПРОИГРАЛИ', f'Бот {self.bot.name} победил.')

    # ==================== КЛИКИ ====================
    def on_click(self, event):
        game = self.game
        if not game or game.is_over():
            return
        if game.side_to_move != self.color:
            return
        cs = self.cell_size
        sc = event.x // cs
        sr = event.y // cs
        if not (0 <= sr < self.board_size and 0 <= sc < self.board_size):
            return
        r, c = self._logical_from_screen(sr, sc)
        piece = game.get_piece(r, c)

        # Крестики-нолики: просто ставим знак в пустую клетку
        if isinstance(game, TicTacToeGame):
            if piece == ' ':
                self.make_human_move((r, c))
            return

        if self.selected is None:
            if piece and piece not in ('  ', ' ') and piece[0] == self.color:
                self.selected = (r, c)
                self.legal = [m for m in game.legal_moves(self.color)
                              if m[0] == (r, c)]
                self.refresh()
        else:
            if (r, c) == self.selected:
                self.selected = None
                self.legal = []
                self.refresh()
                return
            move = None
            for m in self.legal:
                if isinstance(game, CheckersGame):
                    dest = m[1][-1]
                else:
                    dest = m[1]
                if dest == (r, c):
                    move = m
                    break
            if move:
                self.make_human_move(move)
            else:
                if piece and piece not in ('  ', ' ') and piece[0] == self.color:
                    self.selected = (r, c)
                    self.legal = [m for m in game.legal_moves(self.color)
                                  if m[0] == (r, c)]
                else:
                    self.selected = None
                    self.legal = []
                self.refresh()

    def make_human_move(self, move):
        game = self.game
        info = game.apply(move)
        if not isinstance(game, TicTacToeGame):
            game.side_to_move = 'b' if game.side_to_move == 'w' else 'w'
        self.selected = None
        self.legal = []
        self._bot_scheduled = False
        self.refresh()

    def bot_move(self):
        self._bot_scheduled = False
        game = self.game
        if not game or game.is_over():
            return
        if game.side_to_move == self.color:
            return
        move = self.bot.get_move(game)
        if move:
            info = game.apply(move)
            if not isinstance(game, TicTacToeGame):
                game.side_to_move = 'b' if game.side_to_move == 'w' else 'w'
        self.refresh()

    def force_bot_move(self):
        if (self.game and not self.game.is_over()
                and self.game.side_to_move != self.color):
            self.bot_move()


if __name__ == '__main__':
    root = tk.Tk()
    app = GameApp(root)
    root.mainloop()
