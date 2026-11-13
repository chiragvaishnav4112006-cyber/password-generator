# Random Password Generator (Python)

Strong, random passwords based on your own criteria. Two versions:

| File | Level | Tech |
|------|-------|------|
| `password_generator_cli.py` | Beginner (command line) | `random`, `string` |
| `password_generator_gui.py` | Advanced (GUI) | `secrets`, `tkinter`, `pyperclip` |

## Features

**CLI**
- Length prompt (minimum 8) with input validation
- Choose character types (at least 2 of: uppercase, lowercase, numbers, symbols)
- Generate another password without restarting

**GUI**
- Slider + spinbox for length, checkboxes for character types
- Cryptographically secure generation using `secrets`
- Strength indicator (Weak / Medium / Strong)
- At least one character from every selected type is guaranteed
- Auto-copy to clipboard + "Copy to Clipboard" button
- Option to exclude ambiguous characters (`0 O o 1 l I |`)
- Last 5 passwords shown for the session only (never saved to disk)

## Setup

```bash
git clone https://github.com/<your-username>/password-generator.git
cd password-generator
pip install -r requirements.txt
```

## Run

```bash
python password_generator_cli.py   # command-line version
python password_generator_gui.py   # GUI version
```

> On Linux, install tkinter with `sudo apt install python3-tk`, and `xclip` or `xsel` for pyperclip.

## Security note

The CLI version uses `random` (not cryptographically secure) because the beginner brief requires it.
Use the GUI version (`secrets`) for passwords you actually plan to use.
