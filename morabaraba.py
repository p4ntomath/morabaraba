from dataclasses import dataclass, field
import random

EMPTY = 0
ALG1 = 1
ALG2 = 2


def other_player(player):
    return ALG2 if player == ALG1 else ALG1


def player_name(player):
    return "Alg 1" if player == ALG1 else "Alg 2"


def pos_to_str(pos):
    s, i = pos
    return f"S{s},i{i}"


def pos_to_mill_str(pos):
    s, i = pos
    return f"S{s}i{i}"


POSITIONS = [(s, i) for s in range(3) for i in range(8)]

ADJ = {
    # S0
    (0, 0): [(0, 1), (0, 7), (1, 0)],
    (0, 1): [(0, 0), (0, 2), (1, 1)],
    (0, 2): [(0, 1), (0, 3), (1, 2)],
    (0, 3): [(0, 2), (0, 4), (1, 3)],
    (0, 4): [(0, 3), (0, 5), (1, 4)],
    (0, 5): [(0, 4), (0, 6), (1, 5)],
    (0, 6): [(0, 5), (0, 7), (1, 6)],
    (0, 7): [(0, 6), (0, 0), (1, 7)],

    # S1
    (1, 0): [(1, 1), (1, 7), (0, 0), (2, 0)],
    (1, 1): [(1, 0), (1, 2), (0, 1), (2, 1)],
    (1, 2): [(1, 1), (1, 3), (0, 2), (2, 2)],
    (1, 3): [(1, 2), (1, 4), (0, 3), (2, 3)],
    (1, 4): [(1, 3), (1, 5), (0, 4), (2, 4)],
    (1, 5): [(1, 4), (1, 6), (0, 5), (2, 5)],
    (1, 6): [(1, 5), (1, 7), (0, 6), (2, 6)],
    (1, 7): [(1, 6), (1, 0), (0, 7), (2, 7)],

    # S2
    (2, 0): [(2, 1), (2, 7), (1, 0)],
    (2, 1): [(2, 0), (2, 2), (1, 1)],
    (2, 2): [(2, 1), (2, 3), (1, 2)],
    (2, 3): [(2, 2), (2, 4), (1, 3)],
    (2, 4): [(2, 3), (2, 5), (1, 4)],
    (2, 5): [(2, 4), (2, 6), (1, 5)],
    (2, 6): [(2, 5), (2, 7), (1, 6)],
    (2, 7): [(2, 6), (2, 0), (1, 7)],
}

MILLS = [
    # S0
    [(0, 6), (0, 7), (0, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 2), (0, 3), (0, 4)],
    [(0, 4), (0, 5), (0, 6)],

    # S1
    [(1, 6), (1, 7), (1, 0)],
    [(1, 0), (1, 1), (1, 2)],
    [(1, 2), (1, 3), (1, 4)],
    [(1, 4), (1, 5), (1, 6)],

    # S2
    [(2, 6), (2, 7), (2, 0)],
    [(2, 0), (2, 1), (2, 2)],
    [(2, 2), (2, 3), (2, 4)],
    [(2, 4), (2, 5), (2, 6)],

    # Across squares
    [(0, 0), (1, 0), (2, 0)],
    [(0, 1), (1, 1), (2, 1)],
    [(0, 2), (1, 2), (2, 2)],
    [(0, 3), (1, 3), (2, 3)],
    [(0, 4), (1, 4), (2, 4)],
    [(0, 5), (1, 5), (2, 5)],
    [(0, 6), (1, 6), (2, 6)],
    [(0, 7), (1, 7), (2, 7)],
]


@dataclass
class MorabarabaGame:
    pieces_per_player: int
    seed: int | None = None
    board: dict = field(default_factory=lambda: {p: EMPTY for p in POSITIONS})
    log_lines: list[str] = field(default_factory=list)
    placed: dict = field(default_factory=lambda: {ALG1: 0, ALG2: 0})
    pieces_on_board: dict = field(default_factory=lambda: {ALG1: 0, ALG2: 0})
    current_player: int = ALG1
    move_without_capture_count: int = 0

    def __post_init__(self):
        self.rng = random.Random(self.seed)

    def reset(self):
        self.board = {p: EMPTY for p in POSITIONS}
        self.log_lines = []
        self.placed = {ALG1: 0, ALG2: 0}
        self.pieces_on_board = {ALG1: 0, ALG2: 0}
        self.current_player = ALG1
        self.move_without_capture_count = 0

    def in_placement_phase(self):
        return self.placed[ALG1] < self.pieces_per_player or self.placed[ALG2] < self.pieces_per_player

    def is_position_in_mill(self, player, pos):
        for mill in MILLS:
            if pos in mill and all(self.board[p] == player for p in mill):
                return True
        return False

    def mills_containing(self, pos):
        return [mill for mill in MILLS if pos in mill]

    def formed_mill(self, player, pos):
        for mill in self.mills_containing(pos):
            if all(self.board[p] == player for p in mill):
                return mill
        return None

    def legal_placement_moves(self):
        return [p for p in POSITIONS if self.board[p] == EMPTY]

    def legal_movement_moves(self, player):
        moves = []
        for src in POSITIONS:
            if self.board[src] == player:
                for dst in ADJ[src]:
                    if self.board[dst] == EMPTY:
                        moves.append((src, dst))
        return moves

    def removable_pieces(self, player):
        pieces = [p for p in POSITIONS if self.board[p] == player]
        non_mill_pieces = [p for p in pieces if not self.is_position_in_mill(player, p)]
        return non_mill_pieces if non_mill_pieces else pieces

    def remove_piece(self, pos):
        player = self.board[pos]
        if player == EMPTY:
            raise ValueError("Cannot remove an empty position.")
        self.board[pos] = EMPTY
        self.pieces_on_board[player] -= 1

    def apply_placement(self, player, dst):
        if self.board[dst] != EMPTY:
            raise ValueError("Illegal placement move.")
        self.board[dst] = player
        self.placed[player] += 1
        self.pieces_on_board[player] += 1
        return f"{player_name(player)} 00-{pos_to_str(dst)}", dst

    def apply_movement(self, player, src, dst):
        if self.board[src] != player:
            raise ValueError("Source does not contain player's piece.")
        if self.board[dst] != EMPTY:
            raise ValueError("Destination is not empty.")
        if dst not in ADJ[src]:
            raise ValueError("Illegal non-adjacent movement.")
        self.board[src] = EMPTY
        self.board[dst] = player
        return f"{player_name(player)} {pos_to_str(src)}-{pos_to_str(dst)}", dst

    def choose_move_alg1(self, player):
        # Random legal move
        if self.in_placement_phase() and self.placed[player] < self.pieces_per_player:
            return ("place", self.rng.choice(self.legal_placement_moves()))
        return ("move", self.rng.choice(self.legal_movement_moves(player)))

    def choose_move_alg2(self, player):
        # Simple heuristic:
        # 1. Prefer any move that forms a mill
        # 2. Otherwise random
        if self.in_placement_phase() and self.placed[player] < self.pieces_per_player:
            for dst in self.legal_placement_moves():
                self.board[dst] = player
                made_mill = self.formed_mill(player, dst)
                self.board[dst] = EMPTY
                if made_mill:
                    return ("place", dst)
            return ("place", self.rng.choice(self.legal_placement_moves()))

        for src, dst in self.legal_movement_moves(player):
            self.board[src] = EMPTY
            self.board[dst] = player
            made_mill = self.formed_mill(player, dst)
            self.board[dst] = EMPTY
            self.board[src] = player
            if made_mill:
                return ("move", (src, dst))

        return ("move", self.rng.choice(self.legal_movement_moves(player)))

    def choose_removal(self, opponent):
        # Simple removal policy: choose first legal removable piece
        candidates = self.removable_pieces(opponent)
        return candidates[0]

    def has_any_legal_move(self, player):
        return len(self.legal_movement_moves(player)) > 0

    def winner_after_move(self):
        opponent = other_player(self.current_player)

        if not self.in_placement_phase() and self.pieces_on_board[opponent] <= 2:
            return self.current_player

        if not self.in_placement_phase() and not self.has_any_legal_move(opponent):
            return self.current_player

        if self.pieces_on_board[ALG1] == 3 or self.pieces_on_board[ALG2] == 3:
            if self.move_without_capture_count >= 10:
                return "draw"

        return None

    def take_turn(self):
        player = self.current_player
        opponent = other_player(player)

        if player == ALG1:
            move_type, payload = self.choose_move_alg1(player)
        else:
            move_type, payload = self.choose_move_alg2(player)

        if move_type == "place":
            move_str, final_pos = self.apply_placement(player, payload)
        else:
            src, dst = payload
            move_str, final_pos = self.apply_movement(player, src, dst)

        formed = self.formed_mill(player, final_pos)

        if formed is not None:
            removed = self.choose_removal(opponent)
            self.remove_piece(removed)
            self.move_without_capture_count = 0

            mill_text = ", ".join(pos_to_mill_str(p) for p in formed)
            move_str += (
                f" (mill = {mill_text}) "
                f"{player_name(opponent)} losses cow ({pos_to_str(removed)}) | "
                f"{self.pieces_on_board[opponent]} left"
            )
        else:
            self.move_without_capture_count += 1

        self.log_lines.append(move_str)

        result = self.winner_after_move()
        if result is not None:
            if result == "draw":
                self.log_lines.append("its a draw")
            else:
                self.log_lines.append(f"{player_name(result)} wins")
            return result

        self.current_player = opponent
        return None

    def play(self, max_turns=500):
        self.log_lines.append(str(self.pieces_per_player))

        for _ in range(max_turns):
            result = self.take_turn()
            if result is not None:
                return self.log_lines

        self.log_lines.append("its a draw")
        return self.log_lines


def simulate_games_from_input(input_filename="input.txt", output_filename="morabarabaResults.txt", seed=None):
    with open(input_filename, "r", encoding="utf-8") as f:
        piece_counts = [int(line.strip()) for line in f if line.strip()]

    all_output_lines = []

    for index, count in enumerate(piece_counts):
        game = MorabarabaGame(count, seed=seed)
        game_output = game.play()

        all_output_lines.extend(game_output)
        if index != len(piece_counts) - 1:
            all_output_lines.append("")

    with open(output_filename, "w", encoding="utf-8") as f:
        for line in all_output_lines:
            f.write(line + "\n")


if __name__ == "__main__":
    # Example:
    # input.txt might contain:
    # 4
    # 6
    # 9
    # 12
    simulate_games_from_input()
