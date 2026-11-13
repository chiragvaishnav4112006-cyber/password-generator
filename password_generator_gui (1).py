"""Task 3 - Random Password Generator (Advanced tier, tkinter GUI).

Features
- Length via slider + spinbox (kept in sync), character-type checkboxes
- `secrets` module (cryptographically secure) instead of `random`
- Strength indicator (bar + Weak / Medium / Strong label)
- Guarantees at least one character from every selected type
- Auto-copy to clipboard on generation (pyperclip, with tkinter fallback)
- Option to exclude ambiguous characters (0 O o 1 l I |)
- Last 5 passwords shown for this session only (never written to disk)

Install the optional dependency with:  pip install pyperclip
"""

import math
import secrets
import string
import tkinter as tk
from collections import deque
from tkinter import messagebox, ttk

try:
    import pyperclip
except ImportError:  # app still works; falls back to tkinter's clipboard
    pyperclip = None

MIN_LENGTH = 8
MAX_LENGTH = 64
HISTORY_SIZE = 5
AMBIGUOUS = set("0Oo1lI|")

CHAR_SETS = {
    "uppercase": string.ascii_uppercase,
    "lowercase": string.ascii_lowercase,
    "numbers": string.digits,
    "symbols": string.punctuation,
}


# ----------------------------------------------------------------------
# Core logic (no GUI code, so it is easy to test)
# ----------------------------------------------------------------------
def build_pools(selected, exclude_ambiguous):
    """Return {type_name: characters} for the selected types."""
    pools = {}
    for name in selected:
        chars = CHAR_SETS[name]
        if exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS)
        pools[name] = chars
    return pools


def generate_password(length, selected, exclude_ambiguous=False):
    """Generate a secure password with >= 1 character from each selected type."""
    if length < MIN_LENGTH:
        raise ValueError(f"Length must be at least {MIN_LENGTH}.")
    if len(selected) < 2:
        raise ValueError("Select at least 2 character types.")

    pools = build_pools(selected, exclude_ambiguous)
    chars = [secrets.choice(pool) for pool in pools.values()]  # guarantee 1 each
    combined = "".join(pools.values())
    chars += [secrets.choice(combined) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)  # CSPRNG shuffle
    return "".join(chars)


def password_strength(length, selected, exclude_ambiguous=False):
    """Return (label, fraction 0-1) based on length and character diversity.

    Uses estimated entropy: length * log2(pool size).
    """
    pool_size = sum(len(p) for p in build_pools(selected, exclude_ambiguous).values())
    if pool_size < 2:
        return "Weak", 0.1
    entropy = length * math.log2(pool_size)
    if entropy < 60:
        return "Weak", max(0.1, entropy / 60 * 0.33)
    if entropy < 90:
        return "Medium", 0.33 + (entropy - 60) / 30 * 0.33
    return "Strong", min(1.0, 0.66 + (entropy - 90) / 60 * 0.34)


# ----------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------
class PasswordGeneratorApp:
    STRENGTH_COLORS = {"Weak": "#d9534f", "Medium": "#f0ad4e", "Strong": "#5cb85c"}

    def __init__(self, root):
        self.root = root
        root.title("Random Password Generator")
        root.resizable(False, False)

        self.length_var = tk.IntVar(value=16)
        self.type_vars = {name: tk.BooleanVar(value=True) for name in CHAR_SETS}
        self.exclude_var = tk.BooleanVar(value=False)
        self.password_var = tk.StringVar()
        self.status_var = tk.StringVar()
        self.history = deque(maxlen=HISTORY_SIZE)

        self._build_widgets()
        # Update the strength bar even when the length is typed by hand
        self.length_var.trace_add("write", lambda *_: self._on_option_change())
        self.generate()  # show a password right away

    def _build_widgets(self):
        frame = ttk.Frame(self.root, padding=15)
        frame.grid()

        # Length controls: slider and spinbox share one variable
        ttk.Label(frame, text="Length:").grid(row=0, column=0, sticky="w")
        ttk.Spinbox(
            frame, from_=MIN_LENGTH, to=MAX_LENGTH, width=5,
            textvariable=self.length_var, command=self._on_option_change,
        ).grid(row=0, column=1, sticky="e")
        scale = tk.Scale(
            frame, from_=MIN_LENGTH, to=MAX_LENGTH, orient="horizontal",
            variable=self.length_var, showvalue=False, length=300,
            command=lambda _v: self._on_option_change(),
        )
        scale.grid(row=1, column=0, columnspan=2, pady=(0, 10))

        # Character types
        types_frame = ttk.LabelFrame(frame, text="Character types (pick at least 2)", padding=8)
        types_frame.grid(row=2, column=0, columnspan=2, sticky="ew")
        for i, name in enumerate(CHAR_SETS):
            ttk.Checkbutton(
                types_frame, text=name.capitalize(), variable=self.type_vars[name],
                command=self._on_option_change,
            ).grid(row=i // 2, column=i % 2, sticky="w", padx=10, pady=2)

        ttk.Checkbutton(
            frame, text="Exclude ambiguous characters (0 O o 1 l I |)",
            variable=self.exclude_var, command=self._on_option_change,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=8)

        # Password output
        ttk.Entry(
            frame, textvariable=self.password_var, font=("Courier", 13),
            width=34, state="readonly", justify="center",
        ).grid(row=4, column=0, columnspan=2, pady=(5, 8))

        # Strength indicator
        self.bar = tk.Canvas(frame, width=300, height=14, bg="#e6e6e6", highlightthickness=0)
        self.bar.grid(row=5, column=0, columnspan=2)
        self.bar_fill = self.bar.create_rectangle(0, 0, 0, 14, width=0, fill="#cccccc")
        self.strength_label = ttk.Label(frame, text="Strength: -")
        self.strength_label.grid(row=6, column=0, columnspan=2, pady=(2, 8))

        # Buttons
        buttons = ttk.Frame(frame)
        buttons.grid(row=7, column=0, columnspan=2)
        ttk.Button(buttons, text="Generate", command=self.generate).grid(row=0, column=0, padx=5)
        ttk.Button(buttons, text="Copy to Clipboard", command=self.copy_current).grid(row=0, column=1, padx=5)

        ttk.Label(frame, textvariable=self.status_var, foreground="#555").grid(
            row=8, column=0, columnspan=2, pady=(6, 0))

        # History (session only, never saved to disk)
        hist_frame = ttk.LabelFrame(frame, text=f"Last {HISTORY_SIZE} passwords (this session only)", padding=6)
        hist_frame.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        self.history_box = tk.Listbox(hist_frame, height=HISTORY_SIZE, width=44, font=("Courier", 10))
        self.history_box.pack()
        self.history_box.bind("<Double-Button-1>", self._copy_from_history)

    # ---- helpers ------------------------------------------------------
    def _selected_types(self):
        return [name for name, var in self.type_vars.items() if var.get()]

    def _current_length(self):
        try:
            length = int(self.length_var.get())
        except (tk.TclError, ValueError):
            return None
        return length if MIN_LENGTH <= length <= MAX_LENGTH else None

    def _on_option_change(self):
        """Update the strength bar live as options change."""
        length, selected = self._current_length(), self._selected_types()
        if length is None or len(selected) < 2:
            self._update_strength(None)
        else:
            self._update_strength(password_strength(length, selected, self.exclude_var.get()))

    def _update_strength(self, result):
        if result is None:
            self.bar.coords(self.bar_fill, 0, 0, 0, 14)
            self.strength_label.config(text="Strength: -")
            return
        label, fraction = result
        self.bar.itemconfig(self.bar_fill, fill=self.STRENGTH_COLORS[label])
        self.bar.coords(self.bar_fill, 0, 0, 300 * fraction, 14)
        self.strength_label.config(text=f"Strength: {label}")

    def _copy(self, text):
        try:
            if pyperclip is not None:
                pyperclip.copy(text)
            else:
                raise RuntimeError("pyperclip not installed")
        except Exception:
            # Fallback so copy still works without pyperclip / system clipboard tool
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
        self.status_var.set("Copied to clipboard")

    # ---- actions ------------------------------------------------------
    def generate(self):
        length, selected = self._current_length(), self._selected_types()
        if length is None:
            messagebox.showerror("Invalid length", f"Length must be between {MIN_LENGTH} and {MAX_LENGTH}.")
            return
        if len(selected) < 2:
            messagebox.showerror("Not enough types", "Please select at least 2 character types.")
            return

        password = generate_password(length, selected, self.exclude_var.get())
        self.password_var.set(password)
        self._update_strength(password_strength(length, selected, self.exclude_var.get()))

        self.history.appendleft(password)
        self.history_box.delete(0, tk.END)
        for item in self.history:
            self.history_box.insert(tk.END, item)

        self._copy(password)  # auto-copy on generation

    def copy_current(self):
        if self.password_var.get():
            self._copy(self.password_var.get())

    def _copy_from_history(self, _event):
        selection = self.history_box.curselection()
        if selection:
            self._copy(self.history_box.get(selection[0]))


def main():
    root = tk.Tk()
    PasswordGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
