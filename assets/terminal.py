#!/usr/bin/env python3
import argparse
import os
import re
import sys
import time

WIDTH = 80
ANSI_RE = re.compile(r"\033\[[0-9;]*m")


class Theme:
    def __init__(self, use_color=True):
        if use_color:
            self.RESET = "\033[0m"
            self.BOLD = "\033[1m"
            self.DIM = "\033[2m"
            self.ITALIC = "\033[3m"
            self.CYAN = "\033[96m"
            self.WHITE = "\033[97m"
            self.GRAY = "\033[90m"
        else:
            self.RESET = ""
            self.BOLD = ""
            self.DIM = ""
            self.ITALIC = ""
            self.CYAN = ""
            self.WHITE = ""
            self.GRAY = ""


# Side-by-side logo + wordmark from ./assets/devanshrajesh-dark.svg (72x5)
HERO_LOGO_COLS = 19
HERO_ASCII = [
    "⠀⠀⠀⠀⠀⠀⢸⣿⡟⣴⣿⣿⣿⣿⣿⣷⡄",
    "⠀⣠⣤⣤⣤⣤⣿⣿⢣⣿⣿⠉⠉⠉⣽⣿⡇⠀⠀⠀⡤⢤⣄⠀⢠⡤⠤⠠⡄⠀⣠⠀⢀⣤⠀⠀⣤⡀⢠⡄⢀⡤⠤⠀⣤⠀⢠⡄⠀⠀⢠⡤⣄⠀⠀⣠⡀⠀⠀⢠⡄⢠⡤⠤⠀⣠⠤⠄⠀⡄⠀⣤",
    "⢰⣿⡿⠿⠿⢿⣿⡿⣸⣿⡏⣶⣶⣶⣿⡿⠀⠀⠀⠀⡇⠀⢸⠀⢸⠶⠶⠀⢹⣠⠏⠀⣼⣙⣆⠀⣿⢻⣼⡇⠈⠳⣦⠀⣿⠒⢺⡇⠀⠀⢸⢶⡞⠀⢰⣏⣧⠀⠀⢸⡇⢸⡷⠶⠀⠙⠶⡄⠀⡗⠒⣿",
    "⣼⣿⣇⣀⣀⣛⣛⣃⣿⣿⠁⢿⣿⣏⠉⠀⠀⠀⠀⠀⠓⠚⠋⠀⠘⠓⠒⠀⠀⠛⠀⠘⠃⠀⠙⠀⠛⠀⠙⠃⠐⠒⠋⠀⠛⠀⠘⠃⠀⠀⠘⠀⠛⠀⠋⠀⠘⠃⠙⠚⠁⠘⠓⠒⠀⠒⠒⠃⠀⠃⠀⠛",
    "⠹⣿⣿⣿⣿⣿⣿⣿⣿⡟⠀⠘⢿⣿⡆",
]

# Compact logo + wordmark from ./assets/buildkre-dark.svg (44x4)
BUILDKRE_LOGO_COLS = 12
BUILDKRE_ASCII = [
    "⣿⡇⠀⡿⠟⠛⠳⢶⣤⡀",
    "⣿⡇⣀⣴⡾⠛⣡⣴⠟⠋⠀⠀⠀⢰⣖⣲⠄⠀⡆⠀⢰⠀⢰⠀⢰⠀⠀⠀⡖⠒⢤⡀⢰⣆⡤⠒⠀⣶⢒⣦⠀⣶⣒⡒",
    "⣿⡿⠛⠛⢷⣤⡙⠻⣦⣄⠀⠀⠀⠸⠧⠜⠃⠀⠳⠤⠚⠀⠸⠀⠸⠦⠤⠀⠷⠤⠚⠁⠸⠇⠙⠦⠀⠿⠉⠧⠀⠿⠤⠤",
    "⣿⡇⠀⣷⣦⣤⡴⠾⠛⠁",
]

# Sub-project emblems from ./assets/mtm-dark.svg & ./assets/lunakre-dark.svg (8x3)
MTM_SYMBOL = [
    "⢠⢴⡾⣿",
    "⠛⠈⠀⠛⣤⣤⣤⣤",
    "⠀⠀⠀⠀⣛⡛⠛⠃",
]

LUNAKRE_SYMBOL = [
    "⢀⣴⠞⢋⠁",
    "⣿⣿⠀⢸⣤⠚",
    "⠈⠻⢷⣮⣤⣭⠤",
]

SHIMMER = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
BLANK_CHARS = {" ", "⠀"}


def color_split_line(line, split_col, left_style, right_style, reset):
    if split_col is None or len(line) <= split_col:
        return f"{left_style}{line}{reset}"
    left = line[:split_col]
    right = line[split_col:]
    return f"{left_style}{left}{reset}{right_style}{right}{reset}"


class TerminalUI:
    def __init__(self, theme, animate=True):
        self.t = theme
        self.animate = animate

    def reveal_braille(self, lines, split_col=None, left_style=None, right_style=None, pad_left=0, duration=0.38):
        left_style = left_style or f"{self.t.BOLD}{self.t.WHITE}"
        right_style = right_style or f"{self.t.BOLD}{self.t.CYAN}"
        indent = " " * pad_left

        if not self.animate:
            for line in lines:
                print(indent + color_split_line(line, split_col, left_style, right_style, self.t.RESET))
            return

        max_w = max(len(l) for l in lines)
        n = len(lines)
        frames = 14
        dt = duration / frames

        sys.stdout.write("\n" * n)
        sys.stdout.flush()

        for step in range(1, frames + 1):
            cut = int((max_w + 3) * (step / frames))
            sys.stdout.write(f"\033[{n}A")
            for r, line in enumerate(lines):
                buf = [indent]
                for c, ch in enumerate(line):
                    if ch in BLANK_CHARS:
                        buf.append(ch)
                    elif c < cut - 2:
                        st = left_style if (split_col is None or c < split_col) else right_style
                        buf.append(f"{st}{ch}{self.t.RESET}")
                    elif c <= cut:
                        gl = SHIMMER[(r * 7 + c * 3 + step) % len(SHIMMER)]
                        buf.append(f"{self.t.CYAN}{gl}{self.t.RESET}")
                    else:
                        buf.append(" ")
                sys.stdout.write("\r\033[K" + "".join(buf) + "\n")
            sys.stdout.flush()
            time.sleep(dt)

        sys.stdout.write(f"\033[{n}A")
        for line in lines:
            sys.stdout.write(
                "\r\033[K"
                + indent
                + color_split_line(line, split_col, left_style, right_style, self.t.RESET)
                + "\n"
            )
        sys.stdout.flush()

    def fade_line(self, text, final_style="", delay=0.045):
        if not self.animate:
            print(f"{final_style}{text}{self.t.RESET}" if final_style else text)
            return
        plain = ANSI_RE.sub("", text)
        sys.stdout.write(f"{self.t.GRAY}{plain}{self.t.RESET}")
        sys.stdout.flush()
        time.sleep(delay)
        out = f"{final_style}{text}{self.t.RESET}" if final_style else text
        sys.stdout.write(f"\r\033[K{out}\n")
        sys.stdout.flush()

    def sweep_divider(self, width=WIDTH, duration=0.14):
        if not self.animate:
            print(f"{self.t.GRAY}{'─' * width}{self.t.RESET}")
            return
        steps = 8
        dt = duration / steps
        for s in range(1, steps + 1):
            cur = max(2, int(width * (s / steps)))
            if cur % 2:
                cur += 1
            cur = min(cur, width)
            pad = (width - cur) // 2
            sys.stdout.write(f"\r\033[K{' ' * pad}{self.t.GRAY}{'─' * cur}{self.t.RESET}")
            sys.stdout.flush()
            time.sleep(dt)
        sys.stdout.write("\n")
        sys.stdout.flush()

    def reveal_stack_row(self, items, width=WIDTH):
        joined = "  ·  ".join(items)
        pad = " " * max(0, (width - len(joined)) // 2)
        if not self.animate:
            print(f"{pad}{self.t.WHITE}{joined}{self.t.RESET}")
            return

        for idx in range(len(items)):
            parts = []
            for j, item in enumerate(items):
                if j < idx:
                    parts.append(f"{self.t.WHITE}{item}{self.t.RESET}")
                elif j == idx:
                    parts.append(f"{self.t.BOLD}{self.t.CYAN}{item}{self.t.RESET}")
                else:
                    parts.append(f"{self.t.GRAY}{item}{self.t.RESET}")
            sep = f"{self.t.GRAY}  ·  {self.t.RESET}"
            sys.stdout.write(f"\r\033[K{pad}{sep.join(parts)}")
            sys.stdout.flush()
            time.sleep(0.03)
        sys.stdout.write(f"\r\033[K{pad}{self.t.WHITE}{joined}{self.t.RESET}\n")
        sys.stdout.flush()


def render(theme, instant=False, clear=True):
    animate = not instant and sys.stdout.isatty()
    ui = TerminalUI(theme, animate=animate)

    if clear:
        os.system("cls" if os.name == "nt" else "clear")

    # -------------------- HERO (LOGO + NAME SIDE BY SIDE) --------------------
    hero_pad = max(0, (WIDTH - max(len(l) for l in HERO_ASCII)) // 2)
    ui.reveal_braille(
        HERO_ASCII,
        split_col=HERO_LOGO_COLS,
        left_style=f"{theme.BOLD}{theme.WHITE}",
        right_style=f"{theme.BOLD}{theme.CYAN}",
        pad_left=hero_pad,
        duration=0.42,
    )
    print()

    ui.fade_line(
        "Student, engineer, and founder of BuildKRE · UAE".center(WIDTH).rstrip(),
        f"{theme.BOLD}{theme.WHITE}",
    )
    ui.fade_line(
        "I take systems apart to understand them, then build tools people can actually use."
        .center(WIDTH)
        .rstrip(),
        theme.DIM,
    )
    ui.fade_line(
        "imdevanshrajesh.com  ·  buildkre.com  ·  @imdevanshrajesh".center(WIDTH).rstrip(),
        theme.CYAN,
    )
    print()
    ui.sweep_divider(WIDTH)
    print()

    # -------------------- BUILDKRE --------------------
    bk_pad = max(0, (WIDTH - max(len(l) for l in BUILDKRE_ASCII)) // 2)
    ui.reveal_braille(
        BUILDKRE_ASCII,
        split_col=BUILDKRE_LOGO_COLS,
        left_style=f"{theme.BOLD}{theme.WHITE}",
        right_style=f"{theme.BOLD}{theme.WHITE}",
        pad_left=bk_pad,
        duration=0.30,
    )
    print()

    ui.fade_line(
        "Independent student-led studio building software, communities,".center(WIDTH).rstrip(),
        theme.WHITE,
        delay=0.035,
    )
    ui.fade_line(
        "open-source tools, and labs.".center(WIDTH).rstrip(),
        theme.WHITE,
        delay=0.035,
    )
    ui.fade_line(
        "Build. Create. Reimagine.".center(WIDTH).rstrip(),
        f"{theme.ITALIC}{theme.CYAN}",
        delay=0.04,
    )
    print()

    # -------------------- SUB-PROJECTS --------------------
    ui.fade_line("Sub-projects", f"{theme.BOLD}{theme.CYAN}", delay=0.03)
    print()

    sub_lines = [
        f"  {MTM_SYMBOL[0].ljust(8)}                      {LUNAKRE_SYMBOL[0].ljust(8)}",
        f"  {MTM_SYMBOL[1].ljust(8)}  Model to Method     {LUNAKRE_SYMBOL[1].ljust(8)}  Lunakre",
        f"  {MTM_SYMBOL[2].ljust(8)}                      {LUNAKRE_SYMBOL[2].ljust(8)}",
    ]
    ui.reveal_braille(
        sub_lines,
        left_style=theme.WHITE,
        right_style=theme.WHITE,
        pad_left=12,
        duration=0.24,
    )
    print()

    # -------------------- ALSO BUILDING --------------------
    ui.fade_line("Also building", f"{theme.BOLD}{theme.CYAN}", delay=0.03)
    also_building = [
        (
            "Arigo",
            "https://arigo.buildkre.com",
            [
                "student organization connecting people with",
                "opportunities, competitions, projects, and events",
            ],
        ),
        (
            "Campus",
            "https://iissboys.com",
            [
                "platform for the IISS boys student council,",
                "events, and competitions",
            ],
        ),
        (
            "KRE Labs",
            None,
            ["experiments, prototypes, and independent research under BuildKRE"],
        ),
    ]
    for name, url, desc_lines in also_building:
        if url:
            first = (
                f"  • {theme.BOLD}{theme.WHITE}{name}{theme.RESET} "
                f"{theme.CYAN}({url}){theme.RESET} — {desc_lines[0]}"
            )
        else:
            first = f"  • {theme.BOLD}{theme.WHITE}{name}{theme.RESET} — {desc_lines[0]}"
        ui.fade_line(first, delay=0.03)
        for extra in desc_lines[1:]:
            ui.fade_line(f"    {extra}", delay=0.025)
    print()
    ui.sweep_divider(WIDTH)
    print()

    # -------------------- STACK --------------------
    ui.fade_line("Stack", f"{theme.BOLD}{theme.CYAN}", delay=0.03)
    ui.reveal_stack_row(["Python", "TypeScript", "JavaScript", "Java", "Next.js", "React"])
    ui.reveal_stack_row(["Node.js", "Vite", "PostgreSQL", "Git", "Cloudflare", "Vercel"])
    print()
    ui.sweep_divider(WIDTH)
    print()

    # -------------------- LINKS --------------------
    ui.fade_line("Links", f"{theme.BOLD}{theme.CYAN}", delay=0.03)
    links = [
        ("Website", "https://www.imdevanshrajesh.com"),
        ("BuildKRE", "https://buildkre.com"),
        ("GitHub", "https://github.com/imdevanshrajesh"),
        ("X", "https://x.com/imdevanshrajesh"),
        ("YouTube", "https://youtube.com/@imdevanshrajesh"),
        ("Instagram", "https://instagram.com/imdevanshrajesh"),
        ("Ko-fi", "https://ko-fi.com/imdevanshrajesh"),
    ]
    for label, url in links:
        ui.fade_line(
            f"  {theme.BOLD}{theme.WHITE}{label:<10}{theme.RESET} {theme.CYAN}{url}{theme.RESET}",
            delay=0.025,
        )
    print()

    # -------------------- FOOTER --------------------
    ui.fade_line(
        "Coding · Mathematics · Physics — Build, test, learn, improve.".center(WIDTH).rstrip(),
        theme.DIM,
        delay=0.04,
    )


def main():
    parser = argparse.ArgumentParser(description="Devansh Rajesh — terminal profile")
    parser.add_argument(
        "-i",
        "--instant",
        action="store_true",
        help="Print immediately without animation",
    )
    parser.add_argument(
        "--no-clear",
        action="store_true",
        help="Do not clear the terminal before printing",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI colors",
    )
    args = parser.parse_args()

    is_tty = sys.stdout.isatty()
    use_color = not args.no_color and is_tty and "NO_COLOR" not in os.environ
    hide_cursor = not args.instant and is_tty
    theme = Theme(use_color=use_color)

    if hide_cursor:
        sys.stdout.write("\033[?25l")
        sys.stdout.flush()
    try:
        render(theme, instant=args.instant, clear=not args.no_clear)
    except KeyboardInterrupt:
        print()
    finally:
        if hide_cursor:
            sys.stdout.write("\033[?25h")
        if use_color:
            sys.stdout.write(theme.RESET)
        sys.stdout.flush()


if __name__ == "__main__":
    main()
