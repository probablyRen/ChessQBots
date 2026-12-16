# ChessQBots
**Made by Ren Oberdorfer**

**Description and Objectives**
A Python program that implements approximate Q-learning to teach agents to play chess. The agents train against each other and can be tested/evaluated against a random agent and a basic minimax agent. All 3 agents are implemented as an agent-type class, providing an abstract interface for the program logic to run any agent with the same code.

The main objective is that the two q-learning agents achieve a comparable skill level, with no more than 30% (out of total games evaluated) difference in win rate between them, which is achieved. A secondary objective of achieving at least an 80% non-loss rate (win or tie) against a random agent is also achieved with sufficient training. A non-agent objective is also included, that the interface allows for training, testing, and displaying data. This is achieved; the interface is described in more detail in the usage instructions.

**Installation Instructions**
Downloading all files from the repository is recommended, but the program will run with only the 3 .py files. A standard Python installation is required to run the project, which was created in version 3.15.2. The python-chess (v 2.0.0) and pygame (v 2.6.1) libraries are also required.

**Usage Instructions**
From a terminal in the directory with the files (this includes the .py files, as well as the .txt and .json files for saving/loading training data), run the interface.py module (using "python interface.py" or equivalent). If you wish to modify the training data file names, they are defined as constants at the top of interface.py. The following information on switches/options is sufficient to fully utilize the program, and is available with the help option:

-h, --help            show this help message and exit

-w, --white <type>    set player 1 to agent of type (random, minimax, qlearning), random if unspecified

-b, --black <type>      set player 2 to agent of type (random, minimax, qlearning), random if unspecified

-c, --count <int>       set number of games to run, 1 if unspecified

-p, --noprint           omit the game board console output

-d, --nodisplay         omit the game board visual display

-t, --training          set player 1 and 2 to q-learning agents in training mode (will override -w and -b)

**Results**
Agents were evaluated on performance during 100 games (per evaluation type) in non-training mode.
* White Q Agent vs. Black Q Agent: 21% white, 7% black, 72% tie - difference of 14%, within the 0-30% parameter.
* White Q Agent vs. Black Random Agent: 53% white, 0% black, 47% tie - win rate of 100%, within the 80-100% parameter.
* White Random Agent vs. Black Q Agent: 0% white, 41% black, 59% tie - win rate of 100%, within the 80-100% parameter.
* White Q Agent vs. Black Minimax Agent: 0% white, 45% black, 55% tie - not tied to an objective / no parameter
* White Minimax Agent vs. Black Q Agent: 47% white, 1% black, 52% tie - not tied to an objective / no parameter
* White Random Agent vs. Black Random Agent: 48% white, 57% black, 5% tie - not tied to an objective / no parameter
* White Minimax Agent vs. Black Minimax Agent: 42% white, 41% black, 17% tie - not tied to an objective / no parameter

**Video Demo**
https://youtu.be/EBnJjx527Rk

**Library Credits**
This project heavily relies upon the python-chess library, available at: https://python-chess.readthedocs.io/en/stable/#. This project also makes use of the pygame library, available at: https://pypi.org/project/pygame/
