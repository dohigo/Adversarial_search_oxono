from agent import Agent
from oxono import Game
 
 
class MyAgent(Agent):
 
    def __init__(self, player):
        super().__init__(player)
        self.max_depth = 2
 
    def act(self, state, remaining_time):
        """
        run a search Alpha-Beta from the current state
        return the best action found
        """
        
        best_action = self._alpha_beta_search(state)
        return best_action
 
 
    def _alpha_beta_search(self, state):
        """
        run the search  from the root  ansd return the best action found
        
        """
        
        alpha = float('-inf') # best score for us 
        beta = float('+inf') # best score for the opponent
 
        best_value = float('-inf')
        best_action = None
 
        actions = Game.actions(state)
 
        if not actions:
            return None
 
        # for each action, we watch what the opponent can do 
        for action in actions:
            child_state = state.copy()
            Game.apply(child_state, action)
 
            if child_state.current_player == self.player:
                value = self._max_value(child_state, alpha, beta, self.max_depth - 1)
            else:
                value = self._min_value(child_state, alpha, beta, self.max_depth - 1)
 
            if value > best_value:
                best_value = value
                best_action = action
 
            
            alpha = max(alpha, best_value)
 
        if best_action is None:
            best_action = actions[0]
 
        return best_action
 
   
    def _max_value(self, state, alpha, beta, depth):
        """
        Return the best action for us 
        """
        
        if Game.is_terminal(state):
            
            return Game.utility(state, self.player) * 10000
 
        if depth == 0:
            return self._evaluate(state)
 
        value = float('-inf')
 
        for action in Game.actions(state):
            child_state = state.copy()
            Game.apply(child_state, action)
 
            if child_state.current_player == self.player:
                
                child_value = self._max_value(child_state, alpha, beta, depth - 1)
            else:
                
                child_value = self._min_value(child_state, alpha, beta, depth - 1)
 
            value = max(value, child_value)
 
            if value >= beta:
                return value
 
            alpha = max(alpha, value)
 
        return value
 
    def _min_value(self, state, alpha, beta, depth):
        """
        Return the best action for the opponent 
        """
        if Game.is_terminal(state):
            return Game.utility(state, self.player) * 10000
 
        if depth == 0:
            return self._evaluate(state)
 
        value = float('+inf')
 
        for action in Game.actions(state):
            child_state = state.copy()
            Game.apply(child_state, action)
 
            if child_state.current_player == self.player:
                child_value = self._max_value(child_state, alpha, beta, depth - 1)
            else:
                child_value = self._min_value(child_state, alpha, beta, depth - 1)
 
            value = min(value, child_value)

            if value <= alpha:
                return value
 
            beta = min(beta, value)
 
        return value
 
 
    def _evaluate(self, state):
        """
        Iterate every lines of 4 consecutive cases et for each we look if this is for us or for the opponent
        
        """
        score = 0
        board = state.board
        opponent = 1 - self.player
 
        # horizontal lines
        for r in range(6):
            for c in range(3):  
                window = [board[r][c + i] for i in range(4)]
                score += self._score_window(window, opponent)
 
        # vertical lines
        for c in range(6):
            for r in range(3):
                window = [board[r + i][c] for i in range(4)]
                score += self._score_window(window, opponent)
 
        return score
 
    def _score_window(self, window, opponent):
        """
        check by color and by symbol 
        """

        #symbol
        my_color = 0      
        opp_color = 0    
 
        my_x = 0
        my_o = 0
        opp_x = 0
        opp_o = 0
 
        for cell in window:
            if cell is None:
                continue
            symbol, color = cell
            if color == self.player:
                my_color += 1
                if symbol == 'x':
                    my_x += 1
                else:
                    my_o += 1
            else:
                opp_color += 1
                if symbol == 'x':
                    opp_x += 1
                else:
                    opp_o += 1
 
        score = 0
 
       #color
        if opp_color == 0 and my_color > 0:
            
            if my_color == 3:
                score += 50
            elif my_color == 2:
                score += 5
            elif my_color == 1:
                score += 1
        
        if my_color == 0 and opp_color > 0:
            if opp_color == 3:
                score -= 50
            elif opp_color == 2:
                score -= 5
            elif opp_color == 1:
                score -= 1
 
       
        total_x = my_x + opp_x
        total_o = my_o + opp_o
 
        if total_o == 0 and total_x > 0:
          
            if my_x > opp_x:
                if total_x == 3:
                    score += 20
                elif total_x == 2:
                    score += 2
            elif opp_x > my_x:
                if total_x == 3:
                    score -= 20
                elif total_x == 2:
                    score -= 2
 
        
        if total_x == 0 and total_o > 0:
            if my_o > opp_o:
                if total_o == 3:
                    score += 20
                elif total_o == 2:
                    score += 2
            elif opp_o > my_o:
                if total_o == 3:
                    score -= 20
                elif total_o == 2:
                    score -= 2
 
        return score
 