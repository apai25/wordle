from solvers.base_solver import BaseSolver

class ManualSolver(BaseSolver):
    def guess(self) -> str:
        """
        Guesses a word based on current knowledge, using user input.

        Returns:
            The word to guess.
        """
        return input("Enter your guess: ")
