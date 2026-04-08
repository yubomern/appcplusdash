import random 

from unittest.mock import Mock 


days = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri' , 'sat']
 
random.choice = Mock(return_value='wed')
print(random.choice())

import unittest
import random
import re
import os
import tkinter as tk
from tkinter import Label
from unittest.mock import Mock, patch, mock_open


# -------------------------------------------------------
# SIMPLE FUNCTIONS UNDER TEST
# -------------------------------------------------------

def read_file(path: str) -> str:
    """Simple file-reader function."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def extract_pattern(text: str, pattern: str):
    """Simple regex matcher."""
    return re.findall(pattern, text)


# -------------------------------------------------------
# UNIT TESTS (ALL IN ONE FILE)
# -------------------------------------------------------

class TestQAApplication(unittest.TestCase):

    # -----------------------
    # random.choice mock
    # -----------------------
    def test_random_choice_mock(self):
        random.choice = Mock(return_value="wed")
        self.assertEqual(random.choice(), "wed")

    def test_random_choice_patch(self):
        days = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat']
        with patch('random.choice', return_value='wed'):
            self.assertEqual(random.choice(days), "wed")

    # -----------------------
    # File reading tests
    # -----------------------
    def test_read_file_mock(self):
        mock_data = "abc 123 xyz 456"

        with patch("builtins.open", mock_open(read_data=mock_data)):
            with patch("os.path.exists", return_value=True):
                content = read_file("dummy.txt")
                self.assertEqual(content, mock_data)

    def test_read_file_not_found(self):
        with patch("os.path.exists", return_value=False):
            with self.assertRaises(FileNotFoundError):
                read_file("missing.txt")

    # -----------------------
    # Regex tests
    # -----------------------
    def test_regex_match_numbers(self):
        txt = "id=123 code=99 x=555"
        res = extract_pattern(txt, r"\d+")
        self.assertEqual(res, ["123", "99", "555"])

    def test_regex_match_words(self):
        txt = "apple banana orange"
        res = extract_pattern(txt, r"[a-z]+")
        self.assertEqual(res, ["apple", "banana", "orange"])

    # -----------------------
    # Integration test
    # -----------------------
    def test_integration(self):
        file_data = "name: ayoub, age: 31"
        with patch("builtins.open", mock_open(read_data=file_data)):
            with patch("os.path.exists", return_value=True):
                txt = read_file("x.txt")
                res = extract_pattern(txt, r"\d+")
                self.assertEqual(res, ["31"])


# -------------------------------------------------------
# TKINTER GUI TO DISPLAY TEST RESULTS
# -------------------------------------------------------

def show_gui(ok: bool):
    root = tk.Tk()
    root.title("QA Test Status")

    color = "green" if ok else "red"
    text = "ALL TESTS PASSED ✔" if ok else "TESTS FAILED ✖"

    Label(root, text=text, font=("Arial", 20), fg=color).pack(padx=20, pady=20)

    root.mainloop()


# -------------------------------------------------------
# MAIN EXECUTION
# -------------------------------------------------------

if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestQAApplication)
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    # Show Tkinter GUI
    show_gui(result.wasSuccessful())
