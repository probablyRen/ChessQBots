import pygame
import resvg_py
import io
import sys
import getopt
import chess
import json
import os

import chessLogic
import agents

WDATA = "white_data.json"
BDATA = "black_data.json"
WHIST = "white_history.txt"
BHIST = "black_history.txt"

class Interface:
    """Visual display interface"""
    def __init__(self, toDisplay):
        if toDisplay:
            self.screen = pygame.display.set_mode((400, 400))
            pygame.init()
        self.game = chessLogic.Game(self)
    
    def Update(self, svg):
        """Update/refresh pygame display"""
        png = resvg_py.svg_to_bytes(svg_string=svg)
        image = pygame.image.load(io.BytesIO(png))
        self.screen.blit(image, (0, 0))
        pygame.display.flip()

    def RunGame(self, agent1, agent2, toPrint, toDisplay, training):
        """Run a single game with the given agents and print/display modes"""
        return self.game.RunGame(agent1, agent2, toPrint, toDisplay, training)

def ChooseAgent(name, color: chess.Color, training = False):
    """Create an agent by name and color"""
    agent = None
    match name:
        case "r" | "random":
            agent = agents.RandomAgent(color)
            print("Player", chess.COLOR_NAMES[color], "set to random") # type: ignore
        case "m" | "minimax":
            agent = agents.MinimaxAgent(color)
            print("Player", chess.COLOR_NAMES[color], "set to minimax") # type: ignore
        case "q" | "qlearning":
            agent = agents.QLearningAgent(color, training)
            print("Player", chess.COLOR_NAMES[color], "set to Q-learning") # type: ignore
        case _:
            print("invalid agent type", name)
    return agent

if __name__ == "__main__":
    args = sys.argv[1:]
    options = "hw:b:c:pdt"
    longOptions = ["help", "white", "black", "count", "noprint", "nodisplay", "training"]

    runGame = True; toPrint = True; toDisplay = True; training = False
    agent1 = agents.RandomAgent(chess.WHITE); agent2 = agents.RandomAgent(chess.BLACK)
    count: int = 1

    try:
        arguments, values = getopt.getopt(args, options, longOptions)
        for arg, val in arguments:
            match arg:
                case "-h" | "--help":
                    print("Options:\n" \
                    "-h, --help\t\tshow this help message and exit\n" \
                    "-w, --white <type>\tset player 1 to agent of type (random, minimax, qlearning), random if unspecified\n" \
                    "-b, --black <type>\tset player 2 to agent of type (random, minimax, qlearning), random if unspecified\n" \
                    "-c, --count <int>\tset number of games to run, 1 if unspecified\n" \
                    "-p, --noprint\t\tomit the game board console output\n" \
                    "-d, --nodisplay\t\tomit the game board visual display\n" \
                    "-t, --training\t\tset player 1 and 2 to q-learning agents in training mode (will override -w and -b)")
                    runGame = False
                case "-w" | "--white":
                    if not training:
                        agent1 = ChooseAgent(val, chess.WHITE)
                        if agent1 is None:
                            runGame = False
                case "-b" | "--black":
                    if not training:
                        agent2 = ChooseAgent(val, chess.BLACK)
                        if agent2 is None:
                            runGame = False
                case "-c" | "--count":
                    count = int(val)
                case "-p" | "--noprint":
                    toPrint = False
                case "-d" | "--nodisplay":
                    toDisplay = False
                case "-t" | "--training":
                    training = True
                    print("Running Q-learning agents in training mode")
                    agent1 = ChooseAgent("qlearning", chess.WHITE, True)
                    agent2 = ChooseAgent("qlearning", chess.BLACK, True)

    except getopt.error as err:
        print(str(err))
        print("use -h or --help for usage")
        runGame = False

    history1 = ("Playing " + str(count) + " games.\n")
    history2 = ("Playing " + str(count) + " games.\n")

    if runGame:
        #read data for q-learning agents
        if isinstance(agent1, agents.QLearningAgent):
            if os.path.isfile(WDATA) and os.path.getsize(WDATA) > 0:
                with open(WDATA, "r") as f:
                    agent1.WriteWeights(json.load(f))
                print("Loaded data for agent 1")
        if isinstance(agent2, agents.QLearningAgent):
            if os.path.isfile(BDATA) and os.path.getsize(BDATA) > 0:
                with open(BDATA, "r") as f:
                    agent2.WriteWeights(json.load(f))
                print("Loaded data for agent 2")

        #run <count> games and keep score
        wins1 = wins2 = adv1 = adv2 = 0
        for i in range(count):
            interface = Interface(toDisplay)
            result = interface.RunGame(agent1, agent2, toPrint, toDisplay, training)
            print(f"Game {i+1}: ", end="")
            match result:
                case "1-0":
                    wins1 += 1
                    history1 += "Win "
                    history2 += "Loss "
                    print("White wins")
                case "0-1":
                    wins2 += 1
                    history1 += "Loss "
                    history2 += "Win "
                    print("Black wins")
                case "1-x":
                    adv1 += 1
                    history1 += "Win (m) "
                    history2 += "Loss (m) "
                    print("White wins by material advantage")
                case "x-1":
                    adv2 += 1
                    history1 += "Loss (m) "
                    history2 += "Win (m) "
                    print("Black wins by material advantage")
                case "x-x":
                    history1 += "Tie (m) "
                    history2 += "Tie (m) "
                    print("Tie by material advantage")
                case _:
                    history1 += "Tie "
                    history2 += "Tie "
                    print("Tie by stalemate")
        ties = count - (wins1 + wins2 + adv1 + adv2)
        print(f"\nWhite player total win count: {wins1 + adv1} ({((wins1 + adv1) / count * 100):.1f})%")
        print(f"Black player total win count: {wins2 + adv2} ({((wins2 + adv2) / count * 100):.1f})%")
        print(f"Tie count: {ties} ({(ties/count * 100):.1f})%")
        print(f"White player wins by checkmate: {wins1} ({(wins1 / count * 100):.1f})%")
        print(f"Black player wins by checkmate: {wins2} ({(wins2 / count * 100):.1f})%")

        #store training data (if training)
        if training:
            print("\nStore training data? (Y/n)")
            choice = input()
            while choice not in ("Y", "y", "N", "n"):
                print("\nInvalid input; store training data? (Y/n)")
                choice = input()
            match choice:
                case "Y" | "y":
                    history1 += ("\nWon " + str(wins1) + " times. Won by material " + str(adv1) + " times. " + 
                                 "Lost " + str(wins2) + " times. Lost by material " + str(adv2) + " times. Tied " + str(ties) + " times.\n"
                                 "Updated weights to: " + str(agent1.ReadWeights()) + "\n")
                    history2 += ("\nWon " + str(wins2) + " times. Won by material " + str(adv2) + " times. " + 
                                 "Lost " + str(wins1) + " times. Lost by material " + str(adv1) + " times. Tied " + str(ties) + " times.\n"
                                 "Updated weights to: " + str(agent2.ReadWeights()) + "\n")
                    with open(WDATA, "w") as f:
                        json.dump(agent1.ReadWeights(), f)
                    with open(BDATA, "w") as f:
                        json.dump(agent2.ReadWeights(), f)
                    with open(WHIST, "a") as f:
                        f.write(history1)
                    with open(BHIST, "a") as f:
                        f.write(history2)
                case "N" | "n":
                    print("Training data discarded")