# -*- coding: utf-8 -*-
"""ИИ-боты для шахмат и шашек (5 уровней сложности)."""
import random

BOT_NAMES = {
    1: "Новичок",
    2: "Любитель",
    3: "Средний",
    4: "Мастер",
    5: "Гроссмейстер",
}

# Оценка фигур для шахмат (очки)
PIECE_VALUES = {
    'P': 100,
    'N': 320,
    'B': 330,
    'R': 500,
    'Q': 900,
    'K': 20000,
}

INF = 10 ** 9


def make_bot(level, kind='chess'):
    """Создать бота по уровню сложности 1..5 и виду игры."""
    if kind == 'tictactoe':
        return TicTacToeBot(level)
    if level == 1:
        return RandomBot(1)
    if level == 2:
        return GreedyBot(2)
    if level == 3:
        return MinimaxBot(3, depth=2)
    if level == 4:
        return MinimaxBot(4, depth=3)
    return MinimaxBot(5, depth=4)


class Bot:
    def __init__(self, level, name=None):
        self.level = level
        self.name = name or BOT_NAMES.get(level, "Бот")

    def get_move(self, game):
        raise NotImplementedError


class RandomBot(Bot):
    """Уровень 1 — полностью случайный ход."""

    def get_move(self, game):
        moves = game.legal_moves(game.side_to_move)
        return random.choice(moves) if moves else None


class GreedyBot(Bot):
    """Уровень 2 — жадный: выбирает ход с наилучшим материальным итогом."""

    def get_move(self, game):
        side = game.side_to_move
        moves = game.legal_moves(side)
        if not moves:
            return None
        best_score = -INF
        best_moves = []
        for m in moves:
            game.apply(m)
            score = game.evaluate(side)
            game.undo(m, None)
            if score > best_score:
                best_score = score
                best_moves = [m]
            elif score == best_score:
                best_moves.append(m)
        return random.choice(best_moves)


class MinimaxBot(Bot):
    """Уровни 3, 4, 5 — алгоритм минимакс с альфа-бета отсечением."""

    def __init__(self, level, name=None, depth=2):
        super().__init__(level, name)
        self.depth = depth

    def get_move(self, game):
        side = game.side_to_move
        moves = game.legal_moves(side)
        if not moves:
            return None

        best_move = None
        best_value = -INF
        alpha = -INF

        # Сортируем ходы: сначала Capture-ходы (ускоряет отсечение)
        moves = self._order_moves(game, moves)

        for m in moves:
            info = game.apply(m)
            value = self._search(game, self.depth - 1, alpha, INF,
                                 maximizing=(game.side_to_move == side), orig_side=side)
            game.undo(m, info)
            if value > best_value:
                best_value = value
                best_move = m
            alpha = max(alpha, best_value)
        return best_move

    def _search(self, game, depth, alpha, beta, maximizing, orig_side):
        if depth == 0 or game.is_over():
            return game.evaluate(orig_side)

        side = game.side_to_move
        moves = game.legal_moves(side)
        if not moves:
            return game.evaluate(orig_side)

        moves = self._order_moves(game, moves)

        if maximizing:
            value = -INF
            for m in moves:
                info = game.apply(m)
                value = max(value, self._search(game, depth - 1, alpha, beta,
                                                maximizing=(game.side_to_move == orig_side),
                                                orig_side=orig_side))
                game.undo(m, info)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value
        else:
            value = INF
            for m in moves:
                info = game.apply(m)
                value = min(value, self._search(game, depth - 1, alpha, beta,
                                                maximizing=(game.side_to_move == orig_side),
                                                orig_side=orig_side))
                game.undo(m, info)
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value

    @staticmethod
    def _order_moves(game, moves):
        """Простая сортировка: ходы с взятием figure впереди."""
        def dest(m):
            d = m[1]
            return d[-1] if isinstance(d, list) else d

        def capture_score(m):
            (r1, c1) = m[0]
            (r2, c2) = dest(m)
            target = game.get_piece(r2, c2)
            if target and target[0] != game.side_to_move:
                key = target[1].upper() if len(target) > 1 else target[0].upper()
                return PIECE_VALUES.get(key, 100)
            return 0
        return sorted(moves, key=capture_score, reverse=True)


class TicTacToeBot(Bot):
    """Бот для крестиков-ноликов. Уровни 1-5."""
    def __init__(self, level, name=None):
        super().__init__(level, name)

    def get_move(self, game):
        moves = game.legal_moves(game.side_to_move)
        if not moves:
            return None
        if self.level == 1:
            return random.choice(moves)
        if self.level == 2:
            # 50% случайный, 50% минимакс
            if random.random() < 0.5:
                return random.choice(moves)
            return self._minimax_move(game)
        if self.level == 3:
            # 25% случайный, 75% минимакс
            if random.random() < 0.25:
                return random.choice(moves)
            return self._minimax_move(game)
        # Уровни 4 и 5 — полный минимакс
        return self._minimax_move(game)

    def _minimax_move(self, game):
        side = game.side_to_move
        moves = game.legal_moves(side)
        best_score = -INF
        best_moves = []
        for m in moves:
            game.apply(m)
            score = self._minimax(game, depth=8, maximizing=False, orig=side)
            game.undo(m, None)
            if score > best_score:
                best_score = score
                best_moves = [m]
            elif score == best_score:
                best_moves.append(m)
        return random.choice(best_moves) if best_moves else None

    def _minimax(self, game, depth, maximizing, orig):
        if game.is_over() or depth == 0:
            return game.evaluate(orig)
        side = game.side_to_move
        moves = game.legal_moves(side)
        if not moves:
            return game.evaluate(orig)
        if maximizing:
            val = -INF
            for m in moves:
                game.apply(m)
                val = max(val, self._minimax(game, depth - 1, False, orig))
                game.undo(m, None)
            return val
        else:
            val = INF
            for m in moves:
                game.apply(m)
                val = min(val, self._minimax(game, depth - 1, True, orig))
                game.undo(m, None)
            return val
