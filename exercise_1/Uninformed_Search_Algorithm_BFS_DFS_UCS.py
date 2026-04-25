from collections import deque

class Graph:
    def __init__(self):
        self.g = {}

    def add_node(self, nm):
        if nm in self.g:
            print("node already exists")
            return
        self.g[nm] = []
        print("node added")

    def add_edge(self, s, d, wt=1, dir=False):
        if s not in self.g or d not in self.g:
            print("source or dest not found")
            return

        if any(u == d for u, _ in self.g[s]):
            print("edge already exists")
            return

        self.g[s].append((d, wt))
        if not dir:
            self.g[d].append((s, wt))
        print("edge added")

    def delete_edge(self, s, d, dir=False):
        if s not in self.g or d not in self.g:
            print("source or dest not found")
            return

        self.g[s] = [(u, w) for u, w in self.g[s] if u != d]
        if not dir:
            self.g[d] = [(u, w) for u, w in self.g[d] if u != s]
        print("edge deleted")

    def delete_node(self, node):
        if node not in self.g:
            print("node not found")
            return

        del self.g[node]
        for u in self.g:
            self.g[u] = [(v, w) for v, w in self.g[u] if v != node]
        print("node deleted")

    def display(self):
        for u in self.g:
            print(u, ":", self.g[u])

    def adj(self, node):
        if node not in self.g:
            print("node not found")
            return
        print(self.g[node])

    # ---------- BFS ----------

    def bfs_left(self, s, d):
        if s not in self.g or d not in self.g:
            print("start or dest not found")
            return

        visited = set()
        q = deque([s])

        while q:
            u = q.popleft()
            if u in visited:
                continue
            visited.add(u)
            print(u, end="->")

            if u == d:
                print("\nreached")
                return

            for v, _ in self.g[u]:
                if v not in visited:
                    q.append(v)

        print("\ncannot reach")

    def bfs_right(self, s, d):
        if s not in self.g or d not in self.g:
            print("start or dest not found")
            return

        visited = set()
        q = deque([s])

        while q:
            u = q.popleft()
            if u in visited:
                continue
            visited.add(u)
            print(u, end="->")

            if u == d:
                print("\nreached")
                return

            for v, _ in reversed(self.g[u]):
                if v not in visited:
                    q.append(v)

        print("\ncannot reach")
    def dfs_left(self, s, d):
        if s not in self.g or d not in self.g:
            print("start or dest not found")
            return

        visited = set()

        def dfs(u):
            visited.add(u)
            print(u, end="->")
            if u == d:
                return True
            for v, _ in reversed(self.g[u]):   # LEFT
                if v not in visited:
                    if dfs(v):
                        return True
            return False

        if dfs(s):
            print("\nreached")
        else:
            print("\ncannot reach")
    def get_costs_for_ucs(self):
        print("\nEnter edge costs for UCS:")
        visited = set()

        for u in self.g:
            for edge in self.g[u]:
                v = edge[0]

            # avoid asking twice for undirected edge
                if (u, v) in visited or (v, u) in visited:
                    continue

                cost = int(input(f"Cost for edge {u} - {v}: "))

            # update both directions
                for e in self.g[u]:
                    if e[0] == v:
                        e[1] = cost
                for e in self.g[v]:
                    if e[0] == u:
                        e[1] = cost

                visited.add((u, v))

    def ucs_sort_cost_path(self, start, goal):
        if not self.g:
            print("Error: Graph is empty")
            return None
        if start not in self.g:
            print(f"Error: Start Node '{start}'not found!")
            return None
        if goal not in self.g:
            print(f"Error:Goal nod '{goal}'not found!")
            return None
        frontier = [(0, [start])]
        explored = {}   # node -> minimum cost
        count = 0

        print("Iter\tFringe\t\t\tExplored")


        while frontier:
        # Sort by cost, then path
            frontier.sort(key=lambda x: (x[0], x[1]))
            count += 1
            print(f"{count}\t{frontier}\n\t{explored}")

            cost, path = frontier.pop(0)
            current = path[-1]

        # If explored with lower cost, skip
            if current in explored and explored[current] <= cost:
                continue

            explored[current] = cost

        # Goal check
            if current == goal:
                count+=1
                print(f"{count}\t\t{frontier}\n\t{explored}")
                return path, cost

        # Expand neighbors
            for neigh, weight in self.g[current]:
                if neigh in path:   # avoid cycles
                    continue

                new_cost = cost + weight
                new_path = path + [neigh]

                replaced = False

            # REMOVE higher-cost path if same node exists
                for i, (fcost, fpath) in enumerate(frontier):
                    if fpath[-1] == neigh:
                        if new_cost < fcost:
                            frontier[i] = (new_cost, new_path)  # replace
                        replaced = True
                        break

            # If node not in frontier, add it
                if not replaced:
                    frontier.append((new_cost, new_path))

        return None


    def dfs_right(self, s, d):
        if s not in self.g or d not in self.g:
            print("start or dest not found")
            return

        visited = set()

        def dfs(u):
            visited.add(u)
            print(u, end="->")
            if u == d:
                return True
            for v, _ in self.g[u]:   # RIGHT
                if v not in visited:
                    if dfs(v):
                        return True
            return False

        if dfs(s):
            print("\nreached")
        else:
            print("\ncannot reach")




# ---------- MENU ----------

def menu():
    g = Graph()
    print("""1.add node
2.add edge
3.delete node
4.delete edge
5.display
6.adj
7.bfsleft
8.bfsright
9.dfsleft
10.dfsright
11.ucs
12.exit""")

    while True:
        ch = int(input("enter choice"))

        if ch == 1:
            nm = input("enter node name: ")
            g.add_node(nm)

        elif ch == 2:
            s = input("enter src: ")
            d = input("enter dest: ")
            wt=int(input(" enter cost: "))
            g.add_edge(s, d,wt)

        elif ch == 3:
            nm = input("enter node name: ")
            g.delete_node(nm)

        elif ch == 4:
            s = input("enter src: ")
            d = input("enter dest: ")
            g.delete_edge(s, d)

        elif ch == 5:
            g.display()

        elif ch == 6:
            n = input("enter node name: ")
            g.adj(n)

        elif ch == 7:
            s = input("enter src: ")
            d = input("enter dest: ")
            g.bfs_left(s, d)

        elif ch == 8:
            s = input("enter src: ")
            d = input("enter dest: ")
            g.bfs_right(s, d)

        elif ch == 9:
            s = input("enter src: ")
            d = input("enter dest: ")
            g.dfs_left(s, d)

        elif ch == 10:
            s = input("enter src: ")
            d = input("enter dest: ")
            g.dfs_right(s, d)
        elif ch == 11:
            g.get_costs_for_ucs()
            result = g.ucs_sort_cost_path(input("Start: "), input("Goal: "))
            if result:
                path, cost = result
                print("UCS Path:", path)
                print("Total Cost:", cost)
            else:
                print("No path found")


        elif ch == 12:
            print("exit")
            break

        else:
            print("invalid choice")

menu()