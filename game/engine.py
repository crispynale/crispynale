import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_PATH = os.path.join(ROOT, "game", "state.json")
README_PATH = os.path.join(ROOT, "README.md")
GAME_ASSETS_DIR = os.path.join(ROOT, "assets", "v2", "game")
REPO = "crispynale/crispynale"

COORDS = ["A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3"]
WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def check_winner(board):
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], [a, b, c]
    if all(cell != "" for cell in board):
        return "DRAW", []
    return None, []


def pick_nika_move(board):
    empty = [i for i, v in enumerate(board) if v == ""]
    if not empty:
        return None

    # 1. Win if possible
    for idx in empty:
        board[idx] = "O"
        w, _ = check_winner(board)
        board[idx] = ""
        if w == "O":
            return idx

    # 2. Block player win (85% of the time so visitors have a fair shot!)
    if random.random() < 0.85:
        for idx in empty:
            board[idx] = "X"
            w, _ = check_winner(board)
            board[idx] = ""
            if w == "X":
                return idx

    # 3. Prefer center, then corners, then edges
    if 4 in empty and random.random() < 0.8:
        return 4
    corners = [i for i in (0, 2, 6, 8) if i in empty]
    if corners:
        return random.choice(corners)
    return random.choice(empty)


def generate_static_cells():
    os.makedirs(GAME_ASSETS_DIR, exist_ok=True)

    # 9 empty coordinate tiles
    for coord in COORDS:
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 132 70" width="132" height="70" role="img" aria-label="Play {coord}">
  <defs>
    <linearGradient id="es" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#172034"/>
      <stop offset="100%" stop-color="#101624"/>
    </linearGradient>
    <linearGradient id="er" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7db4ff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#7db4ff" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#7db4ff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="131" height="69" rx="8" fill="url(#es)" stroke="#2f3f5e" stroke-width="1.1"/>
  <rect x="14" y="0.5" width="104" height="1.2" fill="url(#er)"/>
  <text x="12" y="18" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="9" fill="#6d80a6" letter-spacing="0.8">{coord}</text>
  <g stroke="#3e537a" stroke-width="1.4" stroke-linecap="round">
    <line x1="60" y1="35" x2="72" y2="35"/>
    <line x1="66" y1="29" x2="66" y2="41"/>
  </g>
</svg>
'''
        with open(os.path.join(GAME_ASSETS_DIR, f"cell-empty-{coord}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)

    # Player X tile (and winning X tile)
    for name, bg1, bg2, border, stroke in [
        ("cell-x.svg",     "#1a2c4f", "#121e38", "#5b89cc", "#93c5ff"),
        ("cell-win-x.svg", "#234278", "#182e57", "#93c5ff", "#ffffff"),
    ]:
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 132 70" width="132" height="70" role="img" aria-label="Player X">
  <defs>
    <linearGradient id="xs" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
    <filter id="xg" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="0.5" y="0.5" width="131" height="69" rx="8" fill="url(#xs)" stroke="{border}" stroke-width="1.3"/>
  <g stroke="{stroke}" stroke-width="3.2" stroke-linecap="round" filter="url(#xg)">
    <line x1="54" y1="23" x2="78" y2="47"/>
    <line x1="78" y1="23" x2="54" y2="47"/>
  </g>
</svg>
'''
        with open(os.path.join(GAME_ASSETS_DIR, name), "w", encoding="utf-8") as f:
            f.write(svg)

    # Nika O tile (and winning O tile)
    for name, bg1, bg2, border, stroke in [
        ("cell-o.svg",     "#1c2238", "#131729", "#4f628a", "#d6e4ff"),
        ("cell-win-o.svg", "#293559", "#1a233d", "#b8d7ff", "#ffffff"),
    ]:
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 132 70" width="132" height="70" role="img" aria-label="Nika O">
  <defs>
    <linearGradient id="os" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
    <filter id="og" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <rect x="0.5" y="0.5" width="131" height="69" rx="8" fill="url(#os)" stroke="{border}" stroke-width="1.3"/>
  <circle cx="66" cy="35" r="13" fill="none" stroke="{stroke}" stroke-width="3.2" filter="url(#og)"/>
</svg>
'''
        with open(os.path.join(GAME_ASSETS_DIR, name), "w", encoding="utf-8") as f:
            f.write(svg)

    # Reset button SVG
    reset_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 156 32" width="156" height="32" role="img" aria-label="Reset Board">
  <rect x="0.5" y="0.5" width="155" height="31" rx="6" fill="#18243b" stroke="#3c5c8f" stroke-width="1.1"/>
  <text x="78" y="20" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="10" font-weight="600" fill="#93c5ff" letter-spacing="1.0">RESET BOARD  ↻</text>
</svg>
'''
    with open(os.path.join(GAME_ASSETS_DIR, "btn-reset.svg"), "w", encoding="utf-8") as f:
        f.write(reset_svg)


def render_header_svg(state):
    os.makedirs(GAME_ASSETS_DIR, exist_ok=True)
    scores = state["scores"]
    status = state["status"]
    winner = state["winner"]
    last_player = state.get("last_player")

    if status == "finished":
        if winner == "X":
            msg = f"VISITORS WIN! (LAST: @{last_player}) — CLICK RESET" if last_player else "VISITORS WIN! — CLICK RESET"
            accent = "#93c5ff"
        elif winner == "O":
            msg = "NIKA WINS THIS ROUND — CLICK RESET TO REMATCH"
            accent = "#d6e4ff"
        else:
            msg = "DRAW — CLICK RESET FOR A NEW ROUND"
            accent = "#a8b8d4"
    else:
        if last_player and state.get("nika_move"):
            msg = f"@{last_player} PLAYED {state['last_move']} · NIKA PLAYED {state['nika_move']} · YOUR TURN (✕)"
        else:
            msg = "YOUR TURN — CLICK ANY CELL BELOW TO CHALLENGE NIKA (✕ VS ○)"
        accent = "#93c5ff"

    # Escape XML entities safely
    msg_esc = msg.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    score_str = f"VISITORS {scores['visitors']}  ·  NIKA {scores['nika']}  ·  DRAW {scores['draws']}"

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 72" width="920" height="72" role="img" aria-label="Playable 3x3 Matrix vs Nika">
  <defs>
    <linearGradient id="ghSurf" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#192c50"/>
      <stop offset="55%" stop-color="#13213c"/>
      <stop offset="100%" stop-color="#0f182c"/>
    </linearGradient>
    <linearGradient id="ghBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7db4ff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#7db4ff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="ghClip">
      <rect x="0.5" y="0.5" width="919" height="71" rx="11"/>
    </clipPath>
    <style>
      .mono {{ font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .sans {{ font-family: 'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .beam {{ animation: g 6.5s ease-in-out infinite; }}
      .dot {{ animation: p 2.2s ease-in-out infinite; }}
      @keyframes g {{ 0% {{ transform: translateX(-220px); opacity: 0; }} 15% {{ opacity: 1; }} 85% {{ opacity: 1; }} 100% {{ transform: translateX(960px); opacity: 0; }} }}
      @keyframes p {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    </style>
  </defs>

  <g clip-path="url(#ghClip)">
    <rect x="0.5" y="0.5" width="919" height="71" rx="11" fill="url(#ghSurf)"/>
    <rect x="0" y="0" width="220" height="2.2" fill="url(#ghBeam)" class="beam"/>
  </g>
  <rect x="0.5" y="0.5" width="919" height="71" rx="11" fill="none" stroke="#5b89cc" stroke-width="1.2"/>

  <circle cx="24" cy="25" r="3.2" fill="#7db4ff" class="dot"/>
  <text x="36" y="29" class="mono" font-size="10" font-weight="600" fill="#a8ceff" letter-spacing="1.2">05 // INTERACTIVE · PLAY VS NIKA (3×3 MATRIX)</text>
  <text x="896" y="29" text-anchor="end" class="mono" font-size="10" font-weight="600" fill="#ffffff" letter-spacing="0.8">{score_str}</text>
  <line x1="20" y1="40" x2="900" y2="40" stroke="#2a406b" stroke-width="1"/>
  <text x="24" y="58" class="mono" font-size="10.2" fill="{accent}" letter-spacing="0.6">{msg_esc}</text>
</svg>
'''
    with open(os.path.join(GAME_ASSETS_DIR, "header.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def build_readme_game_block(state):
    board = state["board"]
    win_line = set(state.get("win_line") or [])
    finished = state["status"] == "finished"

    rows_html = []
    for r in range(3):
        cells_html = []
        for c in range(3):
            idx = r * 3 + c
            coord = COORDS[idx]
            val = board[idx]
            if val == "X":
                img = "cell-win-x.svg" if idx in win_line else "cell-x.svg"
                cells_html.append(f'<img src="./assets/v2/game/{img}" alt="X at {coord}" width="132" />')
            elif val == "O":
                img = "cell-win-o.svg" if idx in win_line else "cell-o.svg"
                cells_html.append(f'<img src="./assets/v2/game/{img}" alt="O at {coord}" width="132" />')
            else:
                img = f"cell-empty-{coord}.svg"
                if finished:
                    cells_html.append(f'<img src="./assets/v2/game/{img}" alt="{coord}" width="132" />')
                else:
                    url = (
                        f"https://github.com/{REPO}/issues/new"
                        f"?title=move%3A{coord}"
                        f"&body=Click+%22Create%22+to+place+your+%E2%9C%95+at+{coord}+against+Nika!"
                    )
                    cells_html.append(
                        f'<a href="{url}"><img src="./assets/v2/game/{img}" alt="Play {coord}" width="132" /></a>'
                    )
        rows_html.append("  " + "&nbsp;&nbsp;".join(cells_html))

    reset_url = (
        f"https://github.com/{REPO}/issues/new"
        f"?title=move%3Areset"
        f"&body=Click+%22Create%22+to+reset+the+3x3+board!"
    )

    block = (
        "<!-- GAME_START -->\n"
        '<div align="center">\n'
        '  <img src="./assets/v2/game/header.svg" alt="Playable 3x3 Matrix vs Nika" width="100%" />\n'
        "</div>\n\n"
        '<p align="center">\n'
        + "<br/>\n".join(rows_html)
        + "\n</p>\n\n"
        '<p align="center">\n'
        f'  <a href="{reset_url}"><img src="./assets/v2/game/btn-reset.svg" alt="Reset Board" width="156" /></a>\n'
        "</p>\n"
        "<!-- GAME_END -->"
    )
    return block


def update_readme(state):
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    new_block = build_readme_game_block(state)
    pattern = re.compile(r"<!-- GAME_START -->.*?<!-- GAME_END -->", re.DOTALL)
    if pattern.search(content):
        updated = pattern.sub(new_block, content)
    else:
        updated = content + "\n\n" + new_block + "\n"
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(updated)


def main():
    with open(STATE_PATH, "r", encoding="utf-8") as f:
        state = json.load(f)

    if len(sys.argv) < 2 or sys.argv[1] == "--init":
        generate_static_cells()
        render_header_svg(state)
        update_readme(state)
        print("Initialized game assets and README board.")
        return

    raw_title = sys.argv[1].strip()
    player = sys.argv[2].strip() if len(sys.argv) > 2 else "guest"
    m = re.match(r"^move\s*:\s*([a-zA-Z0-9]+)$", raw_title, re.IGNORECASE)
    if not m:
        print("REPLY:Invalid move format. Use `move:A1`..`move:C3` or `move:reset`.")
        return

    cmd = m.group(1).upper()
    if cmd == "RESET":
        state["board"] = [""] * 9
        state["status"] = "playing"
        state["winner"] = None
        state["win_line"] = []
        state["last_player"] = player
        state["last_move"] = None
        state["nika_move"] = None
        reply = f"Board reset by @{player}! Return to [github.com/crispynale](https://github.com/crispynale) to start a new round."
    elif cmd in COORDS:
        idx = COORDS.index(cmd)
        if state["status"] != "playing":
            reply = "This round is already finished — click **RESET BOARD** on [github.com/crispynale](https://github.com/crispynale) to start a new one!"
        elif state["board"][idx] != "":
            reply = f"Cell `{cmd}` is already taken! Pick an empty cell on [github.com/crispynale](https://github.com/crispynale)."
        else:
            state["board"][idx] = "X"
            state["last_player"] = player
            state["last_move"] = cmd
            state["nika_move"] = None

            winner, line = check_winner(state["board"])
            if winner == "X":
                state["status"] = "finished"
                state["winner"] = "X"
                state["win_line"] = line
                state["scores"]["visitors"] += 1
                reply = f"Nice move @{player}! You placed `✕` at `{cmd}` and **beat Nika**! Return to [github.com/crispynale](https://github.com/crispynale)."
            elif winner == "DRAW":
                state["status"] = "finished"
                state["winner"] = "DRAW"
                state["win_line"] = []
                state["scores"]["draws"] += 1
                reply = f"Move `✕` at `{cmd}` recorded — it's a **draw**! Return to [github.com/crispynale](https://github.com/crispynale)."
            else:
                nika_idx = pick_nika_move(state["board"])
                state["board"][nika_idx] = "O"
                state["nika_move"] = COORDS[nika_idx]
                winner, line = check_winner(state["board"])
                if winner == "O":
                    state["status"] = "finished"
                    state["winner"] = "O"
                    state["win_line"] = line
                    state["scores"]["nika"] += 1
                    reply = f"You played `{cmd}`, and **Nika** countered at `{COORDS[nika_idx]}` to win the round! Return to [github.com/crispynale](https://github.com/crispynale)."
                elif winner == "DRAW":
                    state["status"] = "finished"
                    state["winner"] = "DRAW"
                    state["win_line"] = []
                    state["scores"]["draws"] += 1
                    reply = f"You played `{cmd}`, Nika played `{COORDS[nika_idx]}` — it's a **draw**! Return to [github.com/crispynale](https://github.com/crispynale)."
                else:
                    reply = f"Move recorded! You placed `✕` at `{cmd}`, and **Nika** responded with `○` at `{COORDS[nika_idx]}`. Return to [github.com/crispynale](https://github.com/crispynale)!"
    else:
        reply = f"Unknown cell `{cmd}`. Valid moves are `A1`–`C3` or `reset`."

    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

    render_header_svg(state)
    update_readme(state)
    print(f"REPLY:{reply}")


if __name__ == "__main__":
    main()
