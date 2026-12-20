# @author Garrett Rhoads, Emma Hirsch, Liam Casey, Miffy Wang
# @file quandles.py
# @date 9-17-26
# @brief Given a quandle operation table, proivdes useful tools for computing
#        things with them

import sys

knot_database = {
    "K0_1": [],
    "K3_1": [(0, 1, 2), (1, 2, 0), (2, 0, 1)],
    "K4_1": [(2, 1, 0), (0, 3, 2), (2, 3, 1), (0, 1, 3)],
    "K5_1": [(0, 1, 3), (1, 2, 4), (2, 3, 0), (3, 4, 1), (4, 0, 2)],
    "K5_2": [(0, 1, 2), (1, 2, 4), (2, 3, 0), (4, 0, 3), (3, 4, 1)],
    "K6_1": [(0, 5, 4), (3, 1, 2), (0, 2, 1), (3, 4, 5), (2, 4, 3), (1, 5, 0)],
    "K6_2": [(2, 0, 1), (3, 1, 2), (2, 5, 4), (3, 4, 5), (0, 4, 3), (1, 5, 0)],
    "K6_3": [(2, 1, 0), (1, 3, 2), (0, 4, 3), (2, 5, 4), (4, 3, 5), (0, 5, 4)],
    "K7_1": [(5, 0, 6), (6, 1, 0), (0, 2, 1), (1, 3, 2), (2, 4, 3), (3, 5, 4), (4, 6, 5)],
    "K7_2": [(5, 0, 2), (0, 1, 6), (1, 2, 0), (2, 3, 5), (6, 4, 1), (4, 5, 3), (3, 6, 4)],
    "L2a1": [(1, 1, 0), (0, 0, 1)],
    "L4a1": [(2, 3, 0), (3, 2, 1), (0, 1, 2), (1, 0, 3)],
    "L5a1": [(3, 2, 0), (2, 4, 3), (0, 1, 2), (0, 1, 4), (3, 4, 1)],
    "L6n1": [(2, 3, 0), (5, 4, 2), (0, 1, 5), (3, 2, 5), (1, 0, 2), (4, 5, 0)],
    "L6a1": [(2, 3, 1), (1, 5, 2), (1, 3, 0), (0, 4, 5), (4, 0, 3), (2, 5, 4)],
    "L6a2": [(1, 2, 0), (0, 3, 2), (4, 0, 1), (5, 1, 3), (3, 4, 5), (2, 5, 4)],
    "L6a3": [(4, 3, 0), (1, 0, 4), (5, 4, 1), (2, 1, 5), (3, 5, 2), (0, 2, 3)],
    "L6a4": [(3, 2, 0), (5, 4, 3), (1, 0, 5), (5, 4, 2), (3, 2, 1), (1, 0, 4)],
    "L6a5": [(0, 3, 2), (1, 5, 0), (4, 2, 1), (4, 2, 3), (0, 3, 5), (5, 1, 4)],
    "L7a1": [(1, 5, 4), (2, 0, 5), (2, 0, 1), (1, 3, 6), (4, 3, 2), (6, 5, 3), (4, 6, 0)],
    "L7a2": [(3, 2, 0), (5, 4, 1), (2, 6, 5), (6, 5, 3), (4, 3, 6), (1, 0, 2), (0, 1, 4)],
    "L7a3": [(2, 0, 1), (1, 5, 6), (4, 2, 3), (0, 3, 4), (4, 6, 5), (1, 5, 0), (3, 6, 2)],
    "L7a4": [(4, 0, 2), (0, 1, 6), (1, 2, 0), (2, 3, 4), (4, 3, 5), (6, 5, 1), (6, 5, 3)],
    "L7a5": [(4, 3, 0), (5, 4, 1), (5, 6, 2), (3, 6, 5), (1, 2, 6), (1, 0, 3), (0, 2, 4)],
    "L7a6": [(6, 0, 1), (2, 1, 0), (0, 3, 2), (4, 2, 3), (6, 5, 4), (5, 3, 6), (4, 1, 5)],
    "L7a7": [(3, 2, 0), (5, 4, 1), (6, 4, 5), (3, 2, 6), (5, 6, 3), (1, 0, 2), (0, 1, 4)],
    "L7n1": [(0, 5, 3), (1, 3, 4), (2, 1, 5), (3, 6, 2), (4, 2, 3), (5, 0, 4), (6, 4, 5)],
    "L7n2": [(0, 6, 5), (1, 5, 0), (2, 4, 0), (3, 0, 6), (2, 4, 6), (5, 3, 2), (1, 6, 2)]
}

def is_quandle(quandle):
    # NOTE: this only checks idempotency and right invertibility. right
    # distributivity is checked separately (see is_right_distributive_partial),
    # both in the -v mode and while generating in backtrack_partial.
    order = len(quandle)

    # check itempotency
    for i in range(order):
        if quandle[i][i] != i:
            return False

    # Check right invetablility
    for i in range(order):
        seen = set()
        for j in range(order):
            if quandle[j][i] in seen:
                return False
            seen.add(quandle[j][i])

    return True

def is_right_distributive_partial(table, order, filled_up_to):
    # checks (x rhd y) rhd z == (x rhd z) rhd (y rhd z) for every triple
    # (x, y, z) whose required cells are already filled: y and z must be columns
    # 0..filled_up_to, and c = y rhd z must land in an already filled column
    # too
    for x in range(order):
        for y in range(filled_up_to + 1):
            for z in range(filled_up_to + 1):
                a = table[x][y]  # x rhd y
                b = table[x][z]  # x rhd z
                c = table[y][z]  # y rhd z

                if c > filled_up_to:
                    continue  # column c not filled yet, defer this triple

                lhs = table[a][z]  # (x rhd y) rhd z
                rhs = table[b][c]  # (x rhd z) rhd (y rhd z)

                if lhs != rhs:
                    return False
    return True

def backtrack_partial(row, col, order, table, all_quandles):
    # fills the table in column by column. a cell that was already given in
    # the partial input (table[row][col] != -1) is kept as-is instead of being
    # searched over a fully blank table (apart from the diagonal) generates
    # every quandle of that order
    if col == order:
        if is_quandle(table) == True:
            saved_quandle = []
            for rows in table:
                saved_row = []
                for val in rows:
                    saved_row.append(val)
                saved_quandle.append(saved_row)
            all_quandles.append(saved_quandle)

    # when we finish the current col -> column `col` is fully filled, so
    # check right-distributivity for every triple that just became
    # decidable, and only move on to the next col if it holds
    elif row == order:
        if is_right_distributive_partial(table, order, col):
            backtrack_partial(0, col+1, order, table, all_quandles)

    # diagonal -> move to the next row
    elif row == col:
        backtrack_partial(row+1, col, order, table, all_quandles)

    elif table[row][col] != -1:
        # this cell was already given -> don't search it, just move on
        backtrack_partial(row+1, col, order, table, all_quandles)

    else:
        used_values = set()
        for row_idx in range(order):
            used_values.add(table[row_idx][col])
        for val in range(order):
            if val not in used_values:
                table[row][col] = val
                backtrack_partial(row+1, col, order, table, all_quandles)
                table[row][col] = -1

def gen_all_quandles_from_partial(partial_table):
    # partial_table should use -1 for any cell that isn't yet decided,
    # same convention used everywhere else in this file. passing a table of
    # all -1s generates every quandle of that order.
    order = len(partial_table)

    # copy so we don't mutate whatever the caller passed in
    table = []
    for row in partial_table:
        new_row = []
        for val in row:
            new_row.append(val)
        table.append(new_row)

    # fill in / validate the diagonal
    for i in range(order):
        if table[i][i] == -1:
            table[i][i] = i
        elif table[i][i] != i:
            return []  # given diagonal value violates idempotency

    # validate that no column already has a duplicate among its given values
    for col in range(order):
        seen = set()
        for row in range(order):
            val = table[row][col]
            if val == -1:
                continue
            if val in seen:
                return []  # two given cells in this column already clash
            seen.add(val)

    all_quandles = []
    backtrack_partial(0, 0, order, table, all_quandles)
    return all_quandles

def relabel(quandle, perm):
    # apply the relabeling i -> perm[i] to the whole table
    order = len(quandle)
    new = [[0] * order for _ in range(order)]
    for i in range(order):
        for j in range(order):
            new[perm[i]][perm[j]] = perm[quandle[i][j]]
    return new

def build_permutations(current, used, order, all_perms):
    # standard backtracking: extend `current` with every value not used yet
    if len(current) == order:
        all_perms.append(list(current))
    else:
        for val in range(order):
            if not used[val]:
                used[val] = True
                current.append(val)
                build_permutations(current, used, order, all_perms)
                current.pop()
                used[val] = False

def gen_all_permutations(order):
    # every ordering of 0..order-1, as a list of lists (order! of them)
    all_perms = []
    build_permutations([], [False] * order, order, all_perms)
    return all_perms

def canonical_form(quandle, perms=None):
    # smallest table over all n! relabelings; two quandles are isomorphic
    # exactly when their canonical forms are equal, basically if A is is the 
    # canonical form of B then A ~ B, thus if C has canonical form A, then A ~ C
    # so B ~ C
    order = len(quandle)
    if perms is None:
        perms = gen_all_permutations(order)
    best = None
    for perm in perms:
        candidate = tuple(tuple(row) for row in relabel(quandle, perm))
        if best is None or candidate < best:
            best = candidate
    return best

def up_to_isomorphism(quandles):
    # keeps one representative from each isomorphism class
    seen = set()
    representatives = []
    if len(quandles) == 0:
        return representatives
    # every quandle here has the same order, so build the permutations once
    perms = gen_all_permutations(len(quandles[0]))
    for q in quandles:
        key = canonical_form(q, perms)
        if key not in seen:
            seen.add(key)
            representatives.append(q)
    return representatives

def is_homomorphism(quandle_1, quandle_2, mapping):
    order_1 = len(quandle_1)
    order_2 = len(quandle_2)
    for i in range(order_1):
        for j in range(order_1):
            if (mapping[quandle_1[i][j]] != quandle_2[mapping[i]][mapping[j]]):
                return False
    return True

def gen_all_homomorphisms(quandle_1, quandle_2):
    all_homomorphisms = []
    order_1 = len(quandle_1)
    order_2 = len(quandle_2)

    candidate_map = [0] * order_1
    total = order_2 ** order_1
    for count in range(total):
        remainder = count
        for i in range(0, order_1):
            candidate_map[i] = remainder % order_2
            remainder = remainder // order_2

        if is_homomorphism(quandle_1, quandle_2, candidate_map):
            all_homomorphisms.append(list(candidate_map))

    return all_homomorphisms

def is_permutation(mapping, order):
    seen = set()
    for val in mapping:
        if val in seen:
            return False
        seen.add(val)
    return True

def gen_all_isomorphisms(quandle_1, quandle_2):
    order_1 = len(quandle_1)
    order_2 = len(quandle_2)

    if order_1 != order_2:
        return []  # can't have a bijection between different-sized sets

    all_homomorphisms = gen_all_homomorphisms(quandle_1, quandle_2)

    all_isomorphisms = []
    for mapping in all_homomorphisms:
        if is_permutation(mapping, order_1):
            all_isomorphisms.append(mapping)

    return all_isomorphisms

def build_presentation(crossings):
    # each (a, b, c) represents a = b tri c
    arcs = set()
    relations = []

    for crossing in crossings:
        a, b, c = crossing
        arcs.update((a, b, c))
        relations.append((a, b, c))

    if len(arcs) == 0:
        arcs.add(0)

    return {"arcs": sorted(arcs), "relations": relations}

def is_knot_homomorphism(presentation, target, mapping):
    images = {}
    for i in range(len(presentation["arcs"])):
        images[presentation["arcs"][i]] = mapping[i]
    for a, b, c in presentation["relations"]:
        if target[images[b]][images[c]] != images[a]:
            return False
    return True

def count_knot_homomorphisms(presentation, target):
    m = len(presentation["arcs"])
    n = len(target)
    candidate_map = [0] * m
    all_maps = []

    for count in range(n ** m):
        remainder = count
        for i in range(m):
            candidate_map[i] = remainder % n
            remainder = remainder // n
        if is_knot_homomorphism(presentation, target, candidate_map):
            all_maps.append(list(candidate_map))
    return len(all_maps), all_maps

def compare_knot_counts(crossings1, crossings2, target):
    presentation1 = build_presentation(crossings1)
    presentation2 = build_presentation(crossings2)
    count1, map1 = count_knot_homomorphisms(presentation1, target)
    count2, map2 = count_knot_homomorphisms(presentation2, target)
    print(f"|Hom(Q(L1), T)| = {count1}")
    print(f"|Hom(Q(L2), T)| = {count2}")

    if count1 != count2:
        print(f"L1 and L2 are different knots/links.")
    else:
        print("The counts match; this target cannot distinguish them.")

    return count1, count2

def has_all_trivial_maps(presentation, target, maps):
    m = len(presentation["arcs"])
    for i in range(len(target)):
        constant_map = [i] * m
        if constant_map not in maps:
            return False
    return True

def read_quandle_table(order, allow_blank=False):
    if allow_blank:
        print(f"Enter the {order}x{order} table, one row at a time, "
              f"space-separated (use -1 for unknown cells):")
    else:
        print(f"Enter the {order}x{order} table, one row at a time, space-separated:")

    table = []
    for i in range(order):
        raw = input(f"Row {i}: ").split()
        table.append([int(x) for x in raw])
    return table

def read_fundemental_quandle(r):
    # reads r crossings, one per line, each as three space-separated arc
    # labels "a b c" meaning arc_a = arc_b rhd arc_c. the labels can be any
    # integers, build_presentation collects the arcs from the crossings.
    crossings = []
    for i in range(0, r):
        crossing = input(f"Crossing {i}: ").split()
        crossings.append([int(x) for x in crossing])
    return crossings

def read_subset(quandle_order,num_endo):
    endo_maps = {x: [] for x in range(quandle_order)}
    for i in range(num_endo):
        sub_endo = input(f"Enter endomorphism {i+1}: ").split()
        for j in range(len(sub_endo)):
            endo_maps[j].append(int(sub_endo[j]))
    return endo_maps

def adj_matrix_builder(hom_set, endo_subset):
    k = len(hom_set)
    adj_matrix = [[0] * k for i in range(k)]
    for i in range(k):
        valid_hom = hom_set[i]
        for x in range(len(endo_subset[0])):
            phi_ci = []
            for val in valid_hom:
                phi_ci.append(endo_subset[val][x])
            for j in range(k):
                if phi_ci == hom_set[j]:
                    adj_matrix[i][j] += 1
    return adj_matrix
    
def vertex_label(mapping):
    label = tuple(mapping)
    return str(label)

def print_adjacency_matrix(hom_set, adjacency_matrix):
    labels = []
    for mapping in hom_set:
        labels.append(vertex_label(mapping))

    print("\nAdjacency Matrix:")
    width = 10
    print("".ljust(width), end = "")
    for label in labels:
        print(label.center(width), end = "")
    print()

    for i in range(len(adjacency_matrix)):
        print(labels[i].ljust(width), end = "")
        for val in adjacency_matrix[i]:
            print(str(val).center(width), end = "")
        print()

def check_closure(hom_set, quandle):
    image = []
    seen = set()
    for element in hom_set:
        if element not in seen:
            seen.add(element)
            image.append(element)
    i = 0
    while i < len(image):
        a = image[i]
        for j in range(i + 1):
            b = image[j]
            for value in (quandle[a][b], quandle[b][a]):
                if value not in seen:
                    seen.add(value)
                    image.append(value)
        i += 1
    return image, len(image)

def maps_to_subset(maps, order):
    # turns a list of maps (each a list with maps[x] = image of x) into the
    # {x: [image of x under each map]} format used by read_subset,
    # select_endomorphisms and adj_matrix_builder
    subset = {x: [] for x in range(order)}
    for mapping in maps:
        for x in range(order):
            subset[x].append(mapping[x])
    return subset

def zero_matrix(rows, cols):
    return [[0] * cols for _ in range(rows)]

def edge_matrix_builder(src_homs, tgt_homs, map_subset):
    # generalization of adj_matrix_builder: entry [i][j] counts the maps m in
    # map_subset with m o src_homs[i] == tgt_homs[j]. rows = len(src_homs),
    # cols = len(tgt_homs), so it need not be square. with src = tgt and
    # map_subset = S_i this is the intra-layer matrix, and with tgt = the
    # homs into X_{i+1} and map_subset = G_i it is the inter-layer matrix
    matrix = zero_matrix(len(src_homs), len(tgt_homs))
    if len(map_subset) == 0:
        return matrix
    num_maps = len(map_subset[0])
    tgt_index = {tuple(h): j for j, h in enumerate(tgt_homs)}
    for i in range(len(src_homs)):
        f = src_homs[i]
        for x in range(num_maps):
            image = tuple(map_subset[val][x] for val in f)
            if image not in tgt_index:
                raise ValueError("a map in the subset does not send a coloring "
                                 "to a valid coloring of the target quandle")
            matrix[i][tgt_index[image]] += 1
    return matrix

def compute_hyperquiver(link, D):
    # link: a presentation (as returned by build_presentation)
    # D = (X_list, S_list, G_list):
    #   X_list[i]: quandle table X_{i} (a trailing [] is the empty quandle)
    #   S_list[i]: subset of End(X_{i}), in the {x: [images]} format
    #   G_list[i]: subset of Hom(X_{i}, X_{i+1}), in the same format
    #
    # returns (hom_sets, hyperquiver) where hom_sets[i] lists the vertices
    # (colorings) of quiver i, and hyperquiver[i][j] is the adjacency matrix
    # of edges from quiver i to quiver j, of size
    # len(hom_sets[i]) x len(hom_sets[j])
    X_list, S_list, G_list = D
    layers = len(X_list)

    hom_sets = []
    for X in X_list:
        if len(X) == 0:
            hom_sets.append([])
        else:
            count, maps = count_knot_homomorphisms(link, X)
            hom_sets.append(maps)

    hyperquiver = []
    for i in range(layers):
        row = []
        for j in range(layers):
            if i == j and i < len(S_list):
                # E_{i -> i}: f' = s o f for s in S_i
                block = edge_matrix_builder(hom_sets[i], hom_sets[i], S_list[i])
            elif j == i + 1 and i < len(G_list):
                # E_{i -> i+1}: h = g o f for g in G_i
                block = edge_matrix_builder(hom_sets[i], hom_sets[j], G_list[i])
            else:
                block = zero_matrix(len(hom_sets[i]), len(hom_sets[j]))
            row.append(block)
        hyperquiver.append(row)
    return hom_sets, hyperquiver

def in_degrees(adj_matrix):
    # in-degree of every vertex = column sum (parallel edges count separately);
    # also works for the rectangular inter-layer blocks
    return [sum(column) for column in zip(*adj_matrix)]

def in_degree_polynomial(adj_matrix):
    polynomial = {}
    for degree in in_degrees(adj_matrix):
        if degree in polynomial:
            polynomial[degree] += 1
        else:
            polynomial[degree] = 1
    return polynomial

def add_term(polynomial, monomial, coefficient=1):
    polynomial[monomial] = polynomial.get(monomial, 0) + coefficient

def hyperquiver_polynomial(link, D):
    # returns {monomial: coefficient}, where a monomial is a tuple of
    # (variable, exponent) pairs, so two links can be compared with ==
    X_list = D[0]
    hom_sets, hyperquiver = compute_hyperquiver(link, D)
    layers = len(X_list)

    # |Im(f)| for every vertex f of every quiver
    image_sizes = []
    for i in range(layers):
        image_sizes.append([check_closure(f, X_list[i])[1] for f in hom_sets[i]])

    polynomial = {}
    for i in range(layers):
        # first sum: one term per vertex f of quiver i, using only E_{i->i}
        degrees = in_degrees(hyperquiver[i][i])
        for a in range(len(hom_sets[i])):
            add_term(polynomial, (("u", degrees[a]), ("v", image_sizes[i][a])))

        # second sum: one term per edge (f, g, h) in E_{i->i+1}; the entry
        # block[a][b] is the number of such edges, so it is the coefficient
        if i + 1 < layers:
            block = hyperquiver[i][i + 1]
            degrees = in_degrees(block)
            for a in range(len(block)):
                for b in range(len(block[a])):
                    if block[a][b] > 0:
                        monomial = (("w", degrees[b]),
                                    (f"v_{i + 1}", image_sizes[i][a]),
                                    (f"v_{i + 2}", image_sizes[i + 1][b]))
                        add_term(polynomial, monomial, block[a][b])
    return polynomial

def hyperquiver_polynomial_string(polynomial):
    terms = []
    for monomial in sorted(polynomial, reverse=True):
        factors = ""
        for name, exponent in monomial:
            factors += f"{name}^{exponent}"
        terms.append(f"{polynomial[monomial]}{factors}")
    if len(terms) == 0:
        return "0"
    return "+".join(terms)


def select_endomorphisms(quandle):
    return select_homomorphisms(quandle, quandle, "Endomorphisms")

def build_hyperquivers(crossings1, D, name1="Knot 1"):
    presentation1 = build_presentation(crossings1)
    # presentation2 = build_presentation(crossings2)

    polynomial1 = hyperquiver_polynomial(presentation1, D)
    # polynomial2 = hyperquiver_polynomial(presentation2, D)

    print(f"\n{name1}:")
    print("Hyperquiver polynomial:", hyperquiver_polynomial_string(polynomial1))
    # print(f"\n{name2}:")
    # print("Hyperquiver polynomial:", hyperquiver_polynomial_string(polynomial2))

    return polynomial1#, polynomial2

def select_S_and_G(X_list, preset_S=None):
    # shared by the -hq and -karina workflows. for every layer i it picks the
    # endomorphism subset S_i of X_i and (except for the last layer) the
    # homomorphism subset G_i from X_i to X_{i+1}, each one either generated
    # and selected or entered by hand (see choose_homomorphisms). preset_S, if
    # given, is used as S_1 without asking (karina mode)
    k = len(X_list)
    S_list = []
    G_list = []
    for i in range(k):
        if i == 0 and preset_S is not None:
            S_list.append(preset_S)
        else:
            S_list.append(choose_homomorphisms(X_list[i], X_list[i],
                                               f"Endomorphisms S_{i + 1} of X_{i + 1}"))
        if i + 1 < k:
            G_list.append(choose_homomorphisms(X_list[i], X_list[i + 1],
                                               f"Homomorphisms G_{i + 1} from X_{i + 1} to X_{i + 2}"))
    return S_list, G_list

def hyperquiver_workflow():
    inpt = ""
    while inpt != "y":
        num_links = int(input("How many links do you want to compare?\n"))
        link_names = []
        crossings_list = []
        for m in range (num_links):
            name, crossings = read_knot(m + 1)
            link_names.append(name)
            crossings_list.append(crossings)
        k = int(input("\nNumber of quandles k in the sequence X_1, ..., X_k: "))
        while k < 1:
            k = int(input("Please enter a positive number: "))
        X_list = []
        for i in range(k):
            X_list.append(select_target_quandle(f"Quandle X_{i + 1} (for BOTH knots/links)"))
        for m in range(num_links):
            for n in range(num_links):
                for i in range(k):
                    if (n > m):
                        count1, count2 = get_quandle_coloring_number(crossings_list[m], crossings_list[n], X_list[i])
                        print(f"X_{i + 1}: |Hom(Q_X({link_names[m]}), X_{i + 1})| = {count1}, |Hom(Q_X({link_names[n]}), X_{i + 1})| = {count2}")
        print("Would you like to select these knots and quandles? (y/N):", end='')
        inpt = input()

    S_list, G_list = select_S_and_G(X_list)

    print("\nUsing the same quandles, endomorphisms and homomorphisms for both knots/links.")
    for i in range(num_links):
        build_hyperquivers(crossings_list[i], (X_list, S_list, G_list), link_names[i])

def karina_workflow():
    print("This is the Karina mode, this means the first quandle and endomorphism sets will be chosen to match example 8 in her thesis. This means you do not get to choose either of these things.")
    inpt = ""
    while inpt != "y":
        num_links = int(input("How many links do you want to compare?\n"))
        link_names = []
        crossings_list = []
        for m in range (num_links):
            name, crossings = read_knot(m + 1)
            link_names.append(name)
            crossings_list.append(crossings)
        k = int(input("\nNumber of quandles k in the sequence X_1, ..., X_k: "))
        # while k < 1:
        #     k = int(input("Please enter a positive number: "))
        X_list = []
        X_list.append([[0, 3, 1, 2, 2, 1, 0, 3],
                       [2, 1, 3, 0, 3, 0, 1, 2],
                       [3, 0, 2, 1, 0, 3, 2, 1],
                       [1, 2, 0, 3, 1, 2, 3, 0],
                       [7, 7, 7, 7, 4, 4, 4, 4],
                       [4, 4, 4, 4, 5, 5, 5, 5],
                       [6, 6, 6, 6, 6, 6, 6, 6],
                       [5, 5, 5, 5, 7, 7, 7, 7]])
        for i in range(1, k):
            X_list.append(select_target_quandle(f"Quandle X_{i + 1} (for BOTH knots/links)"))
        for m in range(num_links):
            for n in range(num_links):
                for i in range(k):
                    if (n > m):
                        count1, count2 = get_quandle_coloring_number(crossings_list[m], crossings_list[n], X_list[i])
                        print(f"X_{i + 1}: |Hom(Q_X({link_names[m]}), X_{i + 1})| = {count1}, |Hom(Q_X({link_names[n]}), X_{i + 1})| = {count2}")
        print("Would you like to select these knots and quandles? (y/N):", end='')
        inpt = input()

    # S_1 is fixed to the endomorphism from example 8, everything else is chosen
    S_list, G_list = select_S_and_G(
        X_list, {0: [6], 1: [6], 2: [6], 3: [6], 4: [4], 5: [4], 6: [5], 7: [4]})

    print("\nUsing the same quandles, endomorphisms and homomorphisms for both knots/links.")
    for i in range(num_links):
        build_hyperquivers(crossings_list[i], (X_list, S_list, G_list), link_names[i])

def auto_workflow():
    link_names = ["L2a1", "L7a5", "L7a6", "L6a1", "L4a1", 
                  "L7a2", "L7n1", "L5a1", "L6a2", "L7a3", 
                  "L7n2", "L7a1", "L7a4", "L6a3", "L6a5", 
                  "L6n1", "L6a4", "L7a7",]
    X1 = [
        [0, 3, 1, 2, 2, 1, 0, 3],
        [2, 1, 3, 0, 3, 0, 1, 2],
        [3, 0, 2, 1, 0, 3, 2, 1],
        [1, 2, 0, 3, 1, 2, 3, 0],
        [7, 7, 7, 7, 4, 4, 4, 4],
        [4, 4, 4, 4, 5, 5, 5, 5],
        [6, 6, 6, 6, 6, 6, 6, 6],
        [5, 5, 5, 5, 7, 7, 7, 7],
    ]
    S1 = maps_to_subset([[6, 6, 6, 6, 4, 4, 5, 4]], len(X1))

    k = int(input("Total number of quandles, including X_1 (at least 2): "))
    while k < 2:
        k = int(input("Please enter an integer of at least 2: "))

    X_list = [X1]
    for i in range(1, k):
        X_list.append(select_target_quandle(
            f"Quandle X_{i + 1} (for ALL selected links)"))
    S_list, G_list = select_S_and_G(X_list, preset_S=S1)
    D = (X_list, S_list, G_list)
    results = {}
    for name in link_names:
        results[name] = build_hyperquivers(knot_database[name], D, name)

    return results

def write_quandles_to_file(quandles, filename):
    f = open(filename, "w")
    f.write(f"Number of quandles: {len(quandles)}\n")
    for i in range(len(quandles)):
        f.write(f"\nQuandle {i+1}\n")
        for row in quandles[i]:
            f.write(str(row) + "\n")
    f.close()

def write_results(quandles, keep_all):
    found = len(quandles)
    if not keep_all:
        quandles = up_to_isomorphism(quandles)
    write_quandles_to_file(quandles, "quandles-out.txt")
    if keep_all:
        print(f"Found {found} labelled quandles. All written to quandles-out.txt")
    else:
        print(f"Found {found} labelled quandles, {len(quandles)} up to isomorphism. "
              f"Written to quandles-out.txt")

def write_dot(hom_set, adj_matrix, filename="quiver.dot"):
    k = len(hom_set)
    with open(filename, "w") as f:
        f.write("digraph quiver {\n")
        f.write(f'  overlap=false; splines=curved; sep="+{k * 5}"; start=1;\n')
        f.write("  node [shape=circle, fontsize=10];\n")
        for i in range(k):
            f.write(f'  {i} [label="{vertex_label(hom_set[i])}"];\n')
        for i in range(k):
            for j in range(k):
                w = adj_matrix[i][j]
                if w > 0:
                    f.write(f'  {i} -> {j} [label="{w}", penwidth={min(w, 6)}, '
                            f'len={2.0 / w:.2f}];\n')
        f.write("}\n")

def render_dot(in_file="quiver.dot", out_file="quiver.png", engine="neato"):
    import shutil, subprocess, os
    if (shutil.which(engine) is None):
        print(f"ERROR: {engine} engine not recognized")
        return
    subprocess.run([engine, "-Tpng", "-Gdpi=200", in_file, "-o", out_file])
    os.remove(in_file)
    print(f"Rendered {out_file}")


# def link_components(crossings):
#     parent = {}
 
#     def find(x):
#         parent.setdefault(x, x)
#         while parent[x] != x:
#             parent[x] = parent[parent[x]]
#             x = parent[x]
#         return x
 
#     for a, b, c in crossings:
#         find(c)
#         parent[find(a)] = find(b)
 
#     groups = {}
#     for x in list(parent):
#         groups.setdefault(find(x), set()).add(x)
#     return sorted(sorted(g) for g in groups.values())
 
 
# def reverse_components(crossings, components_to_reverse):
#     flipped = set()
#     for comp in components_to_reverse:
#         flipped.update(comp)
#     new = []
#     for a, b, c in crossings:
#         if c in flipped:
#             new.append((b, a, c))
#         else:
#             new.append((a, b, c))
#     return new
 
 
# def choose_orientation(name, crossings):
#     # only matters for links (2+ components)
#     comps = link_components(crossings)
#     if len(comps) < 2:
#         return crossings
 
#     print(f"\n{name} has {len(comps)} components:")
#     for i in range(len(comps)):
#         print(f"  component {i + 1}: arcs {comps[i]}")
 
#     while True:
#         raw = input("Components to reverse, e.g. 1 or 1 3 (blank = keep as is): ").split()
#         if all(x.isdigit() and 1 <= int(x) <= len(comps) for x in raw):
#             break
#         print("Please enter component numbers from the list above.")
 
#     chosen = [comps[int(x) - 1] for x in set(raw)]
#     return reverse_components(crossings, chosen)

def read_knot(knot_number):
    print(f"\n-- Knot/link {knot_number} --")
    print("1. Choose from the built-in list")
    print("2. Enter crossing relations manually")
    choice = int(input("Choose 1 or 2: "))
    while choice != 1 and choice != 2:
        choice = int(input("Please enter 1 or 2: "))

    if choice == 1:
        print("\nAvailable knots/links:")
        for name in knot_database:
            print(name)
        while True:
            name = input("Enter a name, such as K3_1 or L2a1: ").strip()
            if name in knot_database:
                return name, knot_database[name]
            print("Please choose a name from the list.")

    else:
        name = input("Name for this knot/link: ").strip()
        r = int(input("Number of crossings: "))
        while r < 0:
            r = int(input("Please enter 0 or a positive number: "))
        print("Each crossing a b c means a = b trig c.")
        crossings = read_fundemental_quandle(r)
        return name, crossings

def select_target_quandle(title="Target quandle for BOTH knots/links"):
    while True:
        print(f"\n-- {title} --")
        print("1. Generate quandles and select one")
        print("2. Enter a quandle table manually")
        choice = int(input("Choose 1 or 2: "))
        n = int(input("Quandle order: "))
        while n < 1:
            n = int(input("Please enter a positive order: "))

        if choice == 1:
            blank = [[-1] * n for _ in range(n)]
            print("Generating quandles...")
            quandles = gen_all_quandles_from_partial(blank)
            quandles_i = up_to_isomorphism(quandles)
            print(f"Found {len(quandles)} labelled quandles, {len(quandles_i)} up to isomorphism.")

            write_quandles_to_file(quandles_i, "quandles-out.txt")
            print("Open quandles-out.txt to see the numbered quandle tables.")

            number = int(input("Select a quandle by number: "))
            while number < 1 or number > len(quandles_i):
                number = int(input(f"Please enter a number from 1 to {len(quandles_i)}: "))
            return quandles_i[number - 1]

        else:
            print(f"Make sure to input elements starting from 0.")
            table = read_quandle_table(n)
            if not (is_quandle(table) and is_right_distributive_partial(table, n, n - 1)):
                print("Invalid quandle. Please try again.")
                continue
            return table

def select_homomorphisms(source, target, name="Homomorphisms"):
    homomorphisms = gen_all_homomorphisms(source, target)
    print(f"\n{name} ({len(homomorphisms)}):")
    for i in range(len(homomorphisms)):
        print(f"{i + 1}: {homomorphisms[i]}")

    valid_numbers = []
    for i in range(len(homomorphisms)):
        valid_numbers.append(str(i + 1))
    valid = False
    while not valid:
        raw = input("Enter list numbers, such as 1 2,  1 2 3, or all: ").strip()
        selected = []
        valid = True
        if raw.lower() == "all":
            selected = homomorphisms
        else:
            for item in raw.split():
                if item not in valid_numbers:
                    valid = False
                    break
                number = int(item)
                mapping = homomorphisms[number - 1]
                if mapping not in selected:
                    selected.append(mapping)
        if len(selected) == 0:
            valid = False
        if not valid:
            print("Please enter valid list numbers or all.")

    return maps_to_subset(selected, len(source))

def parse_map(raw):
    # accepts "0 1 2 3", "0, 1, 2, 3" or "[0, 1, 2, 3]" -> [0, 1, 2, 3]
    cleaned = raw.replace("[", " ").replace("]", " ").replace(",", " ")
    return [int(x) for x in cleaned.split()]

def read_maps(source, target, name="Homomorphisms"):
    # reads a set of homomorphisms source -> target by hand. a map is the list
    # [f(0), f(1), ..., f(n-1)], so the identity on an order 4 quandle is
    # [0, 1, 2, 3]. every map is checked with is_homomorphism before it is
    # accepted. returns the maps as a list of lists
    n = len(source)
    m = len(target)
    print(f"Enter each map as {n} images, entry i is the image of element i "
          f"(for example {list(range(n))} sends every element to itself).")
    count = int(input(f"How many maps in {name}? "))
    while count < 1:
        count = int(input("Please enter a positive number: "))

    maps = []
    while len(maps) < count:
        raw = input(f"Map {len(maps) + 1}: ")
        try:
            mapping = parse_map(raw)
        except ValueError:
            print("Please enter integers only.")
            continue
        if len(mapping) != n:
            print(f"A map needs exactly {n} entries.")
        elif any(val < 0 or val >= m for val in mapping):
            print(f"Every entry must be between 0 and {m - 1}.")
        elif not is_homomorphism(source, target, mapping):
            print("That map is not a homomorphism, try again.")
        elif mapping in maps:
            print("You already entered that map.")
        else:
            maps.append(mapping)
    return maps

def choose_homomorphisms(source, target, name="Homomorphisms"):
    # same two options as select_target_quandle: generate and select from the
    # list, or enter the maps by hand. returns the {x: [images]} format, just
    # like select_homomorphisms
    print(f"\n-- {name} --")
    print("1. Generate all and select from the list")
    print("2. Enter maps manually")
    choice = int(input("Choose 1 or 2: "))
    while choice != 1 and choice != 2:
        choice = int(input("Please enter 1 or 2: "))

    if choice == 1:
        return select_homomorphisms(source, target, name)
    return maps_to_subset(read_maps(source, target, name), len(source))

def select_endomorphisms(quandle):
    return select_homomorphisms(quandle, quandle, "Endomorphisms")

def in_degree_polynomial(adj_matrix):
    polynomial = {}
    for col in range(len(adj_matrix)):
        degree = 0
        for row in range(len(adj_matrix)):
            degree += adj_matrix[row][col]
        if degree in polynomial:
            polynomial[degree] += 1
        else:
            polynomial[degree] = 1
    return polynomial

def polynomial_string(polynomial):
    terms = []
    for degree in sorted(polynomial, reverse=True):
        coefficient = polynomial[degree]
        terms.append(f"{coefficient}u^{degree}")
    if len(terms) == 0:
        return "0"
    return "+".join(terms)

def get_quandle_coloring_number(crossings1, crossings2, target, name1="Knot 1", name2="Knot 2"):
    presentation1 = build_presentation(crossings1)
    presentation2 = build_presentation(crossings2)

    count1, maps1 = count_knot_homomorphisms(presentation1, target)
    count2, maps2 = count_knot_homomorphisms(presentation2, target)

    return (count1, count2)

def image_enhancement_polynomial(maps, target):
    # Phi_Im(L) = sum over colorings f in Hom(Q(L), T) of u^|Im(f)|.
    # maps is the list of colorings from count_knot_homomorphisms. returns
    # {|Im f|: number of colorings with that image size}, the same format as
    # in_degree_polynomial, so polynomial_string can print it
    polynomial = {}
    for f in maps:
        add_term(polynomial, check_closure(f, target)[1])
    return polynomial

def image_enhancement_workflow():
    inpt = ""
    while inpt != "y":
        num_links = int(input("How many links do you want to compute the image enhancement polynomial for?\n"))
        link_names = []
        crossings_list = []
        for m in range (num_links):
            name, crossings = read_knot(m + 1)
            link_names.append(name)
            crossings_list.append(crossings)
        target = select_target_quandle("Target quandle (for ALL knots/links)")

        maps_list = []
        for m in range(num_links):
            count, maps = count_knot_homomorphisms(build_presentation(crossings_list[m]), target)
            maps_list.append(maps)
            print(f"|Hom(Q_X({link_names[m]}), X)| = {count}")
        print("Would you like to select these knots and quandle? (y/N):", end='')
        inpt = input()

    polynomials = []
    for m in range(num_links):
        polynomial = image_enhancement_polynomial(maps_list[m], target)
        polynomials.append(polynomial)
        print(f"\n{link_names[m]}:")
        print("Image enhancement polynomial:", polynomial_string(polynomial))

    for m in range(num_links):
        for n in range(m + 1, num_links):
            if polynomials[m] != polynomials[n]:
                print(f"\n{link_names[m]} and {link_names[n]} are distinguished by the image enhancement polynomial.")
            else:
                print(f"\n{link_names[m]} and {link_names[n]} are not distinguished by the image enhancement polynomial for this target quandle.")

    return polynomials

def compare_knots(crossings1, crossings2, target, endo_subset, name1="Knot 1", name2="Knot 2"):
    presentation1 = build_presentation(crossings1)
    presentation2 = build_presentation(crossings2)

    count1, maps1 = count_knot_homomorphisms(presentation1, target)
    count2, maps2 = count_knot_homomorphisms(presentation2, target)

    adj1 = adj_matrix_builder(maps1, endo_subset)
    adj2 = adj_matrix_builder(maps2, endo_subset)

    polynomial1 = in_degree_polynomial(adj1)
    polynomial2 = in_degree_polynomial(adj2)
    
    print(f"\n{name1}: {count1} elements in the Hom-set.")
    print("In-degree polynomial:", polynomial_string(polynomial1))
    print_adjacency_matrix(maps1, adj1)

    print(f"\n{name2}: {count2} elements in the Hom-set.")
    print("In-degree polynomial:", polynomial_string(polynomial2))
    print_adjacency_matrix(maps2, adj2)

    write_dot(maps1, adj1, "knot1.dot")
    write_dot(maps2, adj2, "knot2.dot")

    render_dot("knot1.dot", "knot1.png", engine="neato")
    render_dot("knot2.dot", "knot2.png", engine="neato")

    if polynomial1 != polynomial2:
        print("\nDifferent polynomials: the knots/links are different.")

    else:
        print("\nThe in-degree polynomials match.")
        print("These knots/links are not distinguished by the in-degree polynomial for the selected target quandle and endomorphism subset.")

    return polynomial1, polynomial2

def comparison_workflow():
    inpt = ""
    while inpt != "y":
        name1, crossings1 = read_knot(1)
        name2, crossings2 = read_knot(2)
        target = select_target_quandle()
        count1, count2 = get_quandle_coloring_number(crossings1, crossings2, target)
        print(f"Q_X({name1}) = {count1}\nQ_X({name2}) = {count2}")
        print("Would you like to select these knots and quandle? (y/N):", end='')
        inpt = input()
    X_list = []
    X_list.append(target)
    # endo_subset = select_endomorphisms(target)
    S_list, G_list = select_S_and_G(X_list)
    print("\nUsing the same target quandle and endomorphisms for both knots/links.")
    compare_knots(crossings1, crossings2, target, S_list[0], name1, name2)

def print_usage():
    print("Usage:")
    print("  python3 quandles.py -v n           Validate a quandle table of order n")
    print("  python3 quandles.py -g n [-a]      Generate all quandles of order n (up to isomorphism) -> quandles-out.txt")
    print("  python3 quandles.py -p n [-a]      Complete a partial quandle table of order n (up to isomorphism) -> quandles-out.txt")
    print("  python3 quandles.py -m n1 n2       List all homomorphisms/isomorphisms between two quandles")
    print("  python3 quandles.py -f r1 n2       List all homomorphisms from a fundamental quandle")
    print("                                     (r1 crossings, arcs inferred from them) to a quandle of order n2")
    print("  python3 quandles.py -q r1 n2 ne    Build the quandle quiver adjacency matrix using the endomorphism subset of the target quandle")
    print("  -a keeps every labelled quandle instead of one per isomorphism class")
    print("  python3 quandles.py -e n           Generate all of the endomorphisms from a finate quandle to itself")
    print("  python3 quandles.py -c             Compare two knots/links using in-degree polynomials")
    print("  python3 quandles.py -hq            Compare two knots/links using the hyperquiver polynomial")
    print("                                     (endo/homomorphism sets can be generated or entered by hand)")
    print("  python3 quandles.py -karina        Karina mode!")
    print("  python3 quandles.py -ie            Compute the image enhancement polynomial of knots/links for one target quandle")

def main():
    args = sys.argv[1:]

    if len(args) == 0:
        print_usage()
        return

    mode = args[0]
    keep_all = "-a" in args

    if mode == "-v":
        n = int(args[1])
        table = read_quandle_table(n)
        print(is_quandle(table) and is_right_distributive_partial(table, n, n - 1))

    elif mode == "-g":
        # generating everything is just completing a table of all unknowns
        n = int(args[1])
        blank = [[-1] * n for _ in range(n)]
        write_results(gen_all_quandles_from_partial(blank), keep_all)

    elif mode == "-p":
        n = int(args[1])
        partial = read_quandle_table(n, allow_blank=True)
        write_results(gen_all_quandles_from_partial(partial), keep_all)

    elif mode == "-m":
        n1 = int(args[1])
        n2 = int(args[2])

        print(f"-- Quandle 1 (order {n1}) --")
        quandle_1 = read_quandle_table(n1)
        print(f"-- Quandle 2 (order {n2}) --")
        quandle_2 = read_quandle_table(n2)

        homomorphisms = gen_all_homomorphisms(quandle_1, quandle_2)
        isomorphisms = gen_all_isomorphisms(quandle_1, quandle_2)

        print(f"\nHomomorphisms ({len(homomorphisms)}):")
        for mapping in homomorphisms:
            print(mapping)

        print(f"\nIsomorphisms ({len(isomorphisms)}):")
        for mapping in isomorphisms:
            print(mapping)

    elif mode == "-f":
        r1 = int(args[1])
        n2 = int(args[2])

        print(f"-- Fundemental Quandle 1 ({r1} crossings) -- ")
        name, crossings = read_knot(1) #read_fundemental_quandle(r1)

        print(f"-- Quandle 2 (order {n2}) --")
        quandle_2 = read_quandle_table(n2)
        if not (is_quandle(quandle_2) and is_right_distributive_partial(quandle_2, n2, n2 - 1)):
            print(f"ERROR: Inputted quandle is invalid")
            return

        presentation = build_presentation(crossings)
        count, homomorphisms = count_knot_homomorphisms(presentation, quandle_2)

        print(f"\nArcs: {presentation['arcs']} (each map below gives the images of these arcs, in order)")
        print(f"Homomorphisms ({count}):")
        for mapping in homomorphisms:
            print(mapping)

    elif mode == "-q":
        r1 = int(args[1])
        n2 = int(args[2])
        n_endo = int(args[3])

        print(f"-- Fundemental Quandle 1 ({r1} crossings) -- ")
        crossings = read_fundemental_quandle(r1)
        
        print(f"-- Quandle 2 (order {n2}) --")
        quandle_2 = read_quandle_table(n2)
        if not (is_quandle(quandle_2) and is_right_distributive_partial(quandle_2, n2, n2 - 1)):
            print(f"ERROR: Inputted quandle is invalid")
            return

        presentation = build_presentation(crossings)
        count, homomorphisms = count_knot_homomorphisms(presentation, quandle_2)

        endo_subset = read_subset(n2, n_endo)
        adj_matrix = adj_matrix_builder(homomorphisms, endo_subset)
        print_adjacency_matrix(homomorphisms, adj_matrix)
        write_dot(homomorphisms, adj_matrix)
        render_dot(engine="neato")
        
    elif mode == "-e":
        n1 = int(args[1])

        print(f"-- Quandle 1 (order {n1}) --")
        quandle_1 = read_quandle_table(n1)
    
        homomorphisms = gen_all_homomorphisms(quandle_1, quandle_1)

        print(f"\nEndomorphisms ({len(homomorphisms)}):")
        for mapping in homomorphisms:
            print(mapping)

    elif mode == "-c":
        comparison_workflow()

    elif mode == "-hq":
        hyperquiver_workflow()

    elif mode == "-karina":
        karina_workflow()

    elif mode == "-ie":
        image_enhancement_workflow()

    elif mode == "-auto":
        auto_workflow()

    else:
        print(f"Unknown mode: {mode}")
        print_usage()
main()