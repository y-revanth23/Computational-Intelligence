import random

directions = ["UP", "RIGHT", "DOWN", "LEFT"]

def setup_environment(n, m):
    grid = [["." for _ in range(m)] for _ in range(n)]
    cells = [(i, j) for i in range(n) for j in range(m)]
    cells.remove((0, 0))

    wumpus_pos = random.choice(cells); cells.remove(wumpus_pos)
    gold_pos = random.choice(cells); cells.remove(gold_pos)

    pit_count = max(1, int(0.2 * n * m))
    pit_positions = random.sample(cells, min(pit_count, len(cells)))

    grid[wumpus_pos[0]][wumpus_pos[1]] = "W"
    grid[gold_pos[0]][gold_pos[1]] = "G"
    for p in pit_positions:
        grid[p[0]][p[1]] = "P"

    return grid, wumpus_pos, gold_pos, pit_positions

def view_environment(grid, agent_pos, visited, n, m, reveal=False, wumpus_pos=None):
    print("\n" + "=" * (m * 6 + 1))
    print("     " + "".join(f"  C{j} " for j in range(m)))
    print("     " + "+----" * m + "+")
    for i in range(n):
        row = ""
        for j in range(m):
            cell_char = grid[i][j]
            if cell_char == "W" and wumpus_pos is None:
                cell_char = "."
            if (i, j) == agent_pos:  cell = "A"
            elif reveal:              cell = cell_char if cell_char != "." else " "
            elif (i, j) in visited:  cell = "V" if cell_char == "." else cell_char
            else:                    cell = "?"
            row += f"|{cell:^4}"
        print(f"  R{i} {row}|")
        print("     " + "+----" * m + "+")
    print("Legend: A=Agent  V=Visited  ?=Unknown  W=Wumpus  G=Gold  P=Pit\n")

def view_dual(grid, agent_pos, visited, n, m, wumpus_pos=None):
    header = f"{'AGENT VIEW (Explored)':^{m*6}}    {'FULL MAP (Revealed)':^{m*6}}"
    col_header = "     " + "".join(f"  C{j} " for j in range(m))
    divider = "     " + "+----" * m + "+"

    print("\n" + "=" * (m * 13 + 6))
    print(header)
    print(f"{col_header}    {col_header}")
    print(f"{divider}    {divider}")

    for i in range(n):
        left = right = ""
        for j in range(m):
            cell_char = grid[i][j]
            if cell_char == "W" and wumpus_pos is None:
                cell_char = "."
            if (i, j) == agent_pos:  lc = "A"
            elif (i, j) in visited:  lc = "V" if cell_char == "." else cell_char
            else:                    lc = "?"
            left += f"|{lc:^4}"
            rc = cell_char if cell_char != "." else " "
            if (i, j) == agent_pos: rc = "A"
            right += f"|{rc:^4}"
        print(f"  R{i} {left}|      R{i} {right}|")
        print(f"{divider}    {divider}")

def get_percepts(pos, wumpus_pos, pits, gold_pos, n, m, bump=0, scream=0):
    i, j = pos
    adj = [(i+di, j+dj) for di, dj in [(-1,0),(1,0),(0,-1),(0,1)] if 0<=i+di<n and 0<=j+dj<m]
    stench  = 1 if wumpus_pos in adj else 0
    breeze  = 1 if any(p in adj for p in pits) else 0
    glitter = 1 if gold_pos == pos else 0
    return [stench, breeze, glitter, bump, scream]

def move_forward(pos, direction, n, m):
    x, y = pos
    dx, dy = {"UP":(-1,0),"DOWN":(1,0),"LEFT":(0,-1),"RIGHT":(0,1)}[direction]
    nx, ny = x+dx, y+dy
    if 0 <= nx < n and 0 <= ny < m:
        return (nx, ny), False
    return pos, True

def turn_left(d):  return directions[(directions.index(d) - 1) % 4]
def turn_right(d): return directions[(directions.index(d) + 1) % 4]

def shoot_arrow(pos, direction, wumpus_pos, arrow, score):
    if not arrow:
        return wumpus_pos, arrow, score, 0, "No arrow left!"
    arrow = False; score -= 10
    ax, ay = pos
    wx, wy = wumpus_pos if wumpus_pos else (-1, -1)
    hit = ((direction == "RIGHT" and ax == wx and ay < wy) or
           (direction == "LEFT"  and ax == wx and ay > wy) or
           (direction == "DOWN"  and ay == wy and ax < wx) or
           (direction == "UP"    and ay == wy and ax > wx))
    if hit:
        return None, arrow, score, 1, "Wumpus KILLED! You hear a scream!"
    return wumpus_pos, arrow, score, 0, "Arrow missed..."

def grab_gold(pos, gold_pos, score):
    if pos == gold_pos:
        return True, score + 1000, "GOLD GRABBED! You Win!"
    return False, score, "No gold here."

def display_status(pos, direction, score, arrow, percepts):
    labels = ["Stench","Breeze","Glitter","Bump","Scream"]
    active = [labels[i] for i in range(5) if percepts[i]]
    print(f"\n  Pos:{pos}  Dir:{direction}  Score:{score}  Arrow:{'Yes' if arrow else 'No'}")
    print(f"  Percepts:{percepts}  Active:[{', '.join(active) if active else 'None'}]")

def play_game(n, m, manual):
    grid, wumpus_pos, gold_pos, pits = setup_environment(n, m)
    pos, direction, score, arrow      = (0,0), "RIGHT", 100, True
    gold_grabbed, visited, wumpus_dead = False, {(0,0)}, False

    print("\n--- INITIAL ENVIRONMENT ---")
    view_environment(grid, pos, visited, n, m, reveal=True, wumpus_pos=wumpus_pos)

    step = 0
    while True:
        if score <= 0:
            print(f"\n  Score reached {score}! Game Over.")
            break

        step += 1
        percepts = get_percepts(pos, wumpus_pos, pits, None if gold_grabbed else gold_pos, n, m, scream=1 if wumpus_dead else 0)

        if manual:
            print(f"\n=== STEP {step} ===")
            display_status(pos, direction, score, arrow, percepts)
            view_environment(grid, pos, visited, n, m, wumpus_pos=wumpus_pos)
            print("  W=Forward  A=Left  D=Right  G=Grab  S=Shoot V=View")
            action = input("  Action: ").strip().upper()
        else:
            print(f"\n=== STEP {step} ===")
            display_status(pos, direction, score, arrow, percepts)
            action = random.choice(["W","A","D","G","S"])
            print(f"  Auto Action: {action}")

        score -= 1
        wumpus_dead = False

        if action == "W":
            new_pos, bump = move_forward(pos, direction, n, m)
            if bump:
                if manual: print("  >> BUMP! Hit the wall.")
            else:
                pos = new_pos; visited.add(pos)
                if manual: print(f"  >> Moved to {pos}")
        elif action == "A":
            direction = turn_left(direction)
        elif action == "D":
            direction = turn_right(direction)
        elif action == "G":
            gold_grabbed, score, msg = grab_gold(pos, gold_pos, score)
            if manual: print(f"  >> {msg}")
            if gold_grabbed: break
        elif action == "S":
            wumpus_pos, arrow, score, scream, msg = shoot_arrow(pos, direction, wumpus_pos, arrow, score)
            if scream: wumpus_dead = True
            if manual: print(f"  >> {msg}")
        elif action == "V" and manual:
            view_dual(grid, pos, visited, n, m, wumpus_pos=wumpus_pos)
            score += 1  

        if pos in pits:
            score -= 1000
            print(f"\n  You FELL into a PIT! Score:{score}")
            break
        if wumpus_pos and pos == wumpus_pos:
            print(f"\n  EATEN by the Wumpus! Score:{score}")
            break

    print("\n--- FINAL ENVIRONMENT ---")
    view_environment(grid, pos, visited, n, m, reveal=True, wumpus_pos=wumpus_pos)
    print(f"  GAME OVER | Final Score: {score}\n")

if __name__ == "__main__":
    print("=== WUMPUS WORLD ===")
    try:
        n = int(input("Grid rows (n): "))
        m = int(input("Grid columns (m): "))
        mode = input("Manual or Random? (M/R): ").strip().upper()
        play_game(n, m, manual=(mode == "M"))
    except ValueError:
        print("Invalid input.")
