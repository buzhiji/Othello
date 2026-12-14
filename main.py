import copy
import math
import random
import sys
import time
import pygame
import asyncio

async def main():
    # ==========================================
    # 1. MODEL: Pure Game Logic 
    # ==========================================
    class Othello:
        WEIGHT_MATRIX = [
            [ 100, -20,  10,   5,   5,  10, -20,  100],
            [ -20, -50,  -2,  -2,  -2,  -2, -50,  -20],
            [  10,  -2,   1,   1,   1,   1,  -2,   10],
            [   5,  -2,   1,   0,   0,   1,  -2,    5],
            [   5,  -2,   1,   0,   0,   1,  -2,    5],
            [  10,  -2,   1,   1,   1,   1,  -2,   10],
            [ -20, -50,  -2,  -2,  -2,  -2, -50,  -20],
            [ 100, -20,  10,   5,   5,  10, -20,  100],
        ]

        def __init__(self):
            self.board = [[' ' for _ in range(8)] for _ in range(8)]
            self.board[3][3] = 'W'
            self.board[4][4] = 'W'
            self.board[3][4] = 'B'
            self.board[4][3] = 'B'
            self.current_player = 'W'

        DIRECTIONS = [
            (-1, -1), (-1, 0), (-1, 1),
            ( 0, -1),          ( 0, 1),
            ( 1, -1), ( 1, 0), ( 1, 1)
        ]

        def _in_bounds(self, r, c):
            return 0 <= r < 8 and 0 <= c < 8

        def _get_flips_in_direction(self, r, c, dr, dc, player):
            if not self._in_bounds(r, c) or self.board[r][c] != ' ':
                return []

            flips = []
            curr_r, curr_c = r + dr, c + dc
            opponent = 'W' if player == 'B' else 'B'

            while self._in_bounds(curr_r, curr_c):
                cell = self.board[curr_r][curr_c]
                if cell == opponent:
                    flips.append((curr_r, curr_c))
                    curr_r += dr
                    curr_c += dc
                elif cell == player:
                    return flips
                else:
                    return []
            return []

        def _get_flips(self, r, c, player):
            if not self._in_bounds(r, c) or self.board[r][c] != ' ':
                return []
        
            flips = []
            for dr, dc in self.DIRECTIONS:
                flips.extend(
                    self._get_flips_in_direction(r, c, dr, dc, player)
                )
            return flips
            
        # clone to then check evalutaion don't know if I will still need undo_move
        def clone(self):
            #new_model = OthelloModel()
            new_model = Othello()
            new_model.board = [row[:] for row in self.board]
            new_model.current_player = self.current_player
            return new_model
        

        

    #legal moves needs to be fixed to find opposite color side places and make them the legal moves
        def get_legal_moves(self, player=None) -> list[tuple[int, int]]:
            if player is None:
                player = self.current_player
            
            return [
                (r, c)
                for r in range(8)
                for c in range(8)
                if len(self._get_flips(r, c, player)) > 0
            ]


        def make_move(self, row: int, col: int) -> None:
            flips = self._get_flips(row, col, self.current_player)
            if not flips:
                raise ValueError(f"Illegal move at ({row}, {col})")

            self.board[row][col] = self.current_player
            for r, c in flips:
                self.board[r][c] = self.current_player

            self.current_player = 'W' if self.current_player == 'B' else 'B'
    #should handle the passing? not sure
            if not self.get_legal_moves(self.current_player) and not self.is_terminal():
                self.current_player = 'W' if self.current_player == 'B' else 'B'




        def is_terminal(self) -> bool:
            return not self.get_legal_moves("B") and not self.get_legal_moves("W")

        def check_winner(self) -> str | None:
            if not self.is_terminal(): 
                return None
            else:
                total_white = sum(row.count("W") for row in self.board)
                total_black = sum(row.count("B") for row in self.board)
                if total_black > total_white:
                    return "B"
                elif total_white > total_black:
                    return "W"
                else:
                    return "T"




    # ==========================================
    # 2. AGENTS: Polymorphic Bot Interface
    # ==========================================
    class RandomBot:
        def __init__(self, name: str = "RandomBot"):
            self.name = name
            self.nodes_visited = 1


        def choose_move(self, game: Othello) -> tuple[int, int]:
            return random.choice(game.get_legal_moves())




    class MinimaxBot:
        def __init__(self, name: str = "MinimaxBot", max_depth: int = 5):
            self.name = name
            self.nodes_visited = 0
            self.max_depth = max_depth

        def evaluate(self, game, ai_mark):
            score = 0
        
            opponent = 'W' if ai_mark == 'B' else 'B'
        
            for r in range(8):
                for c in range(8):
                    weight = game.WEIGHT_MATRIX[r][c]
        
                    if game.board[r][c] == ai_mark:
                        score += weight
        
                    elif game.board[r][c] == opponent:
                        score -= weight
        
            return score   

        def choose_move(self, game: Othello) -> tuple[int, int]:
            self.nodes_visited = 0
            ai_mark = game.current_player
            best_score = -math.inf
            best_move = None
            alpha = -math.inf
            beta = math.inf
            moves = sorted(
                game.get_legal_moves(),
                key=lambda m: game.WEIGHT_MATRIX[m[0]][m[1]],
                reverse=True
            )

            for move in moves:
                sim_game = game.clone()
                sim_game.make_move(*move)
                score = self._minimax(sim_game, self.max_depth, alpha, beta, ai_mark)


                if score > best_score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, best_score)

            return best_move

        def _minimax(self, game: Othello, depth: int, alpha: float, beta: float, ai_mark: str) -> int:
            self.nodes_visited += 1
            winner = game.check_winner()

            if winner is not None:
                if winner == ai_mark:
                    return 10000
                elif winner == "T":
                    return 0
                else:
                    return -10000

            if depth == 0:
                return self.evaluate(game, ai_mark)

            is_maximizing = (game.current_player == ai_mark)
            moves = sorted(
                game.get_legal_moves(),
                key=lambda m: game.WEIGHT_MATRIX[m[0]][m[1]],
                reverse=is_maximizing
            )
            if not moves:
                return self.evaluate(game, ai_mark)

            if game.current_player == ai_mark:
                best_score = -math.inf 
                for move in moves:
                    sim_game = game.clone()
                    sim_game.make_move(*move)
                    score = self._minimax(sim_game, depth - 1, alpha, beta, ai_mark)
                    best_score = max(best_score, score)
                    alpha = max(alpha, best_score)
                    if beta <= alpha:
                        break
                return best_score
            else:
                best_score = math.inf
                for move in moves:
                    sim_game = game.clone()
                    sim_game.make_move(*move)
                    score = self._minimax(sim_game, depth - 1, alpha, beta, ai_mark)
                    best_score = min(best_score, score)
                    beta = min(beta, best_score)
                    if beta <= alpha:
                        break
                return best_score



    # ==========================================
    # 3. VIEW & CONTROLLER: Pygame GUI
    # ==========================================
    WIDTH, HEIGHT = 800, 800
    CELL_SIZE = 100
    BG_COLOR = (16, 110, 65)
    LINE_COLOR = (10, 80, 45)
    B_COLOR = (0, 0, 0)
    W_COLOR = (242, 235, 211)


    #probably don't need this since there is no pygame, delete later
    class PygameOthello:
        def __init__(self, player_w=None, player_b=None):
            """
            Pass None for a Human player, or pass a Bot instance (RandomBot / MinimaxBot).
            Example 1 (Human vs AI): PygameTicTacToe(player_w=None, player_b=MinimaxBot())
            Example 2 (Bot vs Bot):  PygameTicTacToe(player_w=MinimaxBot(), player_b=RandomBot())
            """
            pygame.init()
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
            self.clock = pygame.time.Clock()
            self.game = Othello()
            self.players = {'W': player_w, 'B': player_b}
            self.last_status = "Your Turn (X) - Press R to Reset"


        def draw_board(self):
            self.screen.fill(BG_COLOR)
            # board lines
            for i in range(1, 8):
                pygame.draw.line(self.screen, LINE_COLOR, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), 10)
                pygame.draw.line(self.screen, LINE_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, HEIGHT), 10)


            # Draw X's and O's
            for r in range(8):
                for c in range(8):
                    mark = self.game.board[r][c]
                    center_x = c * CELL_SIZE + CELL_SIZE // 2
                    center_y = r * CELL_SIZE + CELL_SIZE // 2


                    if mark == 'B':
                        pygame.draw.circle(self.screen, B_COLOR, (center_x, center_y), 40, 40)
                    elif mark == 'W':
                        pygame.draw.circle(self.screen, W_COLOR, (center_x, center_y), 40, 40)

            if self.players[self.game.current_player] is None and not self.game.is_terminal():
                for r, c in self.game.get_legal_moves():
                    center_x = c * CELL_SIZE + CELL_SIZE // 2
                    center_y = r * CELL_SIZE + CELL_SIZE // 2
                    pygame.draw.circle(
                        self.screen, (255, 255, 255),
                        (center_x, center_y), 12, 2
                    )
        async def run(self):
            while True:
                active_agent = self.players[self.game.current_player]


                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()


                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.game = Othello()
                        self.last_status = "Game Reset! Press R anytime."


                    # TODO 4: Handle Human Mouse Clicks
                    # Check if:
                    #   1. event.type == pygame.MOUSEBUTTONDOWN
                    #   2. active_agent is None (meaning it is a human's turn)
                    #   3. not self.game.is_terminal()
                    # Convert event.pos (x, y) into (row, col) using CELL_SIZE (200),
                    # and call self.game.make_move(row, col) if the move is legal!
                    if (event.type == pygame.MOUSEBUTTONDOWN and active_agent is None and not self.game.is_terminal()):
                        x, y = event.pos
                        col = x // CELL_SIZE
                        row = y // CELL_SIZE
                        if self.game.board[row][col] == ' ' and (row, col) in self.game.get_legal_moves():
                            self.game.make_move(row, col)



                # TODO 5: Handle AI Turn Execution & Profiling
                # Check if active_agent is not None and not self.game.is_terminal():
                #   1. Draw the current board first (`self.draw_board()`, `pygame.display.flip()`)
                #      so the human sees their move before the AI starts thinking!
                #   2. Record start_time = time.perf_counter()
                #   3. Get move = active_agent.choose_move(self.game)
                #   4. Calculate elapsed_ms = (time.perf_counter() - start_time) * 1000
                #   5. Call self.game.make_move(*move)
                #   6. Update self.last_status with nodes_visited and elapsed_ms!
                if active_agent is not None and not self.game.is_terminal():
                    self.draw_board()
                    pygame.display.flip()

                    start_time = time.perf_counter()
                    move = active_agent.choose_move(self.game)
                    elapsed_ms = (time.perf_counter() - start_time) * 1000
                    self.game.make_move(*move)
                    self.last_status = f"{active_agent.name} moved to {move} in {elapsed_ms:.2f} ms " f"(nodes: {active_agent.nodes_visited})"

                # Update Window Caption
                if self.game.is_terminal():
                    winner = self.game.check_winner()
                    result = f"Winner: {winner}!" if winner else "Draw!"
                    pygame.display.set_caption(f"GAME OVER - {result} | Press R to Restart")
                else:
                    pygame.display.set_caption(self.last_status)


                self.draw_board()
                pygame.display.flip()
                self.clock.tick(60)
                await asyncio.sleep(0)



    if __name__ == "__main__":
        # Mode A: Human (X) vs. Unbeatable AI (O)
        app = PygameOthello(player_w=None, player_b=MinimaxBot())
    
        # Mode B: Watch AI (X) vs. RandomBot (O)
        # app = PygameTicTacToe(player_w=MinimaxBot(), player_b=RandomBot())
    
        await app.run()
asyncio.run(main())