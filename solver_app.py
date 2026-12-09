#!/usr/bin/env python3
"""
COSC 3320 Exam 2 Solver - Tkinter GUI front-end for the exam2-openbook scripts.

Type a command like  Inverse(131072, 32765)  and press Enter / Run.
Output is shown in the window AND written to exam2-openbook/notes.txt
(each run replaces the file's contents with the newest result).
"""
import ast
import builtins
import contextlib
import datetime
import io
import os
import re
import sys
import tkinter as tk
from tkinter import ttk, messagebox

import avl_theory
import bst_avl
import bst_print
import euclid_inv
import hanoi
import heapsort_builder
import huffman_builder
import sorted_check


def notes_path():
    # binary lives in exam2-openbook/app/dist or exam2-openbook/; notes go in exam2-openbook/
    base = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
    for d in (base, os.path.dirname(base), os.path.dirname(os.path.dirname(base))):
        if os.path.basename(d) == "exam2-openbook":
            return os.path.join(d, "notes.txt")
    return os.path.join(os.path.expanduser("~/Classes/COSC3320/exam2-openbook"), "notes.txt")


# ------------------------------------------------------------------ commands
HELP = [
    # (name, template, description)
    ("Hanoi", 'Hanoi({St,A1,A2,A3,De}, {(St,De),(De,A1),(A1,A2),(A2,A3),(A3,St)})',
     "Q1 directed Hanoi. Optional: Hanoi(V, E, start, dest)"),
    ("Inverse", "Inverse(131072, 32765)", "Q5 multiplicative inverse via Euclid: Inverse(a, m)"),
    ("BST", 'BST("5 6 7 8 9 1 2 3 4 0", "5 4 6 1")', "Q6(A) plain BST: BST(inserts, deletes[, pred=1])"),
    ("AVL", 'AVL("5 6 7 8 9 1 2 3 4 0", "6 2 8 4")', "Q6(B) AVL w/ rotations: AVL(inserts, deletes[, pred=1])"),
    ("Both", 'Both("5 6 7 8 9 1 2 3 4 0", "5 4 6 1", "6 2 8 4")',
     "Q6 A+B: Both(inserts, bst_deletes, avl_deletes[, both=1])"),
    ("NoRebal", "NoRebal(2)", "Q4 AVL height h, delete x w/o rebalancing"),
    ("Print", "Print(desc)", "Q3 print search tree asc/desc. Print(desc, 5 6 7 ...)"),
    ("Huffman", 'Huffman("a:.15 b:.05 c:.10 d:.20 e:.05 f:.15 g:.10 h:.10 i:.10")', "Q7 Huffman code + expected length"),
    ("Sorted", "Sorted(10)", "Q8 least comparisons to decide sorted (n-1)"),
    ("Heap", 'Heap("10 1 3 2 8 5 6 4 7 9")', "Q9 HeapSort trace"),
    ("Paths", "Paths(20)", "Q10 AVL longest/shortest path for n nodes. Height form: PathsH(5)"),
    ("PathsH", "PathsH(5)", "Q10 given height h"),
]


def split_args(s):
    """Split on top-level commas (respecting (), {}, [], quotes)."""
    out, depth, cur, q = [], 0, "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
            cur += ch
        elif ch in "({[":
            depth += 1
            cur += ch
        elif ch in ")}]":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    pos, kw = [], {}
    for a in out:
        m = re.match(r"^([A-Za-z_]\w*)\s*=\s*(.*)$", a)
        if m:
            kw[m.group(1).lower()] = unq(m.group(2))
        else:
            pos.append(unq(a))
    return pos, kw


def unq(a):
    a = a.strip()
    if len(a) >= 2 and a[0] == a[-1] and a[0] in "\"'":
        try:
            return str(ast.literal_eval(a))
        except Exception:
            return a[1:-1]
    return a


def truthy(v):
    return str(v).lower() in ("1", "true", "yes", "y", "pred", "on")


def build(cmd):
    """Return (module, argv list) for a command string."""
    m = re.match(r"^\s*([A-Za-z_]\w*)\s*\((.*)\)\s*$", cmd, re.S)
    if not m:
        raise ValueError("Format:  Name(args)   e.g.  Inverse(131072, 32765)")
    name, body = m.group(1).lower(), m.group(2)
    pos, kw = split_args(body)
    if name == "hanoi":
        if len(pos) < 2:
            raise ValueError("Hanoi(V, E[, start, dest])")
        return hanoi, pos[:4]
    if name in ("inverse", "inv", "euclid"):
        return euclid_inv, [re.sub(r"\s", "", pos[0]), re.sub(r"\s", "", pos[1])]
    if name in ("bst", "avl", "both"):
        ins = kw.get("insert", pos[0] if pos else "")
        argv = ["--mode", name, "--insert", ins]
        if name == "both":
            bd = kw.get("bst_delete", pos[1] if len(pos) > 1 else "")
            ad = kw.get("avl_delete", pos[2] if len(pos) > 2 else bd)
            argv += ["--bst-delete", bd, "--avl-delete", ad]
        else:
            argv += ["--delete", kw.get("delete", pos[1] if len(pos) > 1 else "")]
        if truthy(kw.get("pred", "0")):
            argv.append("--pred")
        if truthy(kw.get("both", "0")) or truthy(kw.get("both_conventions", "0")):
            argv.append("--both-conventions")
        return bst_avl, argv
    if name in ("norebal", "nodel"):
        return avl_theory, ["nodel"] + ([pos[0]] if pos else [])
    if name == "paths":
        return avl_theory, ["paths", pos[0]]
    if name == "pathsh":
        return avl_theory, ["paths", "--h", pos[0]]
    if name == "print":
        return bst_print, [pos[0] if pos else "asc"] + " ".join(pos[1:]).split()
    if name == "huffman":
        return huffman_builder, [" ".join(pos)]
    if name == "sorted":
        return sorted_check, pos[:1]
    if name in ("heap", "heapsort"):
        return heapsort_builder, " ".join(pos).replace(",", " ").split()
    raise ValueError(f"Unknown function '{m.group(1)}'. Click a function button to see the format.")


def run_command(cmd):
    mod, argv = build(cmd)
    buf = io.StringIO()
    old_argv, old_input = sys.argv, builtins.input

    def no_input(prompt=""):
        raise RuntimeError(f"script needed more input ({prompt.strip()}) - add it as an argument")

    sys.argv = [mod.__name__] + [str(a) for a in argv]
    builtins.input = no_input
    try:
        with contextlib.redirect_stdout(buf):
            try:
                mod.main()
            except SystemExit:
                pass
            except Exception as e:  # show error inside output
                print(f"\nERROR: {type(e).__name__}: {e}")
    finally:
        sys.argv, builtins.input = old_argv, old_input
    return buf.getvalue()


# ------------------------------------------------------------------ GUI
# CASIO fx-991MS style
BODY = "#2e3c55"        # navy calculator body
BODY_DK = "#26334a"     # nav band
TOP = "#0d1015"         # glossy black top panel
SOLAR = "#12121a"       # solar cells
SILVER = "#a8adb3"      # screen bezel
LCD = "#b6b9a8"         # LCD background (gray-green)
LCD_TXT = "#222a37"     # LCD text (dark navy)
LCD_DIM = "#5a6055"
KEY_FN = "#3b4759"      # dark function keys
KEY_FN_ACT = "#4b5a70"
KEY_OP = "#424c5c"      # operator keys
KEY_OP_ACT = "#525e70"
KEY_NUM = "#ccd0d4"     # silver digit keys
KEY_NUM_ACT = "#e4e7ea"
KEY_NUM_FG = "#1c2230"
RED = "#c2463c"         # DEL / AC
RED_ACT = "#d65a4e"
GOLD = "#d8b13c"
PINK = "#d9848b"
WHITE = "#f2f4f6"

# scientific-key face -> exam function it runs (name printed in gold above)
FKEYS = [
    ("x⁻¹", "Inverse"), ("√", "Print"), ("x²", "NoRebal"), ("log", "Heap"),
    ("ln", "Sorted"), ("hyp", "Hanoi"),
    ("sin", "BST"), ("cos", "AVL"), ("tan", "Both"), ("a b/c", "Huffman"),
    ("x■", "Paths"), ("10^x", "PathsH"),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("COSC 3320 Exam Solver")
        self.geometry(f"640x{min(900, self.winfo_screenheight() - 100)}")
        self.minsize(540, 860)
        self.configure(bg=BODY)
        self.notes = notes_path()
        self.history, self.hpos = [], 0

        try:  # LCD-toned scrollbars
            ttk.Style().theme_use("clam")
            ttk.Style().configure("TScrollbar", background="#9aa096", troughcolor=LCD,
                                  bordercolor=LCD, arrowcolor=LCD_TXT)
        except tk.TclError:
            pass

        # ---- glossy black top panel: logo + solar strip -------------------
        top = tk.Frame(self, bg=TOP, highlightthickness=1, highlightbackground="#000000")
        top.pack(fill="x")
        inner = tk.Frame(top, bg=TOP)
        inner.pack(fill="x", padx=18, pady=(12, 8))

        left = tk.Frame(inner, bg=TOP)
        left.pack(side="left", anchor="n")
        tk.Label(left, text="CASIO - OSS", bg=TOP, fg=WHITE,
                 font=("Helvetica", 18, "bold")).pack(anchor="w")
        mrow = tk.Frame(left, bg=TOP)
        mrow.pack(anchor="w")
        tk.Label(mrow, text="FX-991MS", bg=TOP, fg="#aebbd4",
                 font=("Helvetica", 12, "bold italic")).pack(side="left")
        tk.Label(mrow, text=" S·V.P.A.M.", bg=TOP, fg=GOLD,
                 font=("Helvetica", 9, "bold italic")).pack(side="left", pady=(5, 0))

        right = tk.Frame(inner, bg=TOP)
        right.pack(side="right", anchor="n")
        solar = tk.Frame(right, bg="#3a3d46", highlightthickness=1,
                         highlightbackground="#4a4d56")
        solar.pack(anchor="e")
        for _ in range(4):
            cell = tk.Frame(solar, width=26, height=14, bg=SOLAR,
                            highlightthickness=1, highlightbackground="#43464f")
            cell.pack(side="left", padx=(1, 0), pady=1)
            cell.pack_propagate(False)
        tk.Label(right, text="TWO WAY POWER", bg=TOP, fg="#c8ccd4",
                 font=("Helvetica", 7)).pack(anchor="e", pady=(2, 0))

        # ---- silver bezel + gray-green LCD (input line top, result below) -
        bezel = tk.Frame(self, bg=SILVER)
        bezel.pack(fill="both", expand=True, padx=10, pady=(4, 4))
        lcd = tk.Frame(bezel, bg=LCD)
        lcd.pack(fill="both", expand=True, padx=4, pady=4)

        inrow = tk.Frame(lcd, bg=LCD)
        inrow.pack(fill="x", padx=8, pady=(4, 0))
        self.entry = tk.Entry(inrow, bg=LCD, fg=LCD_TXT,
                              font=("DejaVu Sans Mono", 12), relief="flat", bd=0,
                              insertbackground=LCD_TXT, highlightthickness=0)
        self.entry.pack(side="left", fill="x", expand=True)
        tk.Label(inrow, text="SCI", bg=LCD, fg=LCD_DIM,
                 font=("Helvetica", 8, "bold")).pack(side="right", padx=(4, 2))
        self.entry.bind("<Return>", lambda e: self.run())
        self.entry.bind("<Up>", lambda e: self.hist(-1))
        self.entry.bind("<Down>", lambda e: self.hist(1))

        outframe = tk.Frame(lcd, bg=LCD)
        outframe.pack(fill="both", expand=True, padx=8, pady=(2, 6))
        self.out = tk.Text(outframe, bg=LCD, fg=LCD_TXT, height=6,
                           font=("DejaVu Sans Mono", 13), wrap="none", undo=False,
                           relief="flat", bd=0, highlightthickness=0,
                           insertbackground=LCD_TXT, selectbackground="#8fa08a",
                           spacing1=1, spacing3=1)
        self.out.tag_configure("dim", foreground=LCD_DIM)
        ys = ttk.Scrollbar(outframe, orient="vertical", command=self.out.yview)
        xs = ttk.Scrollbar(outframe, orient="horizontal", command=self.out.xview)
        self.out.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right", fill="y")
        xs.pack(side="bottom", fill="x")
        self.out.pack(fill="both", expand=True)

        self.status = tk.Label(self, text=f"Output is written to: {self.notes}",
                               bg=BODY, fg="#93a0b8", font=("Helvetica", 8), anchor="w")
        self.status.pack(fill="x", padx=16, pady=(0, 2))

        # ---- nav band: SHIFT ALPHA (REPLAY) MODE ON ------------------------
        nav = tk.Frame(self, bg=BODY_DK)
        nav.pack(fill="x", padx=10, pady=(2, 4))
        for c in range(5):
            nav.columnconfigure(c, weight=1, uniform="nav")

        def navkey(col, face, color, cmd, sub=None):
            cell = tk.Frame(nav, bg=BODY_DK)
            cell.grid(row=0, column=col, sticky="nsew", padx=4, pady=4)
            if sub:
                tk.Label(cell, text=sub, bg=BODY_DK, fg=GOLD,
                         font=("Helvetica", 7, "bold")).pack()
            tk.Button(cell, text=face, font=("Helvetica", 10, "bold"),
                      bg="#39424e", fg=color, activebackground="#46505c",
                      activeforeground=color, relief="raised", bd=1,
                      cursor="hand2", command=cmd).pack(fill="x", ipady=3, pady=(1, 0))

        navkey(0, "SHIFT", GOLD, self.show_help)
        navkey(1, "ALPHA", PINK, self.clear_in)
        navkey(3, "MODE", WHITE, self.clear_out, sub="CLR")
        navkey(4, "ON", WHITE, lambda: self.entry.focus())

        rp = tk.Canvas(nav, width=80, height=80, bg=BODY_DK, highlightthickness=0)
        rp.grid(row=0, column=2, rowspan=2, padx=2)
        rp.create_oval(3, 3, 77, 77, fill="#3d5378", outline="#151d2e", width=2)
        rp.create_polygon(40, 12, 32, 25, 48, 25, fill=WHITE, outline="")
        rp.create_polygon(40, 68, 32, 55, 48, 55, fill=WHITE, outline="")
        rp.create_polygon(12, 40, 25, 32, 25, 48, fill=WHITE, outline="")
        rp.create_polygon(68, 40, 55, 32, 55, 48, fill=WHITE, outline="")
        rp.create_text(40, 40, text="REPLAY", fill=GOLD, font=("Helvetica", 6, "bold"))

        def replay(e):
            dx, dy = e.x - 40, e.y - 40
            if abs(dx) > abs(dy):
                i = self.entry.index("insert")
                if dx < 0 and i > 0:
                    self.entry.icursor(i - 1)
                elif dx > 0:
                    self.entry.icursor(i + 1)
            else:
                self.hist(-1 if dy < 0 else 1)
            self.entry.focus()

        rp.bind("<Button-1>", replay)

        # ---- function keys with gold Q-hints -------------------------------
        fn = tk.Frame(self, bg=BODY)
        fn.pack(fill="x", padx=12, pady=(4, 0))
        for c in range(6):
            fn.columnconfigure(c, weight=1, uniform="f")
        hmap = {n: (t, d) for n, t, d in HELP}
        for i, (face, name) in enumerate(FKEYS):
            tmpl, desc = hmap[name]
            cell = tk.Frame(fn, bg=BODY)
            cell.grid(row=i // 6, column=i % 6, sticky="nsew", padx=3, pady=2)
            tk.Label(cell, text=name, bg=BODY, fg=GOLD,
                     font=("Helvetica", 7, "bold")).pack(pady=(3, 0))
            tk.Button(cell, text=face, font=("Helvetica", 11, "bold"),
                      bg=KEY_FN, fg=WHITE, activebackground=KEY_FN_ACT,
                      activeforeground=WHITE, relief="raised", bd=1,
                      cursor="hand2",
                      command=lambda t=tmpl, d=desc: self.insert(t, d)
                      ).pack(fill="x", ipady=2)

        # ---- 5-column keypad, red DEL/AC top-right (fx-991MS layout) -------
        kp = tk.Frame(self, bg=BODY)
        kp.pack(fill="x", padx=12, pady=(6, 10))
        for c in range(5):
            kp.columnconfigure(c, weight=1, uniform="k")

        def kbtn(row, col, text, cmd, bg=KEY_NUM, fg=KEY_NUM_FG,
                 ab=KEY_NUM_ACT, font=("Helvetica", 12, "bold"), ipady=4):
            tk.Button(kp, text=text, font=font, bg=bg, fg=fg,
                      activebackground=ab, activeforeground=fg,
                      relief="raised", bd=1, cursor="hand2", command=cmd
                      ).grid(row=row, column=col, sticky="nsew", padx=2, pady=2, ipady=ipady)

        op = dict(bg=KEY_OP, fg=WHITE, ab=KEY_OP_ACT, font=("Helvetica", 11, "bold"))
        kbtn(0, 0, "7", self._k("7"))
        kbtn(0, 1, "8", self._k("8"))
        kbtn(0, 2, "9", self._k("9"))
        kbtn(0, 3, "DEL", self.backspace, bg=RED, fg=WHITE, ab=RED_ACT,
             font=("Helvetica", 10, "bold"))
        kbtn(0, 4, "AC", self.clear_out, bg=RED, fg=WHITE, ab=RED_ACT,
             font=("Helvetica", 10, "bold"))
        kbtn(1, 0, "4", self._k("4"))
        kbtn(1, 1, "5", self._k("5"))
        kbtn(1, 2, "6", self._k("6"))
        kbtn(1, 3, "(", self._k("("), **op)
        kbtn(1, 4, ")", self._k(")"), **op)
        kbtn(2, 0, "1", self._k("1"))
        kbtn(2, 1, "2", self._k("2"))
        kbtn(2, 2, "3", self._k("3"))
        kbtn(2, 3, ",", self._k(","), **op)
        kbtn(2, 4, '"', self._k('"'), **op)
        kbtn(3, 0, "0", self._k("0"))
        kbtn(3, 1, ".", self._k("."))
        kbtn(3, 2, "space", self._k(" "), font=("Helvetica", 9, "bold"))
        kbtn(3, 3, "Ans", self.ans, font=("Helvetica", 10, "bold"))
        kbtn(3, 4, "=", self.run, font=("Helvetica", 12, "bold"))

        self.out.insert("end", "0")
        self.entry.focus()

    def _k(self, ch):
        return lambda: self.key(ch)

    def key(self, ch):
        self.entry.insert(self.entry.index("insert"), ch)
        self.entry.focus()

    def backspace(self):
        i = self.entry.index("insert")
        if i > 0:
            self.entry.delete(i - 1)
        self.entry.focus()

    def clear_out(self):
        self.out.delete("1.0", "end")

    def clear_in(self):
        self.entry.delete(0, "end")
        self.entry.focus()

    def ans(self):
        if self.history:
            self.entry.delete(0, "end")
            self.entry.insert(0, self.history[-1])
        self.entry.focus()

    def show_help(self):
        self.out.delete("1.0", "end")
        self.out.insert("end", "?Name() shows help for one function.\n\n", "dim")
        for name, tmpl, desc in HELP:
            self.out.insert("end", f"  {tmpl}\n")
            self.out.insert("end", f"      {desc}\n", "dim")
        self.status.config(text="help")

    def help_for(self, query):
        hmap = {n.lower(): (n, t, d) for n, t, d in HELP}
        hmap.update({"inv": hmap["inverse"], "euclid": hmap["inverse"],
                     "heapsort": hmap["heap"], "nodel": hmap["norebal"]})
        m = re.match(r"^[A-Za-z_]\w*", query.strip())
        key = m.group(0).lower() if m else ""
        if not key:
            self.show_help()
            return
        self.out.delete("1.0", "end")
        if key in hmap:
            name, tmpl, desc = hmap[key]
            self.out.insert("end", f">>> ?{name}\n\n")
            self.out.insert("end", f"{tmpl}\n")
            self.out.insert("end", f"      {desc}\n", "dim")
            self.status.config(text=desc)
        else:
            self.out.insert("end", f"no help for '{query.strip()}'\n\n", "dim")
            self.out.insert("end", "  " + "  ".join(n for n, _, _ in HELP) + "\n", "dim")
            self.status.config(text="unknown function")

    def insert(self, tmpl, desc):
        self.entry.delete(0, "end")
        self.entry.insert(0, tmpl)
        self.status.config(text=desc)
        self.entry.focus()

    def hist(self, d):
        if not self.history:
            return
        self.hpos = max(0, min(len(self.history) - 1, self.hpos + d))
        self.entry.delete(0, "end")
        self.entry.insert(0, self.history[self.hpos])

    def run(self):
        cmd = self.entry.get().strip()
        if not cmd:
            return
        if cmd.startswith("?"):          # ?Inverse() -> help on the LCD
            self.help_for(cmd[1:])
            return
        self.history.append(cmd)
        self.hpos = len(self.history)
        try:
            text = run_command(cmd)
        except Exception as e:
            messagebox.showerror("Bad command", str(e))
            return
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        block = f"\n{'#' * 70}\n# {stamp}   >>> {cmd}\n{'#' * 70}\n{text}\n"
        try:
            with open(self.notes, "w", encoding="utf-8") as f:   # overwrite: keep only newest output
                f.write(block)
            saved = f"saved to {self.notes}"
        except OSError as e:
            saved = f"could NOT save notes: {e}"
        self.status.config(text=saved)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":     # headless test: solver --cli "Inverse(5,7)"
        cmd = " ".join(sys.argv[2:])
        text = run_command(cmd)
        with open(notes_path(), "w", encoding="utf-8") as f:
            f.write(f"\n# >>> {cmd}\n{text}\n")
        print(text)
        return
    App().mainloop()


if __name__ == "__main__":
    main()
