# Blackjack — Python Console Card Game

**MIAGE APC Project — Université Toulouse 1 Capitole**  
**Authors:** WANG Yanhua, Wang Yingfei  
**Reference version:** V5.0 — Reconstructed and corrected implementation

A console-based Blackjack game written in Python. The game supports multiple human and robot players at the same table. It manages the card shoe, bets, dealing, player decisions, the dealer's turn, payouts, and game saving/loading.

---

## Table of Contents

- [1. Project Overview](#1-project-overview)
- [2. Game Rules and Configuration](#2-game-rules-and-configuration)
- [3. Installation and Execution](#3-installation-and-execution)
- [4. Complete Game Flow](#4-complete-game-flow)
- [5. Architecture and Design Choices](#5-architecture-and-design-choices)
- [6. Data Structures](#6-data-structures)
- [7. Function Reference](#7-function-reference)
- [8. Robot Strategies](#8-robot-strategies)
- [9. Score Calculation and Special Cases](#9-score-calculation-and-special-cases)
- [10. Payout and Bankroll Management](#10-payout-and-bankroll-management)
- [11. Saving and Loading a Game](#11-saving-and-loading-a-game)
- [12. Python Libraries and Techniques](#12-python-libraries-and-techniques)
- [13. Known Limitations and Possible Improvements](#13-known-limitations-and-possible-improvements)

---

## 1. Project Overview

This project implements the main mechanics of Blackjack in a text-based console environment. Each player competes independently against the dealer; players do not compete directly against one another.

The program is designed to be clear, modular, and easy to follow. Its logic is divided into functions that share a central dictionary named `game_info`. Cards are represented by tuples, players by dictionaries, and collections of cards or players by lists.

### Main Features

- 1 to 5 players in total, with human and robot players supported at the same table.
- A card shoe containing 6 standard decks (312 cards).
- An initial bankroll of 100 units for each player.
- Three robot difficulty levels.
- Three available actions: Hit (`H`), Stand (`S`), and Double (`D`).
- Automatic Ace valuation (1 or 11).
- Natural Blackjack, Bust, and dealer Soft 17 handling.
- 3:2 payout for a winning natural Blackjack.
- Game saving and loading using `pickle`.

---

## 2. Game Rules and Configuration

The main game settings are defined at the beginning of the Python file:

| Constant | Value | Description |
|---|---:|---|
| `NB_DECKS` | 6 | Number of decks in the shoe |
| `MAX_PLAYERS` | 5 | Maximum number of players |
| `INITIAL_BANKROLL` | 100 | Starting bankroll for each player |
| `MIN_BET` | 1 | Minimum bet |
| `CUT_CARD_THRESHOLD` | 50 | Shoe renewal threshold |
| `SAVE_FILE` | `game_info.pkl` | Save file name |

### Card Values

| Card | Value |
|---|---:|
| 2–10 | Face value |
| J, Q, K | 10 |
| A | 1 or 11, depending on the hand total |

### Player Actions

- **Hit (`H`)**: Draw one additional card.
- **Stand (`S`)**: Keep the current hand and end the turn.
- **Double (`D`)**: Double the bet, draw exactly one additional card, and end the turn.

In this implementation, Double is offered when the player has exactly two cards and their bankroll is at least equal to the current bet.

### Dealer Rule

The dealer must draw when the hand total is below 17. This implementation also follows the **Hit Soft 17 (H17)** rule: if the dealer has a Soft 17 (a total of 17 with an Ace counted as 11), the dealer draws another card.

### Rules Not Implemented

The following actions are not available in this version:

- Split
- Surrender
- Insurance

---

## 3. Installation and Execution

### Requirements

- Python 3
- No external packages are required. The program uses only Python standard-library modules.

### Run the Game

Open a terminal in the project directory and run:

```bash
python blackjack.py
```

On some systems, use:

```bash
python3 blackjack.py
```

### Main Menu

The program displays four options:

1. **New Game** — Configure the players and start a new game.
2. **Load Game** — Load `game_info.pkl`, if the save file exists.
3. **Read Rules** — Display a summary of the game rules and commands.
4. **Quit** — Exit the program.

### New Game Setup

The program asks for the number of human players and robot players. The total number of players must be between 1 and 5.

A name is requested for each human player. For each robot, the user selects a difficulty level from 1 to 3. Every player starts with a bankroll of 100 units.

---

## 4. Complete Game Flow

The `game_start(game_info)` function controls the main game cycle. It calls the specialized functions in the required order.

```text
main()
 ├── New Game
 │    └── initial_game()
 │         ├── Configure players
 │         └── build_shoe()
 │
 └── game_start(game_info) — round loop
      ├── Check the card shoe
      ├── print_state()
      ├── betting()
      ├── dealing_all()
      ├── print_state() — dealer's hidden card
      ├── player_round()
      ├── dealer_round()
      ├── print_state() — reveal dealer's hand
      ├── payout()
      ├── clean()
      └── Save / Continue / Exit
```

### Step 1 — Check the Card Shoe

Before a round begins, the program checks the number of cards remaining in the shoe. If fewer than 50 cards remain, the shoe is rebuilt and shuffled.

The function `ensure_shoe(game_info, min_needed=1)` is also called before card draws. It checks whether the shoe contains enough cards according to the threshold defined by the program. In this implementation, the effective threshold is `max(CUT_CARD_THRESHOLD, min_needed)`. Therefore, the shoe is renewed before a draw whenever fewer than 50 cards remain.

This check protects card-drawing operations that use `pop(0)`.

### Step 2 — Display the Game State and Place Bets

`print_state()` displays player bankrolls, bets, cards, and scores. Then, `betting()` asks each player to place a bet.

- Human players enter a bet manually.
- Robots calculate their bets automatically based on their bankroll.
- Human input is validated: it must be numeric, at least 1, and no greater than the available bankroll.

The bet is stored in `p["bet"]`.

### Step 3 — Initial Deal

`dealing_all()` deals two cards to every player with a positive bet and two cards to the dealer. Dealing takes place in two passes: one card to each player, followed by one card to the dealer in each pass.

Each card is removed from the beginning of the shoe:

```python
draw_card = game_info["card_lst"].pop(0)
```

The dealer's second card is hidden in the console display.

After the initial deal, the program checks for natural Blackjacks and possible Busts.

### Step 4 — Players' Turns

`player_round()` processes players one by one.

- A player who already has a natural Blackjack or a Bust does not make another decision.
- Human players see the current game state and enter `H`, `S`, or `D` when Double is allowed.
- Robots receive an automatic decision from `robot_command()` according to their difficulty level.
- After a Hit, the player's score is recalculated.
- If the score exceeds 21, the player Busts and their turn ends.
- If the player chooses Double, the bet is doubled, exactly one card is drawn, and the turn ends.

### Step 5 — Dealer's Turn

`dealer_round()` automatically applies the dealer rules:

1. Calculate the dealer's hand total.
2. If the dealer has a natural Blackjack or has reached 21, the turn ends.
3. Draw if the total is below 17.
4. Also draw on Soft 17.
5. Stand on other totals of 17 or higher.

### Step 6 — Payout and Cleanup

`payout()` compares each player's hand with the dealer's result and updates the bankroll.

`clean()` then clears the hands, resets the bets and status flags, and increments the round number. The card shoe and player bankrolls are preserved for the next round.

At the end of the round, the program offers three options:

- `S` — Save the game and return to the main menu.
- `C` — Continue with the next round.
- `E` — Exit the current game and return to the main menu.

---

## 5. Architecture and Design Choices

### 5.1 Structured Programming

The program uses a procedural approach. Responsibilities are divided among functions, without defining Python classes.

This design follows the original project structure and makes it possible to understand the game step by step.

### 5.2 A Central Dictionary: `game_info`

`game_info` stores the overall state of the game. Functions receive this dictionary as an argument and read or update the data they need.

This avoids passing the card shoe, player list, dealer's hand, and round number separately to every function.

### 5.3 Separation of Responsibilities

The functions have distinct responsibilities:

- Initialization and card-shoe management
- Display
- Betting and dealing
- Player decisions
- Dealer strategy
- Score calculation and payouts
- Saving, loading, and cleanup

The main game loop coordinates these functions without containing every detail of the game rules itself.

### 5.4 Python Data Structures

- **Dictionary (`dict`)** — Stores the game state and each player's information.
- **List (`list`)** — Stores the card shoe, players, and cards in a hand.
- **Tuple (`tuple`)** — Represents a card using its rank and suit.
- **Boolean (`bool`)** — Stores Blackjack and Bust states.
- **`for` and `while` loops** — Iterate through players, deal cards, and repeat player decisions.
- **`if / elif / else` conditions** — Apply game rules and validate actions.

---

## 6. Data Structures

### 6.1 The `game_info` Dictionary

```python
game_info = {
    "card_lst": [],              # Cards remaining in the shoe
    "player_status": [],         # List of players
    "dealer_hand": [],           # Dealer's hand
    "round": 1,                  # Current round number
    "dealer_blackjack": False,   # Dealer has a natural Blackjack
    "dealer_bust": False         # Dealer's total exceeds 21
}
```

### 6.2 Player Dictionary

```python
player = {
    "name": "Alice",
    "is_player": True,            # True: human; False: robot
    "robot_level": 0,             # Robot level (1 to 3)
    "bankroll": 100,              # Available money
    "bet": 0,                     # Current round's bet
    "player_hand": [],            # Player's cards
    "is_blackjack": False,        # Natural Blackjack
    "is_bust": False              # Total exceeds 21
}
```

For a human player, `is_player` is `True`. For a robot, `is_player` is `False` and `robot_level` stores its difficulty level.

### 6.3 Card Representation

A card is represented by a tuple:

```python
("A", "♠")
("10", "♥")
("K", "♦")
```

The first element represents the card rank and the second represents its suit.

This representation is simple and allows the program to access the rank using `card[0]` and the suit using `card[1]`.

---

## 7. Function Reference

| Function | Responsibility |
|---|---|
| `build_shoe()` | Creates and shuffles 312 cards. |
| `ensure_shoe(game_info, min_needed=1)` | Renews the shoe when the remaining-card threshold is reached. |
| `initial_game()` | Configures the players and creates `game_info`. |
| `game_readme()` | Displays the game rules. |
| `print_state(game_info, hide_first)` | Displays players, scores, and cards; can hide the dealer's hidden card. |
| `betting(game_info)` | Collects human bets and calculates robot bets. |
| `dealing_all(game_info)` | Deals the two initial cards. |
| `cal_points(hand)` | Calculates a hand's total while handling Aces. |
| `is_soft(hand)` | Detects whether a hand still contains an Ace counted as 11. |
| `is_blackjack(hand)` | Detects a natural Blackjack (exactly two cards totaling 21). |
| `card_value(card)` | Converts the dealer's visible card into a numeric value for robot decisions. |
| `robot_command(hand, dealer_card, valid, robot_level)` | Selects an automatic action according to the robot's level. |
| `player_round(game_info)` | Manages human and robot players' decisions. |
| `dealer_round(game_info)` | Runs the dealer's turn according to the H17 rule. |
| `payout(game_info)` | Compares hands and updates player bankrolls. |
| `clean(game_info)` | Resets temporary round data. |
| `save_game(game_info)` | Saves the game state using `pickle`. |
| `load_game()` | Loads and checks a saved game. |
| `game_start(game_info)` | Coordinates the sequence of rounds. |
| `main()` | Displays the main menu and handles user choices. |

---

## 8. Robot Strategies

The `robot_command()` function returns one of the currently valid actions: `H`, `S`, or, when allowed, `D`.

| Level | Implemented logic |
|---|---|
| Level 1 — Random | Chooses `H` or `S` with a 50% probability for each action. |
| Level 2 — Basic | Hits on 11 or less; on 12–16, hits if the dealer's visible card is worth at least 6 and otherwise stands; stands on 17 or more. |
| Level 3 — Advanced | Uses the Level 2 logic, but chooses `D` when the player's total is exactly 11 and Double is allowed. |

Level 3 is a simple heuristic strategy. It is not a mathematically optimized Blackjack strategy based on complete statistical tables.

For human players, the program also displays a suggested action generated by the Level 3 strategy. The human player remains free to choose any other valid action.

---

## 9. Score Calculation and Special Cases

### 9.1 Score Calculation — `cal_points()`

The program initially counts every Ace as 11. If the total exceeds 21, it successively changes an Ace from 11 to 1 by subtracting 10 from the total.

Examples:

```text
A + 9       = 20
A + 9 + 5   = 15   (the Ace changes from 11 to 1)
A + A + 9   = 21   (one Ace counts as 11 and the other as 1)
```

### 9.2 Soft Hand — `is_soft()`

A hand is Soft when it contains at least one Ace that can still count as 11 without causing the total to exceed 21.

This distinction is used to apply the dealer's H17 rule.

### 9.3 Natural Blackjack — `is_blackjack()`

A natural Blackjack is detected using the condition:

```python
len(hand) == 2 and cal_points(hand) == 21
```

A total of 21 reached with three or more cards is not a natural Blackjack; it is an ordinary 21.

### 9.4 Bust

A player or the dealer Busts when the hand total exceeds 21. A player who Busts loses the bet and cannot continue the turn.

---

## 10. Payout and Bankroll Management

The program applies the following results:

| Result | Net change to bankroll |
|---|---:|
| Winning natural Blackjack | `+1.5 × bet` |
| Normal win | `+1 × bet` |
| Push (tie) | `0` |
| Loss or Bust | `−1 × bet` |

In `payout()`, the theoretical gross return is compared with the original bet to calculate the net change applied to the bankroll.

Example with a bet of 10 units:

- Winning Blackjack: net change of `+15`.
- Normal win: net change of `+10`.
- Push: no change.
- Loss: net change of `−10`.

**Bankroll design choice:** the bet is stored in `bet`, but it is not deducted from the bankroll during `betting()`. The payout function applies the net gain or loss directly to the bankroll. The bet validation and Double eligibility checks therefore use the bankroll available before settlement.

---

## 11. Saving and Loading a Game

The program uses the standard Python `pickle` module.

- `save_game(game_info)` writes the complete dictionary to `game_info.pkl`.
- `load_game()` reads the file and checks that the main dictionary keys are present before resuming the game.

Saving is offered at the end of a round, after `clean()` has been called. The file therefore stores the game state between rounds: player bankrolls, players, the remaining shoe, and the next round number.

The `game_info.pkl` file is created in the current working directory from which the program is launched.

> **Security note:** `pickle` is suitable for local saving in this project. Never load a pickle file from an untrusted source, because loading an untrusted pickle can execute code.

---

## 12. Python Libraries and Techniques

### Libraries

| Library | Usage |
|---|---|
| `random` | Shuffles the shoe with `random.shuffle()` and supports random decisions for Level 1 robots. |
| `pickle` | Saves and reloads the `game_info` dictionary. |
| `os` | Imported in the current file but not used by the game logic. |

No external dependencies are required.

### Python Techniques Used

- `random.shuffle()` — Shuffles the list of cards.
- `random.random()` — Generates a random value for Level 1 robot decisions.
- `random.randint()` — Contributes to the automatic bet calculation for robots.
- `list.append()` — Adds a card to a hand.
- `list.pop(0)` — Removes the first card from the shoe.
- `max()` and `min()` — Control bet limits and the shoe-check threshold.
- `input()` and `print()` — Handle the console interface.
- `try / except` — Handles selected input and file-operation errors.
- `pickle.dump()` and `pickle.load()` — Save and restore the game state.

---

## 13. Known Limitations and Possible Improvements

This version provides a playable and readable foundation, but some rules and improvements are not covered yet:

1. **Split, Surrender, and Insurance** — These actions are not implemented.
2. **Robot strategy** — Levels 2 and 3 use simple heuristics rather than an optimal statistical strategy.
3. **Saving** — Saving is offered at the end of a round, not in the middle of a player's turn.
4. **Interface** — The game runs in the terminal; no graphical interface is provided.
5. **Card shoe management** — The shoe is rebuilt whenever fewer than 50 cards remain, including during the check immediately before a draw.
6. **Automated tests** — The current file does not yet include a unit-test suite.

### Possible Future Improvements

- Add unit tests for `cal_points()`, `is_soft()`, `is_blackjack()`, and `payout()`.
- Separate game rules, display logic, and persistence into different Python files.
- Implement Split, Surrender, and Insurance.
- Improve the robot strategies.
- Add a round history and statistics for wins and losses.
- Improve save-file validation and error handling.

---

## Project Context

Educational project developed as part of the MIAGE APC program at Université Toulouse 1 Capitole. The authors and project context are based on the supplied project documents.
