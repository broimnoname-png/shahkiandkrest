# -*- coding: utf-8 -*-
"""Логика шахмат и шашек (доска, ходы, оценка позиции)."""
from copy import deepcopy

INF = 10 ** 9

PIECE_VALUES = {'P': 100, 'N': 320, 'B': 330, 'R': 500, 'Q': 900, 'K': 20000}


class Game:
    """Базовый класс игры. Интерфейс для бота и интерфейса."""

    side_to_move = 'w'   # 'w' или 'b'

    def copy(self):
        return deepcopy(self)

    def get_piece(self, r, c):
        raise NotImplementedError

    def legal_moves(self, side):
        raise NotImplementedError

    def apply(self, move):
        raise NotImplementedError

    def undo(self, move, info=None):
        raise NotImplementedError

    def is_over(self):
        raise NotImplementedError

    def evaluate(self, side):
        raise NotImplementedError

    def winner(self):
        """'w' / 'b' / 'draw' / None если игра продолжается."""
        raise NotImplementedError


# ---------------------------------------------------------------------------
# ШАХМАТЫ
# ---------------------------------------------------------------------------

# Фигуры: буква цвета ('w'/'b') + тип ('P','N','B','R','Q','K'). Пусто = '  '.
CHESS_SETUP = [
    ['bR', 'bN', 'bB', 'bQ', 'bK', 'bB', 'bN', 'bR'],
    ['bP', 'bP', 'bP', 'bP', 'bP', 'bP', 'bP', 'bP'],
    ['  ', '  ', '  ', '  ', '  ', '  ', '  ', '  '],
    ['  ', '  ', '  ', '  ', '  ', '  ', '  ', '  '],
    ['  ', '  ', '  ', '  ', '  ', '  ', '  ', '  '],
    ['  ', '  ', '  ', '  ', '  ', '  ', '  ', '  '],
    ['wP', 'wP', 'wP', 'wP', 'wP', 'wP', 'wP', 'wP'],
    ['wR', 'wN', 'wB', 'wQ', 'wK', 'wB', 'wN', 'wR'],
]

KNIGHT_DIRS = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
               (1, -2), (1, 2), (2, -1), (2, 1)]
KING_DIRS = [(-1, -1), (-1, 0), (-1, 1),
             (0, -1),           (0, 1),
             (1, -1),  (1, 0),  (1, 1)]
BISHOP_DIRS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
ROOK_DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
QUEEN_DIRS = BISHOP_DIRS + ROOK_DIRS

SLIDERS = {'B': BISHOP_DIRS, 'R': ROOK_DIRS, 'Q': QUEEN_DIRS}


class ChessGame(Game):
    side_to_move = 'w'

    def __init__(self):
        self.board = [row[:] for row in CHESS_SETUP]
        self.side_to_move = 'w'
        self.halfmove = 0
        self.en_passant = None
        self.castling = {'K': True, 'Q': True, 'k': True, 'q': True}
        self._last_move = None

    def copy(self):
        g = ChessGame()
        g.board = [row[:] for row in self.board]
        g.side_to_move = self.side_to_move
        g.halfmove = self.halfmove
        g.en_passant = self.en_passant
        g.castling = dict(self.castling)
        g._last_move = self._last_move
        return g

    def get_piece(self, r, c):
        if 0 <= r < 8 and 0 <= c < 8:
            return self.board[r][c]
        return '  '

    def _pseudo_moves(self, side):
        moves = []
        opp = 'b' if side == 'w' else 'w'
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p == '  ' or p[0] != side:
                    continue
                t = p[1]
                if t == 'P':
                    direction = -1 if side == 'w' else 1
                    start_row = 6 if side == 'w' else 1
                    promo_row = 0 if side == 'w' else 7
                    # Одно вперёд
                    nr = r + direction
                    if 0 <= nr < 8 and self.board[nr][c] == '  ':
                        if nr == promo_row:
                            moves.append(((r, c), (nr, c), 'Q'))
                        else:
                            moves.append(((r, c), (nr, c)))
                        # Два вперёд с начальной позиции
                        if r == start_row:
                            nr2 = r + 2 * direction
                            if 0 <= nr2 < 8 and self.board[nr2][c] == '  ':
                                moves.append(((r, c), (nr2, c)))
                    # Взятия по диагонали
                    for dc in (-1, 1):
                        nc = c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            tgt = self.board[nr][nc]
                            if tgt != '  ' and tgt[0] == opp:
                                if nr == promo_row:
                                    moves.append(((r, c), (nr, nc), 'Q'))
                                else:
                                    moves.append(((r, c), (nr, nc)))
                            if self.en_passant == (nr, nc):
                                moves.append(((r, c), (nr, nc), 'EP'))
                elif t == 'N':
                    for dr, dc in KNIGHT_DIRS:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            tgt = self.board[nr][nc]
                            if tgt == '  ' or tgt[0] == opp:
                                moves.append(((r, c), (nr, nc)))
                elif t == 'K':
                    for dr, dc in KING_DIRS:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            tgt = self.board[nr][nc]
                            if tgt == '  ' or tgt[0] == opp:
                                moves.append(((r, c), (nr, nc)))
                elif t in SLIDERS:
                    for dr, dc in SLIDERS[t]:
                        nr, nc = r + dr, c + dc
                        while 0 <= nr < 8 and 0 <= nc < 8:
                            tgt = self.board[nr][nc]
                            if tgt == '  ':
                                moves.append(((r, c), (nr, nc)))
                            elif tgt[0] == opp:
                                moves.append(((r, c), (nr, nc)))
                                break
                            else:
                                break
                            nr += dr
                            nc += dc
        return moves

    def _find_king(self, side):
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == side + 'K':
                    return r, c
        return None

    def _attacked(self, r, c, by_side):
        """Проверяет, бьёт ли сторона by_side поле (r,c)."""
        # Пешки: белая пешка на (r+1, c±1) бьёт вверх на (r, c)
        #        чёрная пешка на (r-1, c±1) бьёт вниз на (r, c)
        pawn_src_row = r + 1 if by_side == 'w' else r - 1
        for dc in (-1, 1):
            nr, nc = pawn_src_row, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                if self.board[nr][nc] == by_side + 'P':
                    return True
        # Конь / Король
        for dr, dc in KNIGHT_DIRS + KING_DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                p = self.board[nr][nc]
                if p != '  ' and p[0] == by_side:
                    t = p[1]
                    if (dr, dc) in KNIGHT_DIRS and t == 'N':
                        return True
                    if (dr, dc) in KING_DIRS and t == 'K':
                        return True
        # Ладьи / Ферзи по прямым
        for dr, dc in ROOK_DIRS:
            nr, nc = r + dr, c + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                p = self.board[nr][nc]
                if p != '  ':
                    if p[0] == by_side and p[1] in ('R', 'Q'):
                        return True
                    break
                nr += dr
                nc += dc
        # Слоны / Ферзи по диагоналям
        for dr, dc in BISHOP_DIRS:
            nr, nc = r + dr, c + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                p = self.board[nr][nc]
                if p != '  ':
                    if p[0] == by_side and p[1] in ('B', 'Q'):
                        return True
                    break
                nr += dr
                nc += dc
        return False

    def _in_check(self, side):
        k = self._find_king(side)
        if not k:
            return True
        opp = 'b' if side == 'w' else 'w'
        return self._attacked(k[0], k[1], opp)

    def in_check(self, side):
        return self._in_check(side)

    def is_checkmate(self, side):
        return self._in_check(side) and len(self.legal_moves(side)) == 0

    def is_stalemate(self, side):
        return not self._in_check(side) and len(self.legal_moves(side)) == 0

    def legal_moves(self, side):
        moves = self._pseudo_moves(side)
        legal = []
        for m in moves:
            info = self.apply(m)
            ok = not self._in_check(side)
            self.undo(m, info)
            if ok:
                legal.append(m)
        return legal

    def apply(self, move):
        (r1, c1), (r2, c2) = move[0], move[1]
        promo = move[2] if len(move) > 2 else None
        piece = self.board[r1][c1]
        captured = self.board[r2][c2]
        ep = False
        if promo == 'EP':
            ep = True
            captured_row = r2 + (1 if piece[0] == 'w' else -1)
            captured = self.board[captured_row][c2]
            self.board[captured_row][c2] = '  '
        if promo and promo != 'EP':
            self.board[r2][c2] = piece[0] + promo  # 'w'+'Q' = 'wQ'
        else:
            self.board[r2][c2] = piece
        self.board[r1][c1] = '  '
        self._last_move = move
        return {'captured': captured, 'ep': ep, 'ep_pos': (captured_row, c2) if ep else None,
                'from': (r1, c1), 'to': (r2, c2), 'piece': piece}

    def undo(self, move, info=None):
        info = info or {}
        (r1, c1), (r2, c2) = move[0], move[1]
        piece = info['piece']
        captured = info['captured']
        self.board[r1][c1] = piece
        self.board[r2][c2] = captured
        if info['ep']:
            self.board[info['ep_pos'][0]][info['ep_pos'][1]] = captured
            self.board[r2][c2] = '  '
        self._last_move = None

    def is_over(self):
        return len(self.legal_moves(self.side_to_move)) == 0

    def evaluate(self, side):
        score = 0
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p == '  ':
                    continue
                val = PIECE_VALUES.get(p[1], 0)
                score += val if p[0] == side else -val
        return score

    def winner(self):
        if not self.is_over():
            return None
        if self._in_check(self.side_to_move):
            return 'b' if self.side_to_move == 'w' else 'w'
        return 'draw'


# ---------------------------------------------------------------------------
# ШАШКИ (русские, упрощённые: обязательная взятка, дамки ходят по диагонали)
# ---------------------------------------------------------------------------

CHECKERS_SETUP = [['  '] * 8 for _ in range(8)]
for r in range(3):
    for c in range(8):
        if (r + c) % 2 == 1:
            CHECKERS_SETUP[r][c] = 'b'
for r in range(5, 8):
    for c in range(8):
        if (r + c) % 2 == 1:
            CHECKERS_SETUP[r][c] = 'w'


class CheckersGame(Game):
    side_to_move = 'w'

    def __init__(self):
        self.board = [row[:] for row in CHECKERS_SETUP]
        self.side_to_move = 'w'
        self._last_move = None

    def copy(self):
        g = CheckersGame()
        g.board = [row[:] for row in self.board]
        g.side_to_move = self.side_to_move
        g._last_move = self._last_move
        return g

    def get_piece(self, r, c):
        if 0 <= r < 8 and 0 <= c < 8:
            return self.board[r][c]
        return '  '

    def _opponent(self, side):
        return 'b' if side == 'w' else 'w'

    def _is_dark(self, r, c):
        return (r + c) % 2 == 1

    def _generate_captures(self, side, r, c, captured_so_far, path):
        """Рекурсивно генерирует все цепочки взятий для фигуры в (r,c)."""
        results = []
        p = self.board[r][c]
        is_king = (p == 'W' or p == 'B')
        # По русским правилам: и простая шашка, и дамка БЬЮТ в 4 направлениях
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        opp = self._opponent(side)
        found = False
        for dr, dc in directions:
            mr, mc = r + dr, c + dc          # сосед (противник)
            lr, lc = r + 2 * dr, c + 2 * dc  # landing
            if not (0 <= lr < 8 and 0 <= lc < 8 and 0 <= mr < 8 and 0 <= mc < 8):
                continue
            mid = self.board[mr][mc]
            tgt = self.board[lr][lc]
            if mid == '  ' or mid[0] != opp:
                continue
            if tgt != '  ':
                continue
            if (mr, mc) in captured_so_far:
                continue
            found = True
            # Совершаем взятие
            self.board[r][c] = '  '
            self.board[mr][mc] = '  '
            self.board[lr][lc] = p
            new_captured = captured_so_far | {(mr, mc)}
            # Продолжаем взятие с новой позиции (даже если стала дамкой — в русском шашках
            # взятие продолжается, но дамка при проходе через последнюю строку не превращается
            # до конца хода; здесь упрощённо не превращаем внутри цепочки)
            sub = self._generate_captures(side, lr, lc, new_captured, path + [(lr, lc)])
            if sub:
                results.extend(sub)
            else:
                results.append(path + [(lr, lc)])
            # Отмена
            self.board[r][c] = p
            self.board[mr][mc] = mid
            self.board[lr][lc] = '  '
        if not found and path:
            results.append(path)
        return results

    def _all_capture_paths(self, side):
        paths = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p == '  ' or p[0] != side:
                    continue
                sub = self._generate_captures(side, r, c, set(), [])
                for path in sub:
                    if len(path) >= 1:
                        paths.append(((r, c), path))
        return paths

    def _simple_moves(self, side):
        moves = []
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p == '  ' or p[0] != side:
                    continue
                is_king = (p == 'W' or p == 'B')
                dirs = directions if is_king else (
                    [(-1, -1), (-1, 1)] if side == 'w' else [(1, -1), (1, 1)]
                )
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8 and self.board[nr][nc] == '  ':
                        moves.append(((r, c), [(nr, nc)]))
        return moves

    def legal_moves(self, side):
        capture_paths = self._all_capture_paths(side)
        if capture_paths:
            return capture_paths
        return self._simple_moves(side)

    def apply(self, move):
        (r1, c1), path = move[0], move[1]
        piece = self.board[r1][c1]
        captured = []
        prev_r, prev_c = r1, c1
        for (mr, mc) in path:
            # средняя клетка между prev и landing
            dr = mr - prev_r
            dc = mc - prev_c
            mid_r = prev_r + dr // 2 if abs(dr) == 2 else None
            mid_c = prev_c + dc // 2 if abs(dc) == 2 else None
            if mid_r is not None and mid_c is not None:
                mid = self.board[mid_r][mid_c]
                if mid != '  ':
                    captured.append((mid_r, mid_c, mid))  # сохраняем саму фигуру
                    self.board[mid_r][mid_c] = '  '
            self.board[prev_r][prev_c] = '  '
            self.board[mr][mc] = piece
            prev_r, prev_c = mr, mc
        # Превращение в дамку на последней горизонтали (русские шашки: только в конце хода)
        last_r, last_c = prev_r, prev_c
        promoted = False
        if piece == 'w' and last_r == 0:
            self.board[last_r][last_c] = 'W'
            promoted = True
        elif piece == 'b' and last_r == 7:
            self.board[last_r][last_c] = 'B'
            promoted = True
        self._last_move = move
        return {'captured': captured, 'promoted': promoted,
                'from': (r1, c1), 'to': (last_r, last_c), 'piece': piece}

    def undo(self, move, info=None):
        info = info or {}
        (r1, c1), path = move[0], move[1]
        piece = info.get('piece', 'w' if self.side_to_move == 'w' else 'b')
        last_r, last_c = path[-1]
        self.board[r1][c1] = piece
        self.board[last_r][last_c] = '  '
        # Восстанавливаем съеденные фигуры (сохраняем оригинал: дамка или шашка)
        for item in info.get('captured', []):
            if len(item) == 3:
                mr, mc, orig_piece = item
                self.board[mr][mc] = orig_piece
            else:
                mr, mc = item
                self.board[mr][mc] = self._opponent(self.side_to_move)

    def is_over(self):
        return len(self.legal_moves(self.side_to_move)) == 0

    def evaluate(self, side):
        score = 0
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p == '  ':
                    continue
                val = 100 if p in ('w', 'b') else 200
                score += val if p[0] == side else -val
        return score

    def winner(self):
        if not self.is_over():
            return None
        # Нет ходов у стороны, которая должна ходить -> она проиграла
        return 'b' if self.side_to_move == 'w' else 'w'


# ---------------------------------------------------------------------------
# КРЕСТИКИ-НОЛИКИ 3x3
# ---------------------------------------------------------------------------

class TicTacToeGame:
    """Крестики-нолики. side_to_move = 'X' или 'O'. Пусто = ' '."""
    side_to_move = 'X'

    def __init__(self):
        self.board = [' '] * 9
        self.side_to_move = 'X'

    def copy(self):
        g = TicTacToeGame()
        g.board = self.board[:]
        g.side_to_move = self.side_to_move
        return g

    def get_piece(self, r, c):
        if 0 <= r < 3 and 0 <= c < 3:
            return self.board[r * 3 + c]
        return ' '

    def legal_moves(self, side):
        return [(r, c) for r in range(3) for c in range(3)
                if self.board[r * 3 + c] == ' ']

    def apply(self, move):
        r, c = move
        piece = self.side_to_move
        self.board[r * 3 + c] = piece
        self.side_to_move = 'O' if piece == 'X' else 'X'
        return {'from': (r, c), 'piece': piece}

    def undo(self, move, info=None):
        r, c = move
        self.board[r * 3 + c] = ' '
        self.side_to_move = 'O' if self.side_to_move == 'X' else 'X'

    def _winning_line(self):
        lines = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6],
        ]
        for line in lines:
            a, b, c = line
            if self.board[a] == self.board[b] == self.board[c] != ' ':
                return line
        return None

    def is_over(self):
        if self._winning_line() is not None:
            return True
        return ' ' not in self.board

    def winner(self):
        line = self._winning_line()
        if line:
            return self.board[line[0]]
        return 'draw'

    def evaluate(self, side):
        w = self.winner()
        if w == side:
            return 10
        if w in ('X', 'O'):
            return -10
        return 0
