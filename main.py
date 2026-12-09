"""Shortest Path Blitz solver.

Reads the single case file in /input, answers every query with the exact
shortest directed distance (or -1), and writes one answer per line to the
matching file in /output.

Method: queries are grouped by source, so one search per distinct source
answers all of that source's queries, stopping as soon as every target
asked from that source has been settled. The search is Dijkstra over a
binary heap, or Dial's bucket queue when every edge weight is small.
Distances are Python integers throughout, so answers past 2**53 stay
exact.
"""

from heapq import heappop, heappush
from os import listdir

INF = float("inf")
MASK = (1 << 40) - 1


def heap_search(adj, n, s, targets):
    """Dijkstra from s; stop once every target is settled. Fresh dist."""
    dist = [INF] * n
    dist[s] = 0
    flag = bytearray(n)
    left = 0
    for t in targets:
        if not flag[t]:
            flag[t] = 1
            left += 1
    # Node ids are below 2**15, so a heap key packs (distance, node)
    # into one integer.
    heap = [s]
    push = heappush
    pop = heappop
    mask = MASK
    while heap:
        key = pop(heap)
        u = key & 32767
        d = key >> 15
        if d != dist[u]:
            continue
        if flag[u]:
            flag[u] = 0
            left -= 1
            if not left:
                break
        for packed in adj[u]:
            v = packed >> 40
            nd = d + (packed & mask)
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 15) | v)
    return dist


def heap_search_many(adj, dist, s, targets):
    """Dijkstra from s reusing dist; reset only the nodes it touched.

    Used when there are many sources, where allocating a fresh distance
    list per source would cost more than the searches themselves.
    """
    pending = set(targets)
    touched = [s]
    dist[s] = 0
    heap = [s]
    push = heappush
    pop = heappop
    mask = MASK
    inf = INF
    while heap and pending:
        key = pop(heap)
        u = key & 32767
        d = key >> 15
        if d != dist[u]:
            continue
        if u in pending:
            pending.discard(u)
            if not pending:
                break
        for packed in adj[u]:
            v = packed >> 40
            nd = d + (packed & mask)
            if nd < dist[v]:
                if dist[v] == inf:
                    touched.append(v)
                dist[v] = nd
                push(heap, (nd << 15) | v)
    return touched


def dial_search(adj, n, s, targets, maxw):
    """Dial's bucket Dijkstra for small integer weights.

    Queued distances always lie within [current, current + maxw], so
    maxw + 1 circular buckets suffice.
    """
    dist = [INF] * n
    dist[s] = 0
    flag = bytearray(n)
    left = 0
    for t in targets:
        if not flag[t]:
            flag[t] = 1
            left += 1
    width = maxw + 1
    buckets = [[] for _ in range(width)]
    buckets[0].append(s)
    queued = 1
    cur = 0
    mask = MASK
    while queued and left:
        bucket = buckets[cur % width]
        if not bucket:
            cur += 1
            continue
        u = bucket.pop()
        queued -= 1
        if dist[u] != cur:
            continue
        if flag[u]:
            flag[u] = 0
            left -= 1
            if not left:
                break
        for packed in adj[u]:
            v = packed >> 40
            nd = cur + (packed & mask)
            if nd < dist[v]:
                dist[v] = nd
                buckets[nd % width].append(v)
                queued += 1
    return dist


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    edge_end = 3 + 3 * m

    if m == 0:
        # No edges: only a query from a node to itself reaches.
        return "\n".join(
            "0" if s == t else "-1"
            for s, t in zip(nums[3::2], nums[4::2])
        ) + "\n"

    # Adjacency: adj[u] holds packed edges (v << 40) | w. Weights are at
    # most 10**12 < 2**40, so one integer carries both fields.
    adj = [[] for _ in range(n)]
    for u, v, w in zip(
        nums[3:edge_end:3], nums[4:edge_end:3], nums[5:edge_end:3]
    ):
        adj[u].append((v << 40) | w)
    maxw = max(nums[5:edge_end:3])

    if q > 20000:
        # Many queries: deduplicate pairs first, so repeated queries
        # cost one search target and one number-to-text conversion.
        by_source = {}
        for idx, (s, t) in enumerate(
            zip(nums[edge_end::2], nums[edge_end + 1::2])
        ):
            group = by_source.get(s)
            if group is None:
                by_source[s] = {t: [idx]}
            else:
                idxs = group.get(t)
                if idxs is None:
                    group[t] = [idx]
                else:
                    idxs.append(idx)
        answers = ["-1"] * q
        for s, group in by_source.items():
            if maxw <= 64:
                dist = dial_search(adj, n, s, group, maxw)
            else:
                dist = heap_search(adj, n, s, group)
            for t, idxs in group.items():
                d = dist[t]
                if d != INF:
                    text = str(d)
                    for j in idxs:
                        answers[j] = text
        return "\n".join(answers) + "\n"

    # Group query indices by source.
    by_source = {}
    for idx, (s, t) in enumerate(
        zip(nums[edge_end::2], nums[edge_end + 1::2])
    ):
        group = by_source.get(s)
        if group is None:
            by_source[s] = [(t, idx)]
        else:
            group.append((t, idx))

    answers = [-1] * q
    if maxw <= 64:
        for s, group in by_source.items():
            dist = dial_search(
                adj, n, s, [t for t, _ in group], maxw
            )
            for t, j in group:
                d = dist[t]
                if d != INF:
                    answers[j] = d
    elif len(by_source) > 16:
        dist = [INF] * n
        for s, group in by_source.items():
            touched = heap_search_many(
                adj, dist, s, [t for t, _ in group]
            )
            for t, j in group:
                d = dist[t]
                if d != INF:
                    answers[j] = d
            for v in touched:
                dist[v] = INF
    else:
        for s, group in by_source.items():
            dist = heap_search(adj, n, s, [t for t, _ in group])
            for t, j in group:
                d = dist[t]
                if d != INF:
                    answers[j] = d

    return "\n".join(map(str, answers)) + "\n"


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
