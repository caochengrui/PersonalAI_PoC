#!/usr/bin/env python3
"""Numbers and tables for the paper, taken from the analysis output.

Reads results/exp3/summary.md (written by exp3_analyze.py) and results/exp3/free_summary.md (exp3_free.py) and
writes paper/generated/: numbers.tex, which defines \\res{key} for every number the paper quotes, and the tables
tab_*.tex. No model calls and no new statistics: if the results change, rerun the analysis scripts first.

    python3 -I paper_assets.py
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results" / "exp3"
GEN = ROOT / "paper" / "generated"

DIFF = re.compile(r"([+-]\d+\.\d+) \[([+-]\d+\.\d+), ([+-]\d+\.\d+)\](?:, p = (\d+\.\d+))?")
PROP = re.compile(r"(\d+\.\d+) \[(\d+\.\d+), (\d+\.\d+)\]")
HYP = {"h1": "gain(20) - gain(5)", "h2": "gain(20) = Own-20 - Swap-20", "h3": "Own-20 - G"}


# ---------- reading the markdown summaries ----------

def sections(path):
    out, name = {}, None
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            out[name] = []
        elif name is not None:
            out[name].append(line)
    return out


def section(secs, prefix):
    for name, lines in secs.items():
        if name.startswith(prefix):
            return lines
    sys.exit(f"paper_assets: section '{prefix}' not found")


def rows(lines):
    """Table rows of a section as lists of cells, header row dropped."""
    t = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines
         if l.startswith("|") and not l.startswith("|---")]
    return t[1:]


def row(table, first):
    for r in table:
        if r[0].startswith(first):
            return r
    sys.exit(f"paper_assets: row '{first}' not found")


def line(lines, prefix):
    for l in lines:
        if l.startswith(prefix):
            return l
    sys.exit(f"paper_assets: line '{prefix}' not found")


def diff(text):
    m = DIFF.search(text)
    if not m:
        sys.exit(f"paper_assets: cannot read a difference from '{text}'")
    est, lo, hi = (float(x) for x in m.groups()[:3])
    return {"est": est, "lo": lo, "hi": hi, "p": float(m.group(4)) if m.group(4) else None}


def prop(text):
    m = PROP.search(text)
    if not m:
        sys.exit(f"paper_assets: cannot read a proportion from '{text}'")
    est, lo, hi = (float(x) for x in m.groups())
    return {"est": est, "lo": lo, "hi": hi}


# ---------- formatting ----------

def m(s):
    return f"\\ensuremath{{{s}}}"


def pp(x):
    return f"{x * 100:+.1f}"


def ptxt(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def holds(d):
    return d["p"] is not None and d["lo"] > 0 and d["p"] < 0.05


# ---------- collecting the numbers ----------

def add_diff(V, key, d, comparison=False):
    """comparison=True for virtual - real: two-sided, reported as whether the CI excludes 0."""
    V[f"{key}.est"] = m(f"{d['est']:+.3f}")
    V[f"{key}.ci"] = m(f"[{d['lo']:+.3f}, {d['hi']:+.3f}]")
    V[f"{key}.pp"] = m(pp(d["est"]))
    V[f"{key}.ppabs"] = m(f"{abs(d['est']) * 100:.1f}")  # for prose that states the direction in words
    V[f"{key}.ppci"] = m(f"[{pp(d['lo'])}, {pp(d['hi'])}]")
    if d["p"] is not None:
        V[f"{key}.p"] = m(ptxt(d["p"]))
        V[f"{key}.ppfull"] = m(f"{pp(d['est'])}\\ [{pp(d['lo'])}, {pp(d['hi'])}],\\ {ptxt(d['p'])}")
        if comparison:
            V[f"{key}.differ"] = "yes" if d["lo"] > 0 or d["hi"] < 0 else "no"
        else:
            V[f"{key}.holds"] = "holds" if holds(d) else "does not hold"


def add_prop(V, key, d):
    V[f"{key}.est"] = m(f"{d['est']:.3f}")
    V[f"{key}.ci"] = m(f"[{d['lo']:.3f}, {d['hi']:.3f}]")
    V[f"{key}.pct"] = f"{d['est'] * 100:.1f}\\%"


def collect():
    V, T = {}, {}
    s = sections(RES / "summary.md")
    head = (RES / "summary.md").read_text()
    mh = re.search(r"Main stage: (\d+) people, (\d+) test items; prediction calls planned (\d+), recorded (\d+), "
                   r"valid (\d+)", head)
    if not mh:
        sys.exit("paper_assets: header line of summary.md not found")
    V["n.people"], V["n.items"], _, _, V["n.calls"] = (f"{int(x):,}".replace(",", "{,}") for x in mh.groups())
    meta = json.loads((RES / "meta.json").read_text())
    V["n.eligible"] = str(meta["eligible_people"])
    V["n.pilot"] = str(meta["stages"]["pilot_sim"]["people"])
    V["n.minconv"], V["n.test"], V["n.hist"] = str(meta["min_conv"]), str(meta["n_test"]), str(meta["n_hist"])
    V["model.sim"], V["model.pred"] = meta["sim_model"], meta["pred_model"]

    # pre-registered verdicts
    verd = rows(section(s, "Pre-registered verdicts"))
    for h, name in HYP.items():
        r = row(verd, f"{h.upper()} / V{h[1]}")
        if not r[1].startswith(name.split(" =")[0]):
            sys.exit(f"paper_assets: unexpected quantity in row {h}: {r[1]}")
        real, virt, cmp_ = diff(r[2]), diff(r[4]), diff(r[7])
        for side, d, said in (("real", real, r[3]), ("virtual", virt, r[5])):
            if (said == "holds") != holds(d):
                sys.exit(f"paper_assets: verdict for {h} {side} disagrees with summary.md")
            add_diff(V, f"{h}.{side}", d)
        add_diff(V, f"{h}.diff", cmp_, comparison=True)
        T[h] = (real, virt, cmp_)

    # accuracy curves
    acc = rows(section(s, "Accuracy curves"))
    for cond, k in [("G", "0"), ("Own", "5"), ("Swap", "5"), ("Own", "10"), ("Swap", "10"), ("Own", "20"), ("Swap", "20")]:
        r = next((x for x in acc if x[0] == cond and x[1] == k), None)
        if r is None:
            sys.exit(f"paper_assets: accuracy row {cond}-{k} not found")
        key = "G" if cond == "G" else f"{cond.lower()}{k}"
        for side, cell in (("real", r[2]), ("virtual", r[3])):
            add_prop(V, f"acc.{side}.{key}", prop(cell))
            T[f"acc.{side}.{key}"] = prop(cell)

    # personal gain and gain over G at each k
    per_k = rows(section(s, "Personal gain and gain over G"))
    for k in ("5", "10", "20"):
        r = row(per_k, k)
        for (q, side), cell in zip([("gain", "real"), ("overG", "real"), ("gain", "virtual"), ("overG", "virtual")], r[1:]):
            add_diff(V, f"{q}.k{k}.{side}", diff(cell))
            T[f"{q}.k{k}.{side}"] = diff(cell)

    # sensitivity: pre-generated opening messages only
    sens = rows(section(s, "Sensitivity"))
    for h, name in HYP.items():
        r = row(sens, name.split(" =")[0] if h != "h2" else "gain(20) =")
        for side, cell in (("real", r[1]), ("virtual", r[2]), ("diff", r[3])):
            add_diff(V, f"sens.{h}.{side}", diff(cell), comparison=side == "diff")
        V["sens.items"] = f'{int(re.search(r"[(](\d+) items", r[1]).group(1)):,}'.replace(",", "{,}")

    # F0-F3 (analyses without model calls)
    f = sections(RES / "free_summary.md")
    f0 = rows(section(f, "F0."))
    r = row(f0, "Human retest")
    V["n.twin"] = f"{int(r[1]):,}".replace(",", "{,}")
    add_prop(V, "f0.retest", prop(r[2]))
    T["f0.retest"] = (prop(r[2]), None)
    for key, name in (("f0.agent", "Text Persona (Default Temperature)"), ("f0.agenttwin", "Text Persona"),
                      ("f0.demo", "Demographics Only")):
        r = next(x for x in f0 if x[0] == name)
        add_prop(V, key, prop(r[2]))
        add_prop(V, f"{key}.norm", prop(r[4]))
        T[key] = (prop(r[2]), prop(r[4]))
    add_diff(V, "f0.gap", diff(line(section(f, "F0."), "Demographic baseline gap")))

    f1 = section(f, "F1.")
    for side in ("real", "virtual"):
        r = row(rows(f1), side)
        V[f"f1.{side}.longest"] = m(r[2])
        V[f"f1.{side}.r"], V[f"f1.{side}.sb"] = m(r[3]), m(r[4])
        V[f"f1.{side}.p"] = m(ptxt(float(r[5])))
    add_diff(V, "f1.diff", diff(line(f1, "Virtual r - real r")))

    for r in rows(section(f, "F2.")):
        side = r[0].split()[0]
        V[f"f2.{side}.top"] = re.search(r"position ([A-D])\)", r[0]).group(1)
        for key, cell in zip(("position", "longest", "own", "swap"), r[1:5]):
            add_prop(V, f"f2.{side}.{key}", prop(cell))
        add_diff(V, f"f2.{side}.rule", diff(r[5]))

    f3 = section(f, "F3.")
    for side in ("real", "virtual"):
        r = row(rows(f3), side)
        for letter, cell in zip("ABCD", r[1:5]):
            V[f"f3.{side}.{letter}"] = f"{float(cell) * 100:.0f}\\%"
        V[f"f3.{side}.longest"] = f"{float(r[5]) * 100:.0f}\\%"
        V[f"f3.{side}.sd"] = m(r[6])
    add_prop(V, "f3.agree", prop(line(f3, "Item-level agreement")))
    add_prop(V, "f3.gagree", prop(line(f3, "For comparison")))
    return V, T


# ---------- writing ----------

def provenance():
    def git(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return "unknown"
    dirty = git("status", "--porcelain", "--", "results/exp3")
    sha = {n: hashlib.sha256((RES / n).read_bytes()).hexdigest()[:16] for n in ("summary.md", "free_summary.md")}
    return (f"% Analysis repository at commit {git('rev-parse', '--short', 'HEAD')}"
            f"{' (results/exp3 has uncommitted changes)' if dirty else ''}\n"
            f"% sha256 (first 16): summary.md {sha['summary.md']}, free_summary.md {sha['free_summary.md']}\n")


HEADER = "% Generated by paper_assets.py in the analysis repository. Do not edit: rerun the script.\n"


def numbers_tex(V):
    L = [HEADER + provenance(),
         "\\makeatletter",
         "\\DeclareRobustCommand{\\res}[1]{\\@ifundefined{res@#1}"
         "{\\textbf{??#1??}\\PackageWarning{paper}{Undefined result key #1}}{\\@nameuse{res@#1}}}",
         "\\makeatother", ""]
    for k in V:
        L.append(f"\\expandafter\\def\\csname res@{k}\\endcsname{{{V[k]}}}")
    return "\n".join(L) + "\n"


def ci_pp(d):
    return f"${pp(d['est'])}$ [${pp(d['lo'])}$, ${pp(d['hi'])}$]"


def ci_prop(d):
    return f"{d['est']:.3f} [{d['lo']:.3f}, {d['hi']:.3f}]"


def mark(d):
    return "\\checkmark" if holds(d) else "$\\times$"


def tab_verdicts(T):
    names = {"h1": "$\\mathrm{gain}(20) - \\mathrm{gain}(5)$", "h2": "Own-20 $-$ Swap-20", "h3": "Own-20 $-$ G"}
    L = [HEADER + provenance(), "\\begin{tabular}{@{}llccc@{}}", "\\toprule",
         " & Quantity & Real people & Virtual people & Virtual $-$ real \\\\", "\\midrule"]
    for i, h in enumerate(("h1", "h2", "h3")):
        real, virt, c = T[h]
        L.append(f"{h.upper()}{' (primary)' if h == 'h1' else ''} & {names[h]} & {ci_pp(real)} & {ci_pp(virt)} & {ci_pp(c)} \\\\")
        L.append(f" & & {{\\footnotesize ${ptxt(real['p'])}$ {mark(real)}}} & {{\\footnotesize ${ptxt(virt['p'])}$ {mark(virt)}}}"
                 f" & {{\\footnotesize ${ptxt(c['p'])}$}} \\\\" + ("[3pt]" if i < 2 else ""))
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_accuracy(T):
    names = [("G", "G (no information)")] + [(f"{c.lower()}{k}", f"{c}-{k}") for k in (5, 10, 20) for c in ("Own", "Swap")]
    L = [HEADER + provenance(), "\\begin{tabular}{@{}lcc@{}}", "\\toprule",
         "Condition & Real people & Virtual people \\\\", "\\midrule"]
    for key, label in names:
        L.append(f"{label} & {ci_prop(T[f'acc.real.{key}'])} & {ci_prop(T[f'acc.virtual.{key}'])} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_gain_by_k(T):
    L = [HEADER + provenance(), "\\begin{tabular}{@{}rcccc@{}}", "\\toprule",
         " & \\multicolumn{2}{c}{Real people} & \\multicolumn{2}{c}{Virtual people} \\\\",
         "\\cmidrule(lr){2-3} \\cmidrule(l){4-5}",
         "$k$ & Own $-$ Swap & Own $-$ G & Own $-$ Swap & Own $-$ G \\\\", "\\midrule"]
    for k in ("5", "10", "20"):
        cells = [ci_pp(T[f"{q}.k{k}.{side}"]) for side in ("real", "virtual") for q in ("gain", "overG")]
        L.append(f"{k} & " + " & ".join(cells) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_validation(T):
    rows_ = [("f0.retest", "The person's own earlier answers (retest)"),
             ("f0.agent", "Agent, full survey text, default temperature (used here)"),
             ("f0.agenttwin", "Agent, full survey text, Twin-2K-500 default setting"),
             ("f0.demo", "Agent, demographics only")]
    L = [HEADER + provenance(), "\\begin{tabular}{@{}lcc@{}}", "\\toprule",
         "Answers & Accuracy & Normalized by retest \\\\", "\\midrule"]
    for key, label in rows_:
        a, n = T[key]
        L.append(f"{label} & {ci_prop(a)} & {ci_prop(n) if n else '1'} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def main():
    V, T = collect()
    GEN.mkdir(parents=True, exist_ok=True)
    files = {"numbers.tex": numbers_tex(V), "tab_verdicts.tex": tab_verdicts(T), "tab_accuracy.tex": tab_accuracy(T),
             "tab_gain_by_k.tex": tab_gain_by_k(T), "tab_validation.tex": tab_validation(T)}
    for name, txt in files.items():
        (GEN / name).write_text(txt)
    print(f"wrote {len(V)} numbers and {len(files) - 1} tables to {GEN.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
