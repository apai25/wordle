from solvers.base_solver import BaseSolver
from wordle import Wordle
from typing import Dict, List
from collections import defaultdict
import math
import multiprocessing as mp

class EntropyOptimalSolver(BaseSolver):
    def guess(self) -> str:
        """
        Guesses a word based on current knowledge, using the strategy that maximizes the entropy of the feedback.

        Returns:
            The word to guess.
        """
        if len(self.valid_words) == 1:
            return self.valid_words[0]

        guess_to_feedback_cnts: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        with mp.Pool(mp.cpu_count()) as pool:
            futures = [pool.apply_async(EntropyOptimalSolver._compute_feedback_cnts, (guess_word, self.valid_words)) for guess_word in self.words]
            for future in futures:
                guess_word, feedback_cnts = future.get()
                guess_to_feedback_cnts[guess_word] = feedback_cnts
        
        guess_to_entropy: Dict[str, float] = {}
        for guess_word, feedback_cnts in guess_to_feedback_cnts.items():
            entropy = 0
            for feedback_cnt in feedback_cnts.values():
                p = feedback_cnt / len(self.valid_words)
                entropy += -p * math.log2(p)
            guess_to_entropy[guess_word] = entropy

        return max(guess_to_entropy.items(), key=lambda x: x[1])[0]

    @staticmethod
    def _compute_feedback_cnts(guess_word: str, candidate_words: List[str]) -> Dict[str, int]:
        feedback_cnts: Dict[str, int] = defaultdict(int)
        for candidate_word in candidate_words:
            feedback = Wordle.get_feedback(guess_word, candidate_word)
            feedback_str = "".join(str(x) for x in feedback)
            feedback_cnts[feedback_str] += 1
        return guess_word, feedback_cnts
