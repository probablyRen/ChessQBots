import chess
import chess.svg
import time

import agents

class Game():
    def __init__(self, interface):
        self.interface = interface
        self.board = chess.Board()
    
    def UpdateBoard(self):
        """Update the board svg and pass it to the interface"""
        svg = chess.svg.board(self.board)
        self.interface.Update(svg)
    
    def RunGame(self, player1: agents.Agent, player2: agents.Agent, toPrint, toDisplay, training):
        """Run 1 game between the given agents, print the board if toPrint true,
        print and return the result, and reset the board"""
        player1.SetBoard(self.board); player2.SetBoard(self.board)
        players = ([player1, self.board, None, 0], [player2, self.board, None, 0])

        #first turn has no update
        players[0][1] = self.board.copy(stack=False)
        players[0][2] = players[0][0].PickMove()
        players[0][0].MakeMove(players[0][2])
        if toDisplay: self.UpdateBoard()

        #game will cut off after 100 rounds / 200 moves
        for i in range(199):
            turn = 0 if self.board.turn == chess.WHITE else 1
            opponent = not turn

            players[turn][1] = self.board.copy(stack=False)
            players[turn][2] = players[turn][0].PickMove()
            if training and self.board.is_capture(players[turn][2]):
                players[turn][3] += 1
                players[opponent][3] -= 1

            players[turn][0].MakeMove(players[turn][2])
            if toDisplay: self.UpdateBoard()
            if (self.board.is_game_over()):
                break
            #agents update after the next agent's move
            if training:
                #reward for non-terminal state is 0
                opponent = not turn
                players[opponent][0].Update(players[opponent][1], players[opponent][2], self.board, players[opponent][3])
                players[opponent][3] = 0
        
        result = self.board.result()
        if toPrint:
            print(self.board)
            print(result)
        
        #modify result to include material advantage if game reached the cutoff point
        if result == "*":
            advantage = agents.MaterialEvaluation(self.board, chess.WHITE)
            if advantage > 0:
                result = "1-x"
            elif advantage < 0:
                result = "x-1"
            else:
                result = "x-x"

        if training:
            reward1 = reward2 = 0
            match result:
                case "1-0":
                    reward1 = 100
                    reward2 = -100
                case "0-1":
                    reward1 = -100
                    reward2 = 100
                case "1-x":
                    reward1 = 50
                    reward2 = -50
                case "x-1":
                    reward1 = -50
                    reward2 = 50
            player1.Update(players[0][1], players[0][2], self.board, reward1 + players[0][3])
            player2.Update(players[1][1], players[1][2], self.board, reward2 + players[1][3])
        
        self.board.reset()
        return result