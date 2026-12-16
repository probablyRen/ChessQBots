import chess
import random
import sys

class Agent():
    def __init__(self, player: chess.Color):
        self.player = player
    
    def SetBoard(self, board: chess.Board):
        """Set the agent's stored board"""
        self.board = board
    
    def MakeMove(self, move):
        """Make the given move"""
        self.board.push(move)
    
    def PickMove(self):
        """Pick a move based on the agent's decision-making process"""
        return None

class RandomAgent(Agent):
    """Agent that acts randomly"""
    def PickMove(self):
        """Pick a random move"""
        moves = list(self.board.legal_moves)
        return random.choice(moves)

class MinimaxAgent(Agent):
    """Agent that uses a depth-2 minimax with alpha-beta pruning and a material-count evaluation"""
    def GenerateSuccessor(self, board: chess.Board, move):
        """Generate a board with the result of the given move on the given board"""
        successor = board.copy(stack=False)
        successor.push(move)
        return successor

    def GetValue(self, board: chess.Board, depth, alpha, beta):
        """Get the value of the given board"""
        moves = list(board.legal_moves)
        
        #terminal
        if depth >= 2 or not moves:
            return MaterialEvaluation(board, self.player)

        #self/maximizer
        if board.turn == self.player:
            value = float('-inf')
            for move in moves:
                successor = self.GenerateSuccessor(board, move)
                value = max(value, self.GetValue(successor, depth + 1, alpha, beta))
                if value > beta: return value
                alpha = max(alpha, value)

        #opponent/minimizer
        else:
            value = float('inf')
            for move in moves:
                successor = self.GenerateSuccessor(board, move)
                value = min(value, self.GetValue(successor, depth + 1, alpha, beta))
                if value < alpha: return value
                beta = min(beta, value)

        return value
    
    def PickMove(self):
        """Pick the optimal move based on the moves' minimax values"""
        moves = list(self.board.legal_moves)
        alpha = float('-inf'); bestMoves = []

        for move in moves:
            successor = self.GenerateSuccessor(self.board, move)
            nextVal = self.GetValue(successor, 1, alpha, float('inf'))
            if nextVal == alpha:
                bestMoves.append(move)
            elif nextVal > alpha:
                alpha = nextVal
                bestMoves = [move]
        
        return random.choice(bestMoves)

class QLearningAgent(Agent):
    """Agent that uses approximate Q-learning"""
    def __init__(self, player: chess.Color, isTraining: bool):
        super().__init__(player)
        self.weights = ZeroDict()

        #exploration and learning non-zero only in training mode
        if (isTraining):
            self.epsilon = 0.15
            self.alpha = 0.01
        else:
            self.epsilon = 0.0
            self.alpha = 0.0
        self.discount = 0.9
    
    def getQValue(self, board, move):
        """Get the Q-value of the given board and move"""
        board.push(move)
        features = FeatureExtractor(board, self.player)
        board.pop()
        
        return sum(self.weights[feat] * features[feat] for feat in features)

    def getValueFromQValues(self, board: chess.Board):
        """Get the value of the given board based on the Q-value of its moves"""
        moves = list(board.legal_moves)
        if not moves:
            return 0.0

        return max((self.getQValue(board, move) for move in moves), default = 0)

    def Update(self, board, move, nextBoard, reward: float):
        """Update weights based on transition"""
        difference = (reward + self.discount * self.getValueFromQValues(nextBoard)
                      - self.getQValue(board, move))
        
        board.push(move)
        features = FeatureExtractor(board, self.player)
        board.pop()

        for feature in features:
            self.weights[feature] += self.alpha * difference * features[feature]
    
    def PickMove(self):
        """Pick a random move with epsilon chance or an optimal move based on the moves' Q-values"""
        moves = list(self.board.legal_moves)

        if not moves:
            print(self.board); print(self.board.turn)
            sys.exit("Tried to make a move in a terminal state. Board and player printed.\n")

        #random
        if random.random() < self.epsilon:
            return random.choice(moves)

        #optimal        
        bestVal = float('-inf'); bestMoves = []
        for move in moves:
            val = self.getQValue(self.board, move)
            if val == bestVal:
                bestMoves.append(move)
            elif val > bestVal:
                bestVal = val
                bestMoves = [move]
        return random.choice(bestMoves)
    
    def ReadWeights(self):
        """Get the agent's stored weights"""
        return self.weights
    
    def WriteWeights(self, weights):
        """Set the agent's stored weights"""
        self.weights = weights

class ZeroDict(dict):
    """Dictionary with default value 0.0"""
    def __getitem__(self, key):
        self.setdefault(key, 0.0)
        return dict.__getitem__(self, key)

def MaterialEvaluation(board: chess.Board, player):
    """Calculate the material advantage/disadvantage of given player versus opponent"""
    playerB = board.occupied_co[player]
    opponentB = board.occupied_co[not player]
    
    playerMaterial = (chess.popcount(playerB & board.pawns) +
                     3 * (chess.popcount(playerB & board.knights) +
                          chess.popcount(playerB & board.bishops)) +
                          5 * chess.popcount(playerB & board.rooks) +
                          9 * chess.popcount(playerB & board.queens))
    opponentMaterial = (chess.popcount(opponentB & board.pawns) +
                         3 * (chess.popcount(opponentB & board.knights) +
                              chess.popcount(opponentB & board.bishops)) +
                              5 * chess.popcount(opponentB & board.rooks) +
                              9 * chess.popcount(opponentB & board.queens))

    return playerMaterial - opponentMaterial

def MobilityEvaluation(board: chess.Board, player):
    """Calculate the mobility (number of legal moves) advantage/disadvantage of given player versus opponent"""
    tempBoard = board.copy(stack=False)

    tempBoard.turn = player
    playerMobility = tempBoard.legal_moves.count()

    tempBoard.turn = not player
    opponentMobility = tempBoard.legal_moves.count()

    return playerMobility - opponentMobility

def AttackEvaluation(board: chess.Board, player):
    """Calculate the attacking (number of pieces attacked) advantage/disadvantage of given player versus opponent"""
    playerAttacked = opponentAttacked = 0
    opponent = not player
    
    occupied = board.occupied_co[opponent]
    while occupied:
        square = (occupied & -occupied).bit_length() - 1
        playerAttacked += bool(board.attackers_mask(player, square))
        occupied &= occupied - 1

    occupied = board.occupied_co[player]
    while occupied:
        square = (occupied & -occupied).bit_length() - 1
        opponentAttacked += bool(board.attackers_mask(opponent, square)) #type: ignore
        occupied &= occupied - 1
        
    return playerAttacked - opponentAttacked

def CenterEvaluation(board: chess.Board, player):
    """Calculate the center control (number of attackers of the center 4 squares) advantage/disadvantage of given player versus opponent"""
    opponent = not player
    center = [chess.D4, chess.E4, chess.D5, chess.E5]

    playerControl = sum(bool(board.attackers_mask(player, square))
                        for square in center)
    opponentControl = sum(bool(board.attackers_mask(opponent, square))
                          for square in center)

    return playerControl - opponentControl

def FeatureExtractor(board: chess.Board, player):
    """Extract features based on board analysis, including material, mobility, attacking, and center control"""
    feats = ZeroDict()

    feats["bias"] = 1.0
    feats["material"] = MaterialEvaluation(board, player) / 39 #roughly -3.46 to 3.46
    feats["mobility"] = MobilityEvaluation(board, player) / 60 #roughly -3.63 to 3.63
    feats["attacking"] = AttackEvaluation(board, player) / 8 #roughly -2 to 2
    feats["center"] = CenterEvaluation(board, player) / 4 #roughly -1 to 1

    return feats
