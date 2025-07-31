from collections import defaultdict
from typing import Dict, List, Set
from pathlib import Path

class BaseSolver:
    """
    Base class for all Wordle solvers.

    Attributes:
        words (List[str]): The list of all words.
        guesses (List[str]): The list of guesses made by the solver thus far.
        valid_words (List[str]): The list of words that are still valid given current knowledge.
        pos_to_letter (Dict[int, str]): Maps index to known letter at that index.
        letter_to_invalid_pos (Dict[str, Set[int]]): Maps letter to list of invalid indexes.
        min_letter_freqs (Dict[str, int]): Maps letter to minimum freq of that letter in the target word.
        max_letter_freqs (Dict[str, int]): Maps letter to maximum freq of that letter in the target word.
    """
    def __init__(self, words_path: Path):
        """
        Initialize the solver.

        Args:
            words_path (Path): Path to the file containing the words.
        """
        with open(words_path, "r") as file:
            self.words: List[str] = [line.strip() for line in file.readlines()]
        self.reset()
    
    def reset(self) -> None:
        """
        Resets the solver to its initial state (see attributes above).
        """
        self.guesses: List[str] = []
        self.valid_words: List[str] = self.words.copy()
        self.pos_to_letter: Dict[int, str] = {}
        self.letter_to_invalid_pos: Dict[str, Set[int]] = defaultdict(set)
        self.min_letter_freqs: Dict[str, int] = defaultdict(int)
        self.max_letter_freqs: Dict[str, int] = defaultdict(lambda: 5)

    def update_knowledge(self, guess: str, feedback: List[int]) -> None:
        """
        Updates the solver's knowledge based on the guess and feedback.

        Args:
            guess (str): The guess made by the solver.
            feedback (List[int]): The feedback for the guess.
        """
        self.guesses.append(guess)

        for i, letter in enumerate(guess):
            if feedback[i] == 2:
                self.pos_to_letter[i] = letter
            else:
                self.letter_to_invalid_pos[letter].add(i)

        guess_letter_present_freqs: Dict[str, int] = defaultdict(int)
        for i, letter in enumerate(guess):
            if feedback[i] in (1, 2):
                guess_letter_present_freqs[letter] += 1

        for letter, freq in guess_letter_present_freqs.items():
            self.min_letter_freqs[letter] = max(self.min_letter_freqs[letter], freq)

        for i, letter in enumerate(guess):
            if feedback[i] == 0:
                self.max_letter_freqs[letter] = min(self.max_letter_freqs[letter], guess_letter_present_freqs[letter])

        self.valid_words = [word for word in self.valid_words if self._is_word_valid(word)]

    def _is_word_valid(self, word: str) -> bool:
        """
        Checks if a word is valid given current knowledge.

        Args:
            word (str): The word to check.

        Returns:
            True if the word is valid given current knowledge, False otherwise.
        """
        for i, letter in enumerate(word):
            if i in self.pos_to_letter and word[i] != self.pos_to_letter[i]:
                return False
            if i in self.letter_to_invalid_pos.get(letter, set()):
                return False

        letter_freqs: Dict[str, int] = defaultdict(int)
        for letter in word:
            letter_freqs[letter] += 1

        for letter, freq in letter_freqs.items():
            if not (self.min_letter_freqs[letter] <= freq <= self.max_letter_freqs[letter]):
                return False

        return True

    def guess(self) -> str:
        """
        Guesses a word based on current knowledge.
        """
        raise NotImplementedError("Subclasses must implement this method")
