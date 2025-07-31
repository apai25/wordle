from pathlib import Path
from wordle import Wordle
from solvers.base_solver import BaseSolver
from typing import Optional

class Runner:
    """
    Class for running a Wordle game with a solver.
    """

    def __init__(self, words_path: Path, solver: BaseSolver, target_word: Optional[str] = None):
        self.wordle = Wordle(words_path)
        self.solver = solver

        if target_word:
            self.wordle.reset_with_target_word(target_word)

    def run(self):
        """
        Runs through a Wordle game using the solver of choice.
        """
        while not self.wordle.game_over():
            print(f"===== Guesses left: {self.wordle.MAX_GUESSES - self.wordle.num_guesses} =====")
            guess = self.solver.guess()
            print(f"Guess: {guess}")

            try:
                feedback = self.wordle.guess(guess)
                print(f"Feedback: {feedback}")
            except ValueError as e:
                print(e)
                print("Please try again.")
                continue

            self.solver.update_knowledge(guess, feedback)
        print(f"===== Guesses left: {self.wordle.MAX_GUESSES - self.wordle.num_guesses} =====")

        if self.wordle.won:
            print(f"Game won! The word was {self.wordle.target_word}")
        else:
            print(f"Game lost! The word was {self.wordle.target_word}")
