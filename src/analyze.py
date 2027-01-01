"""Read event_log.txt and work out who called whom and where the time went.

It uses a call stack, like Algorithm 1 in the lecture. It does not look at the
path numbers, so it is also an independent check of path_profile.txt.
"""
from collections import defaultdict


def read_event_log(filename):
    with open(filename) as f:
        next(f)                                        # header line
        for line in f:
            time, event, function, _ = line.split()
            # whole nanoseconds, so that sums are exact
            yield int(time.replace(".", "")), event, function


def replay(events):
    """Return {path: [frequency, inclusive ns, exclusive ns]}, in call order."""
    stack = []                                         # [path, start, children]
    totals = {}
    for time, event, function in events:
        if event == "Start":
            path = (stack[-1][0] if stack else ()) + (function,)
            stack.append([path, time, 0])
            totals.setdefault(path, [0, 0, 0])
        else:
            path, start, children = stack.pop()
            if path[-1] != function:
                raise ValueError(f"log is broken: {function} ended inside {path}")
            inclusive = time - start
            total = totals[path]
            total[0] += 1
            total[1] += inclusive
            total[2] += inclusive - children
            if stack:
                stack[-1][2] += inclusive
    if stack:
        raise ValueError("log is broken: some functions never ended")
    return totals


def read_path_profile(filename):
    """Same shape as replay(), but read from path_profile.txt."""
    totals = {}
    with open(filename) as f:
        next(f)
        for line in f:
            _, count, inclusive, exclusive, path = line.rstrip("\n").split(None, 4)
            totals[tuple(path.split(" calls "))] = [
                int(count), int(inclusive.replace(".", "")),
                int(exclusive.replace(".", ""))]
    return totals


def per_function(totals):
    result = defaultdict(lambda: [0, 0, 0])
    for path, numbers in totals.items():
        for i in range(3):
            result[path[-1]][i] += numbers[i]
    return dict(result)


def per_call(totals):
    """Return {(caller, callee): frequency}."""
    result = defaultdict(int)
    for path, (count, _, _) in totals.items():
        if len(path) > 1:
            result[path[-2], path[-1]] += count
    return dict(result)


def draw_tree(totals):
    """The calling context tree as text."""
    lines = []

    def draw(path, prefix, branch, next_prefix):
        count, inclusive, _ = totals[path]
        lines.append((f"{prefix}{branch}{path[-1]}", count, inclusive))
        children = [p for p in totals if p[:-1] == path]
        for i, child in enumerate(children):
            last = i == len(children) - 1
            draw(child, next_prefix, "`-- " if last else "|-- ",
                 next_prefix + ("    " if last else "|   "))

    draw(("main",), "", "", "")
    width = max(len(text) for text, _, _ in lines) + 2
    return [f"{text:<{width}} x{count:<9} {ns / 1e9:.6f} s"
            for text, count, ns in lines]


def hot_path(totals):
    """Start at main and keep going into the call that took the most time."""
    path = ("main",)
    while True:
        children = [p for p in totals if p[:-1] == path]
        if not children:
            return path
        path = max(children, key=lambda p: totals[p][1])


def make_report(event_log, path_profile):
    totals = replay(read_event_log(event_log))
    from_program = {p: n for p, n in read_path_profile(path_profile).items()
                    if n[0] > 0}
    if totals != from_program:
        raise ValueError("event_log.txt and path_profile.txt do not agree")

    whole = totals[("main",)][1] or 1
    out = ["1. WHO CALLED WHOM", f"{'caller':<20} {'callee':<20} frequency"]
    for (caller, callee), count in per_call(totals).items():
        out.append(f"{caller:<20} {callee:<20} {count}")

    out += ["", "2. TIME PER FUNCTION (slowest first)",
            f"{'function':<20} {'calls':<10} {'inclusive(s)':<14} "
            f"{'exclusive(s)':<14} exclusive %"]
    by_time = sorted(per_function(totals).items(), key=lambda x: -x[1][2])
    for name, (count, inclusive, exclusive) in by_time:
        out.append(f"{name:<20} {count:<10} {inclusive / 1e9:<14.6f} "
                   f"{exclusive / 1e9:<14.6f} {100 * exclusive / whole:.1f}")

    out += ["", "3. CALL TREE (frequency and inclusive time)"] + draw_tree(totals)

    hot = hot_path(totals)
    slowest, (_, _, slowest_ns) = by_time[0]
    out += ["", "4. RESULT",
            f"Hot path:         {' -> '.join(hot)}",
            f"Slowest function: {slowest}"
            f"  ({100 * slowest_ns / whole:.1f}% of the time is inside it)"]
    if len(totals) > 1:
        busy = max((p for p in totals if len(p) > 1), key=lambda p: totals[p][0])
        out.append(f"Most used path:   {' -> '.join(busy)}"
                   f"  (frequency {totals[busy][0]})")
    out += [
            "Check: the event log and the path profile agree."]
    return "\n".join(out) + "\n"
