"""Read a plain C/C++ file and write a copy with the profiling code added.

1. find every function and which functions it calls (the call graph)
2. give every path from main its own number r
3. add one PROF_FUNCTION line to the top of every function
"""
import re

MAX_PATHS = 100000
NOT_FUNCTIONS = {"if", "for", "while", "switch", "return", "sizeof", "catch",
                 "defined", "__attribute__", "alignas", "decltype"}
HIDE = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\''
                  r'|^[ \t]*#(?:\\\n|[^\n])*', re.S | re.M)
TOKEN = re.compile(r'[A-Za-z_]\w*|->|::|\S')


class InstrumentError(Exception):
    pass


def hide_text(source):
    """Blank out comments, strings and # lines, keeping every position."""
    return HIDE.sub(lambda m: re.sub(r'[^\n]', ' ', m.group()), source)


def find_close(tokens, i, opening, closing):
    """Index of the bracket that closes the one at tokens[i]."""
    depth = 0
    for j in range(i, len(tokens)):
        if tokens[j].group() == opening:
            depth += 1
        elif tokens[j].group() == closing:
            depth -= 1
            if depth == 0:
                return j
    raise InstrumentError(f"no matching '{closing}' found")


def find_functions(source):
    """Return {name: (position just after '{', tokens of the body)}."""
    tokens = list(TOKEN.finditer(hide_text(source)))
    functions = {}
    i = 0
    while i < len(tokens):
        word = tokens[i].group()
        if word == "{":                       # struct, array values, class...
            i = find_close(tokens, i, "{", "}") + 1
            continue
        is_name = re.match(r'[A-Za-z_]', word) and word not in NOT_FUNCTIONS
        if is_name and i + 1 < len(tokens) and tokens[i + 1].group() == "(":
            close = find_close(tokens, i + 1, "(", ")")
            if close + 1 < len(tokens) and tokens[close + 1].group() == "{":
                end = find_close(tokens, close + 1, "{", "}")
                if word in functions:
                    raise InstrumentError(f"{word} is defined twice "
                                          "(overloading is not supported)")
                body = [t.group() for t in tokens[close + 2:end]]
                functions[word] = (tokens[close + 1].end(), body)
                i = end + 1
                continue
            i = close + 1
            continue
        i += 1
    return functions


def build_call_graph(functions):
    """Return {caller: [callees in the order they appear]}."""
    graph = {}
    for name, (_, body) in functions.items():
        callees = []
        padded = [""] + body + [""]
        for before, word, after in zip(padded, padded[1:], padded[2:]):
            if word not in functions or before in (".", "->"):
                continue
            is_call = after == "("
            # a function given to another one, like qsort(..., compare)
            is_passed = (word != name and before in ("(", ",", "&")
                         and after in (",", ")"))
            if (is_call or is_passed) and word not in callees:
                callees.append(word)
        graph[name] = callees
    return graph


def number_paths(graph):
    """Give every path that starts at main a different number.

    size(f) is the number of paths that start at f: the path that stops at f
    plus all the paths through each function it calls. A call to the next callee
    must jump over all the numbers used by the callees before it.

    Returns (paths, inc): paths[r] is the list of functions on path r, and
    inc[caller, callee] is what that call adds to r.
    """
    size, inc, open_functions = {}, {}, []

    def count(f):
        if f in open_functions:
            loop = open_functions[open_functions.index(f):] + [f]
            raise InstrumentError("recursion is not supported: "
                                  + " calls ".join(loop))
        if f not in size:
            open_functions.append(f)
            total = 1
            for g in graph[f]:
                inc[f, g] = total
                total += count(g)
            size[f] = total
            open_functions.pop()
        return size[f]

    if count("main") > MAX_PATHS:
        raise InstrumentError(f"too many paths ({size['main']})")

    paths = []

    def walk(f, so_far):
        path = so_far + [f]
        paths.append(path)                    # its index here is exactly r
        for g in graph[f]:
            walk(g, path)

    walk("main", [])
    return paths, inc


def make_tables(names, paths, inc):
    """The C tables that prof.h needs."""
    lines = ["/* ---- added by instrument.py ---- */",
             f"#define PROF_NFUNC {len(names)}",
             f"#define PROF_NPATH {len(paths)}",
             "#define PROF_MAIN F_main",
             "enum { " + ", ".join("F_" + n for n in names) + " };",
             "static const char *prof_func_name[] = {"
             + ", ".join(f'"{n}"' for n in names) + "};",
             "static const char *prof_path_name[] = {"]
    lines += [f'    "{" calls ".join(p)}",   /* r = {r} */'
              for r, p in enumerate(paths)]
    lines += ["};",
              "/* prof_inc[caller][callee] = what the call adds to r */",
              "static const int prof_inc[PROF_NFUNC][PROF_NFUNC] = {"]
    lines += ["    {" + ", ".join(f"{inc.get((a, b), 0):3}" for b in names)
              + f"}},   /* {a} */" for a in names]
    lines += ["};", '#include "prof.h"', "/* ---- end of added part ---- */", ""]
    return "\n".join(lines)


def instrument(source):
    """Return (instrumented source, call graph, paths, inc)."""
    functions = find_functions(source)
    if "main" not in functions:
        raise InstrumentError("no main function found")
    graph = build_call_graph(functions)
    paths, inc = number_paths(graph)

    result = source
    # go backwards so the earlier positions stay correct
    for name, (pos, _) in sorted(functions.items(), key=lambda x: -x[1][0]):
        result = f"{result[:pos]}\n    PROF_FUNCTION(F_{name});{result[pos:]}"
    return make_tables(list(functions), paths, inc) + result, graph, paths, inc
