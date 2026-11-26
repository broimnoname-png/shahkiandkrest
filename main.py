# -*- coding: utf-8 -*-
"""Шахматы и шашки против 5 ботов (Kivy, собирается в .apk для Android)."""
import kivy

kivy.require("2.1.0")
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.gridlayout import GridLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle
from kivy.core.window import Window
from kivy.clock import Clock

from games import ChessGame, CheckersGame
from ai import make_bot, BOT_NAMES

Window.clearcolor = (0.10, 0.10, 0.12, 1)

# Unicode-символы шахматных фигур
CHESS_UNICODE = {
    'WK': '\u2654', 'WQ': '\u2655', 'WR': '\u2656', 'WB': '\u2657', 'WN': '\u2658', 'WP': '\u2659',
    'BK': '\u265A', 'BQ': '\u265B', 'BR': '\u265C', 'BB': '\u265D', 'BN': '\u265E', 'BP': '\u265F',
}

CHECKERS_SYM = {'w': '\u26AA', 'W': '\u25CF\u25CB', 'b': '\u26AB', 'B': '\u25CB\u25CF'}


class BoardGrid(GridLayout):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.cols = 8
        self.app = app
        self.cells = [[None] * 8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                light = (r + c) % 2 == 0
                bg = (0.92, 0.86, 0.72, 1) if light else (0.62, 0.42, 0.28, 1)
                btn = Button(text='', font_size='26sp', background_normal='',
                             background_color=bg, color=(0, 0, 0, 1))
                btn.bind(on_release=lambda inst, rr=r, cc=c: app.cell_pressed(rr, cc))
                self.cells[r][c] = btn
                self.add_widget(btn)

    def refresh(self, selected=None, legal=None):
        game = self.app.game
        legal = legal or []
        legal_dest = {(m[1][-1][0], m[1][-1][1]) for m in legal} if legal else set()
        for r in range(8):
            for c in range(8):
                btn = self.cells[r][c]
                light = (r + c) % 2 == 0
                base = (0.92, 0.86, 0.72, 1) if light else (0.62, 0.42, 0.28, 1)
                if (r, c) == selected:
                    base = (0.95, 0.95, 0.4, 1)
                elif (r, c) in legal_dest:
                    base = (0.4, 0.85, 0.4, 1)
                btn.background_color = base
                piece = game.get_piece(r, c)
                btn.text = ''
                if not piece:
                    continue
                if isinstance(game, ChessGame):
                    btn.text = CHESS_UNICODE.get(piece, '?')
                    btn.color = (0.95, 0.95, 0.95, 1) if piece[0] == 'w' else (0.1, 0.1, 0.1, 1)
                else:
                    btn.text = CHECKERS_SYM.get(piece, '?')
                    btn.color = (0.95, 0.9, 0.9, 1) if piece[0] == 'w' else (0.1, 0.1, 0.1, 1)


class MenuScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        layout = BoxLayout(orientation='vertical', spacing=12, padding=30)

        title = Label(text='Шахматы и Шашки', font_size='34sp', bold=True, color=(1, 1, 1, 1),
                      size_hint=(1, 0.25))
        layout.add_widget(title)

        # Выбор игры
        self.game_btns = BoxLayout(orientation='horizontal', size_hint=(1, 0.12), spacing=10)
        self.btn_chess = Button(text='Шахматы', font_size='20sp', background_color=(0.3, 0.6, 1, 1))
        self.btn_checkers = Button(text='Шашки', font_size='20sp', background_color=(0.7, 0.4, 1, 1))
        self.btn_chess.bind(on_release=lambda x: self.pick_game('chess'))
        self.btn_checkers.bind(on_release=lambda x: self.pick_game('checkers'))
        self.game_btns.add_widget(self.btn_chess)
        self.game_btns.add_widget(self.btn_checkers)
        layout.add_widget(self.game_btns)

        # Цвет
        self.color = 'w'
        color_box = BoxLayout(orientation='horizontal', size_hint=(1, 0.12), spacing=10)
        Label(text='Вы играете за:', font_size='18sp', color=(1, 1, 1, 1), size_hint=(0.4, 1))
        self.btn_white = Button(text='Белые', font_size='18sp', background_color=(0.8, 0.8, 0.8, 1))
        self.btn_black = Button(text='Чёрные', font_size='18sp', background_color=(0.3, 0.3, 0.3, 1))
        self.btn_white.bind(on_release=lambda x: self.pick_color('w'))
        self.btn_black.bind(on_release=lambda x: self.pick_color('b'))
        color_box.add_widget(Label(text='', size_hint=(0.4, 1)))
        color_box.add_widget(self.btn_white)
        color_box.add_widget(self.btn_black)
        layout.add_widget(color_box)

        # Сложность бота
        lay_lvl = BoxLayout(orientation='vertical', spacing=6, size_hint=(1, 0.25))
        lay_lvl.add_widget(Label(text='Сложность бота:', font_size='20sp', color=(1, 1, 1, 1), size_hint=(1, 0.4)))
        levels = BoxLayout(orientation='horizontal', spacing=8, size_hint=(1, 0.6))
        self.lvl_buttons = []
        for i in range(1, 6):
            b = Button(text=str(i), font_size='20sp', background_color=(0.25, 0.55, 0.35, 1))
            b.bind(on_release=lambda x, lvl=i: self.pick_level(lvl))
            self.lvl_buttons.append(b)
            levels.add_widget(b)
        lay_lvl.add_widget(levels)
        layout.add_widget(lay_lvl)

        self.info = Label(text='Игра не выбрана', font_size='18sp', color=(0.8, 0.8, 0.8, 1),
                          size_hint=(1, 0.18))
        layout.add_widget(self.info)

        btn_start = Button(text='Новая игра', font_size='24sp', bold=True,
                           background_color=(0.2, 0.7, 0.3, 1), size_hint=(1, 0.18))
        btn_start.bind(on_release=lambda x: self.start_game())
        layout.add_widget(btn_start)

        self.add_widget(layout)

    def pick_game(self, kind):
        self.app.game_kind = kind
        self.btn_chess.background_color = (0.3, 0.6, 1, 1) if kind == 'chess' else (0.15, 0.3, 0.5, 1)
        self.btn_checkers.background_color = (0.7, 0.4, 1, 1) if kind == 'checkers' else (0.35, 0.2, 0.5, 1)
        self._refresh_info()

    def pick_color(self, color):
        self.color = color
        self.btn_white.background_color = (0.8, 0.8, 0.8, 1) if color == 'w' else (0.4, 0.4, 0.4, 1)
        self.btn_black.background_color = (0.3, 0.3, 0.3, 1) if color == 'b' else (0.4, 0.4, 0.4, 1)
        self._refresh_info()

    def pick_level(self, lvl):
        self.app.bot_level = lvl
        for i, b in enumerate(self.lvl_buttons, 1):
            b.background_color = (0.3, 0.7, 0.4, 1) if i == lvl else (0.25, 0.55, 0.35, 1)
        self._refresh_info()

    def _refresh_info(self):
        kind = getattr(self.app, 'game_kind', None)
        lvl = getattr(self.app, 'bot_level', 1)
        if kind:
            self.info.text = f"{'Шахматы' if kind == 'chess' else 'Шашки'}  |  " \
                             f"Вы за {'белыми' if self.color == 'w' else 'чёрными'}  |  " \
                             f"Бот: {BOT_NAMES.get(lvl, '?')} (уровень {lvl})"
        else:
            self.info.text = 'Выберите игру'

    def start_game(self):
        if not getattr(self.app, 'game_kind', None):
            self._show('Ошибка', 'Сначала выберите игру!')
            return
        self.app.start_new_game()

    def _show(self, title, text):
        pop = Popup(title=title, content=Label(text=text),
                    size_hint=(0.8, 0.4))
        pop.open()


class GameScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        self.root_layout = BoxLayout(orientation='horizontal')
        self.board = BoardGrid(app)
        self.root_layout.add_widget(self.board)

        self.side_panel = BoxLayout(orientation='vertical', size_hint_x=0.32, spacing=8, padding=10)
        self.lbl_status = Label(text='', font_size='18sp', color=(1, 1, 1, 1), size_hint=(1, 0.15), halign='center', valign='middle')
        self.lbl_status.bind(size=self.lbl_status.setter('text_size'))
        self.lbl_move = Label(text='', font_size='16sp', color=(0.9, 0.9, 0.9, 1), size_hint=(1, 0.12), halign='center', valign='middle')
        self.lbl_move.bind(size=self.lbl_move.setter('text_size'))

        btn_new = Button(text='Новая игра', font_size='18sp', background_color=(0.2, 0.7, 0.3, 1),
                         size_hint=(1, 0.12))
        btn_new.bind(on_release=lambda x: app.go_menu())
        btn_undo = Button(text='Ход бота (пропуск)', font_size='16sp',
                          background_color=(0.7, 0.5, 0.2, 1), size_hint=(1, 0.12))
        btn_undo.bind(on_release=lambda x: app.force_bot_move())

        self.side_panel.add_widget(self.lbl_status)
        self.side_panel.add_widget(self.lbl_move)
        self.side_panel.add_widget(Label(text='', size_hint=(1, 0.08)))
        self.side_panel.add_widget(btn_new)
        self.side_panel.add_widget(btn_undo)

        self.root_layout.add_widget(self.side_panel)
        self.add_widget(self.root_layout)

    def on_pre_enter(self):
        self.app.update_ui()


class ChessCheckersApp(App):
    def build(self):
        self.game_kind = 'chess'
        self.color = 'w'
        self.bot_level = 1
        self.game = None
        self.bot = None
        self.selected = None
        self.legal = []

        sm = ScreenManager()
        self.menu = MenuScreen(self)
        self.game_screen = GameScreen(self)
        sm.add_widget(self.menu)
        sm.add_widget(self.game_screen)
        self.sm = sm
        return sm

    def start_new_game(self):
        if self.game_kind == 'chess':
            self.game = ChessGame()
        else:
            self.game = CheckersGame()
        self.side_to_move = self.game.side_to_move
        self.bot = make_bot(self.bot_level)
        self.selected = None
        self.legal = []
        self.game.screen_callback = lambda: self.update_ui()
        self.sm.current = 'game'
        self.update_ui()
        # Если бот ходит первым
        if self.game.side_to_move != self.color:
            Clock.schedule_once(lambda dt: self.bot_move(), 0.8)

    def go_menu(self):
        self.sm.current = 'menu'

    def update_ui(self):
        if not self.game:
            return
        game = self.game
        turn = 'Белые' if game.side_to_move == 'w' else 'Чёрные'
        over = game.is_over()
        if over:
            w = game.winner()
            if w == 'draw':
                status = 'Ничья!'
            else:
                status = f'Победа {"белых" if w == "w" else "чёрных"}!'
        else:
            status = f'Ход: {turn}'
        self.game_screen.lbl_status.text = status
        self.game_screen.lbl_move.text = f"Бот: {self.bot.name if self.bot else '-'}"

        # Если сейчас ходит бот — делаем ход автоматически
        if not over and game.side_to_move != self.color:
            Clock.unschedule(self.bot_move)
            Clock.schedule_once(lambda dt: self.bot_move(), 0.7)

        self.board.refresh(selected=self.selected, legal=self.legal)

    def cell_pressed(self, r, c):
        game = self.game
        if not game or game.is_over():
            return
        # Ходит только человек
        if game.side_to_move != self.color:
            return
        piece = game.get_piece(r, c)
        if self.selected is None:
            if piece != '  ' and piece[0] == self.color:
                self.selected = (r, c)
                self.legal = [m for m in game.legal_moves(self.color)
                              if m[0] == (r, c)]
                self.board.refresh(selected=self.selected, legal=self.legal)
        else:
            if (r, c) == self.selected:
                self.selected = None
                self.legal = []
                self.board.refresh()
                return
            # Пытаемся сходить
            move = None
            for m in game.legal_moves(self.color):
                dest = m[1][-1] if isinstance(game, CheckersGame) else m[1]
                if dest == (r, c):
                    move = m
                    break
            if move:
                self.make_human_move(move)
            else:
                # Выбрана другая своя фигура
                if piece != '  ' and piece[0] == self.color:
                    self.selected = (r, c)
                    self.legal = [m for m in game.legal_moves(self.color)
                                  if m[0] == (r, c)]
                else:
                    self.selected = None
                    self.legal = []
                self.board.refresh(selected=self.selected, legal=self.legal)

    def make_human_move(self, move):
        game = self.game
        info = game.apply(move)
        # Меняем сторону
        game.side_to_move = 'b' if game.side_to_move == 'w' else 'w'
        self.selected = None
        self.legal = []
        self.update_ui()

    def bot_move(self):
        game = self.game
        if not game or game.is_over():
            return
        if game.side_to_move == self.color:
            return
        move = self.bot.get_move(game)
        if move:
            info = game.apply(move)
            game.side_to_move = 'b' if game.side_to_move == 'w' else 'w'
        self.update_ui()

    def force_bot_move(self):
        self.bot_move()


if __name__ == '__main__':
    ChessCheckersApp().run()
