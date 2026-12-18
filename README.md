# Mastermind

A terminal version of the classic code-breaking game, written in plain Python 3 with no dependencies. Runs on Ubuntu (or anything with Python 3.8+).

## Run

```bash
python3 mastermind.py
```

Or make it executable: `chmod +x mastermind.py && ./mastermind.py`

## Modes

- **You break my code:** the computer picks a secret code and you guess it. Type guesses like `RGBY`.
- **I break your code:** you think of a code and the computer guesses. Tell it how many pegs are right-place and wrong-place (for example `1 2`).

Feedback: `●` means right color in the right place, `○` means right color in the wrong place. Without a color terminal these show as `B` and `W`.

## Options

| Flag | Meaning | Default |
|------|---------|---------|
| `--mode breaker\|maker` | skip the menu | menu |
| `--pegs N` | code length | 4 |
| `--colors N` | number of colors (2-8) | 6 |
| `--guesses N` | guesses allowed | 10 |
| `--no-duplicates` | no repeated colors in a code | off |
| `--seed N` | fixed random seed | none |

Colors: R red, G green, B blue, Y yellow, O orange, P purple, W white, K black.

## Tests

```bash
python3 -m unittest -v
```

## License

MIT. Mastermind is a trademark of its respective owners; this is an unaffiliated fan implementation.
