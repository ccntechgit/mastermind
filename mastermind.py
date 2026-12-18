#!/usr/bin/env python3
"""Mastermind: a terminal code-breaking game. Python 3.8+, no dependencies.

Play as the codebreaker against the computer, or think up a code and let the
computer try to break it.
"""
import argparse
import itertools
import os
import random
import sys

PALETTE = [
    ("R", "Red", 41),
    ("G", "Green", 42),
    ("B", "Blue", 44),
    ("Y", "Yellow", 43),
    ("O", "Orange", 45),
    ("P", "Purple", 46),
    ("W", "White", 47),
    ("K", "Black", 40),
]
LETTERS = [p[0] for p in PALETTE]


def use_color():
    return sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def peg(letter):
    """Render one code peg, as a colored block when the terminal supports it."""
    if not use_color():
        return letter
    code = next(c for l, _, c in PALETTE if l == letter)
    fg = 30 if letter in "YWG" else 97
    return f"\033[{fg};{code}m {letter} \033[0m"


def feedback(secret, guess):
    """Return (black, white): exact matches and right-color-wrong-place matches."""
    black = sum(s == g for s, g in zip(secret, guess))
    common = sum(min(secret.count(c), guess.count(c)) for c in set(secret))
    return black, common - black


def fmt_feedback(black, white):
    if use_color():
        return "\033[1m●\033[0m " * black + "○ " * white or "(none)"
    return "B" * black + "W" * white or "-"


def all_codes(letters, length, duplicates):
    if duplicates:
        return ["".join(c) for c in itertools.product(letters, repeat=length)]
    return ["".join(c) for c in itertools.permutations(letters, length)]


def parse_code(text, letters, length, duplicates):
    """Parse input like 'RGBY' or 'r g b y'. Returns (code, error); one is None."""
    code = "".join(text.upper().split())
    if len(code) != length:
        return None, f"Enter exactly {length} pegs."
    bad = sorted(set(code) - set(letters))
    if bad:
        return None, f"Unknown color(s): {' '.join(bad)}. Use: {' '.join(letters)}"
    if not duplicates and len(set(code)) != length:
        return None, "No repeated colors in this game."
    return code, None


def first_guess(letters, length, duplicates):
    """Classic opener: two colors split down the middle (e.g. RRGG)."""
    if not duplicates or len(letters) < 2:
        return "".join(letters[:length])
    half = length // 2 or 1
    return (letters[0] * half + letters[1] * (length - half))[:length]


def show_legend(letters):
    names = {l: n for l, n, _ in PALETTE}
    print("Colors: " + "  ".join(f"{peg(l)} {names[l]}" for l in letters))
    print("Feedback: ● right color, right place   ○ right color, wrong place\n")


def play_breaker(args, letters):
    """The human guesses the computer's secret code."""
    secret = random.choice(all_codes(letters, args.pegs, args.duplicates))
    show_legend(letters)
    print(f"I've picked a code of {args.pegs} pegs. You have {args.guesses} guesses.")
    print("Type a guess like RGBY (or 'q' to give up).\n")
    for turn in range(1, args.guesses + 1):
        while True:
            try:
                raw = input(f"Guess {turn:>2}/{args.guesses}: ").strip()
            except EOFError:
                print()
                return False
            if raw.lower() in ("q", "quit", "exit"):
                print("The code was: " + " ".join(peg(c) for c in secret))
                return False
            guess, err = parse_code(raw, letters, args.pegs, args.duplicates)
            if guess:
                break
            print("  " + err)
        b, w = feedback(secret, guess)
        print("          " + " ".join(peg(c) for c in guess) + "   " + fmt_feedback(b, w))
        if b == args.pegs:
            print(f"\nCracked it in {turn} guess{'es' if turn != 1 else ''}!")
            return True
    print("\nOut of guesses. The code was: " + " ".join(peg(c) for c in secret))
    return False


def ask_feedback(guess, length):
    """Ask the human for black/white counts for the computer's guess."""
    while True:
        raw = input("Feedback (right place, wrong place) e.g. '1 2': ").strip()
        parts = raw.replace(",", " ").split()
        if len(parts) == 2 and all(p.isdigit() for p in parts):
            b, w = int(parts[0]), int(parts[1])
            if b + w <= length and not (b == length - 1 and w == 1):
                return b, w
        print(f"  Enter two numbers that add up to at most {length}.")


def play_maker(args, letters):
    """The computer guesses a code the human keeps in their head."""
    show_legend(letters)
    print(f"Think of a code of {args.pegs} pegs. Don't tell me!")
    print("After each guess, tell me how many pegs are right-place and wrong-place.\n")
    candidates = all_codes(letters, args.pegs, args.duplicates)
    guess = first_guess(letters, args.pegs, args.duplicates)
    for turn in range(1, args.guesses + 1):
        print(f"My guess {turn}: " + " ".join(peg(c) for c in guess))
        try:
            b, w = ask_feedback(guess, args.pegs)
        except EOFError:
            print()
            return False
        if b == args.pegs:
            print(f"\nGot it in {turn} guess{'es' if turn != 1 else ''}!")
            return True
        candidates = [c for c in candidates if feedback(c, guess) == (b, w)]
        if not candidates:
            print("\nNo code fits your answers, so one of the feedback entries was wrong.")
            return False
        guess = random.choice(candidates)
    print("\nI ran out of guesses. You win!")
    return False


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mastermind code-breaking game")
    ap.add_argument("--mode", choices=["breaker", "maker"], help="breaker: you guess; maker: computer guesses")
    ap.add_argument("--pegs", type=int, default=4, help="code length (default 4)")
    ap.add_argument("--colors", type=int, default=6, help="number of colors, 2-8 (default 6)")
    ap.add_argument("--guesses", type=int, default=10, help="guesses allowed (default 10)")
    ap.add_argument("--no-duplicates", dest="duplicates", action="store_false", help="forbid repeated colors")
    ap.add_argument("--seed", type=int, help="random seed (for testing)")
    args = ap.parse_args(argv)

    if not 2 <= args.colors <= len(LETTERS):
        ap.error(f"--colors must be 2-{len(LETTERS)}")
    if args.pegs < 1 or args.guesses < 1:
        ap.error("--pegs and --guesses must be positive")
    if not args.duplicates and args.pegs > args.colors:
        ap.error("--pegs can't exceed --colors when duplicates are off")
    if args.seed is not None:
        random.seed(args.seed)
    letters = LETTERS[: args.colors]

    mode = args.mode
    if mode is None:
        print("MASTERMIND\n  1) You break my code\n  2) I break your code")
        try:
            mode = "breaker" if input("Choose 1 or 2: ").strip() != "2" else "maker"
        except EOFError:
            return 0
        print()

    try:
        while True:
            (play_breaker if mode == "breaker" else play_maker)(args, letters)
            if input("\nPlay again? [y/N] ").strip().lower() != "y":
                break
            print()
    except (KeyboardInterrupt, EOFError):
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
