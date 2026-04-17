from oxono import Game
from agent import Agent

class MyAgent(Agent):

    def __init__(self, player):
        super().__init__(player)
        self.max_depth = 4  # Changed for comparision


    def act(self, state, remaining_time):
       
        actions = Game.actions(state)
 
        if not actions:
            return None
 
        # If we can win in one move, take it without searching.
        for action in actions:
            test_state = state.copy()
            Game.apply(test_state, action)
            if Game.is_terminal(test_state):
                utility = Game.utility(test_state, self.player)
                if utility == 1:
                    return action
 
        # Alpha-Beta search 
        best_action = action[0]
        best_score = -float("inf")
        alpha = -float("inf")
        beta = float("inf")

        sorted_actions = self.order_moves(state, actions)
 
        for action in sorted_actions:
            new_state = state.copy()
            Game.apply(new_state, action)
            score = self.alphabeta(new_state, self.max_depth - 1, alpha, beta)
 
            if score > best_score:
                best_score = score
                best_action = action
 
            alpha = max(alpha, best_score)
 
        return best_action


    
    def alphabeta(self, state, depth, alpha, beta):
        
        if Game.is_terminal(state):
            return self.terminal_score(state)
 
        if depth == 0:
            return self.evaluate(state)

        actions = Game.actions(state)
        sorted_actions = self.order_moves(state, actions) 
 
        # Maximizing: our turn
        if Game.to_move(state) == self.player:
            best_value = -float("inf")
            for action in sorted_actions:
                next_state = state.copy()
                Game.apply(next_state, action)
                value = self.alphabeta(next_state, depth - 1, alpha, beta)
                best_value = max(best_value, value)
                alpha = max(alpha, best_value)
                if beta <= alpha:
                    break  # Beta cutoff: opponent won't allow this branch
            return best_value
 
        # Minimizing: opponent's turn
        else:
            best_value = float("inf")
            for action in sorted_actions:
                next_state = state.copy()
                Game.apply(next_state, action)
                value = self.alphabeta(next_state, depth - 1, alpha, beta)
                best_value = min(best_value, value)
                beta = min(beta, best_value)
                if beta <= alpha:
                    break  # Alpha cutoff: we won't allow this branch
            return best_value
        

    def order_moves(self, state, actions):
        """
        Sort the actions from most promising to least promising
        
        """
        board = state.board
        scored_actions = []
 
        for action in actions:
            totem, totem_pos, piece_pos = action
            pr, pc = piece_pos
            move_score = 0
 
            # The central squares participate in more than 4 lines
            center_dist = abs(pr - 2.5) + abs(pc - 2.5)
            move_score += (5 - center_dist)
 
            
            # Placing pieces next to our own : we build an alignment
            # Placing pieces next to our opponent pieces : we  block them
            for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nr, nc = pr + dr, pc + dc
                if 0 <= nr < 6 and 0 <= nc < 6 and board[nr][nc] is not None:
                    _, color = board[nr][nc]
                    if color == self.player:
                        move_score += 3  
                    else:
                        move_score += 2  
 
            scored_actions.append((move_score, action))
 
        
        scored_actions.sort(key=lambda x: x[0], reverse=True)
        return [action for _, action in scored_actions]


    

    def terminal_score(self, state):
        utility = Game.utility(state, self.player)
        if utility == 1:
            return 100000
        elif utility == -1:
            return -100000
        return 0


    def evaluate(self, state):
        """
        Go through the 36 windows of 4 squares on the board  and evaluate each one by color and symbol
        """
        score = 0
        all_lines = self.get_all_lines_of_4(state)
 
        for line in all_lines:
            # Color-based
            score += self.evaluate_line_for_color(line, self.player)
            score -= self.evaluate_line_for_color(line, 1 - self.player)
 
            # Symbol-based: score lines from our perspective only.
            score += self.evaluate_line_for_symbol(line, self.player)
            score -= self.evaluate_line_for_symbol(line, 1 - self.player)
 
        return score


    def get_all_lines_of_4(self, state):
       
        board = state.board
        lines = []
 
        # Horizontal 
        for row in range(6):
            for start_col in range(3):
                lines.append([board[row][start_col + i] for i in range(4)])
 
        # Vertical 
        for col in range(6):
            for start_row in range(3):
                lines.append([board[start_row + i][col] for i in range(4)])
 
        return lines


    def evaluate_line_for_color(self, line, player):
        
        my_count = 0
        opponent_count = 0
        empty_count = 0
 
        for cell in line:
            if cell is None:
                empty_count += 1
            else:
                _, owner = cell
                if owner == player:
                    my_count += 1
                else:
                    opponent_count += 1
 
        # Mixed line: neither player can complete it for color
        if my_count > 0 and opponent_count > 0:
            return 0
 
        if my_count == 4:
            return 1000
        if my_count == 3 and empty_count == 1:
            return 50
        if my_count == 2 and empty_count == 2:
            return 10
        if my_count == 1 and empty_count == 3:
            return 1
 
        return 0

    def evaluate_line_for_symbol(self, line, player):
 
        score = 0
        for symbol in ('x', 'o'):
            same_symbol_count = 0
            player_symbol_count = 0
            other_symbol_count = 0
            empty_count = 0
 
            for cell in line:
                if cell is None:
                    empty_count += 1
                else:
                    cell_symbol, owner = cell
                    if cell_symbol == symbol:
                        same_symbol_count += 1
                        if owner == player:
                            player_symbol_count += 1
                    else:
                        other_symbol_count += 1
 
            # Line is blocked if both symbols appear
            if same_symbol_count > 0 and other_symbol_count > 0:
                continue
 
            # Only score if this player owns at least half the filled cells
            if same_symbol_count == 0 or player_symbol_count < same_symbol_count / 2:
                continue
 
            if same_symbol_count == 4:
                score += 1000
            elif same_symbol_count == 3 and empty_count == 1:
                score += 50
            elif same_symbol_count == 2 and empty_count == 2:
                score += 10
            elif same_symbol_count == 1 and empty_count == 3:
                score += 1
 
        return score
