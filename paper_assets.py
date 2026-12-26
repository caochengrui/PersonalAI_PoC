#!/usr/bin/env python3
"""Numbers and tables for the paper, taken from the analysis output.

Reads results/exp3/summary.md (written by exp3_analyze.py), results/exp3/free_summary.md (exp3_free.py), the run
reports results/exp3/run_report_*.md (exp3_run.py) and the settings in results/exp3/meta.json; the exploratory analyses
in results/exp3/posthoc_summary.md (exp3_posthoc.py); and, for the follow-up experiment, summary.md, posthoc_summary.md,
run_report_*.md and meta.json in results/exp4/ (exp4_analyze.py, exp4_posthoc.py, exp4_run.py). It writes
paper/generated/: numbers.tex, which defines \\res{key} for every number the paper quotes, the tables tab_*.tex and
the figure fig_accuracy.tex (pgfplots code; main.tex loads pgfplots). No model calls and no new statistics: if the
results change, rerun the analysis scripts first.

    python3 -I paper_assets.py
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results" / "exp3"
RES4 = ROOT / "results" / "exp4"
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
    """Percentage points with a sign, for the tables."""
    return f"{x * 100:+.1f}"


def num(x, digits=1):
    """The same without a plus sign, for the text."""
    t = f"{x:.{digits}f}"
    return t[1:] if float(t) == 0 and t[0] == "-" else t


def ptxt(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def holds(d):
    return d["p"] is not None and d["lo"] > 0 and d["p"] < 0.05


# ---------- collecting the numbers ----------

def add_diff(V, key, d, comparison=False):
    """comparison=True for virtual - real: two-sided, reported as whether the CI excludes 0."""
    est, lo, hi = (num(d[x] * 100) for x in ("est", "lo", "hi"))
    V[f"{key}.est"] = m(num(d["est"], 3))
    V[f"{key}.ci"] = m(f"[{num(d['lo'], 3)}, {num(d['hi'], 3)}]")
    V[f"{key}.pp"] = m(est)
    V[f"{key}.ppabs"] = m(f"{abs(d['est']) * 100:.1f}")  # for prose that states the direction in words
    V[f"{key}.ppci"] = m(f"[{lo}, {hi}]")
    if d["p"] is not None:
        V[f"{key}.p"] = m(ptxt(d["p"]))
        V[f"{key}.ppfull"] = f"{m(est)} points {m(f'[{lo}, {hi}]')}, {m(ptxt(d['p']))}"
        if comparison:
            V[f"{key}.differ"] = "yes" if d["lo"] > 0 or d["hi"] < 0 else "no"
        else:
            V[f"{key}.holds"] = "holds" if holds(d) else "does not hold"


def add_prop(V, key, d):
    V[f"{key}.est"] = m(f"{d['est']:.3f}")
    V[f"{key}.ci"] = m(f"[{d['lo']:.3f}, {d['hi']:.3f}]")
    V[f"{key}.pct"] = f"{d['est'] * 100:.1f}\\%"
    V[f"{key}.pctci"] = m(f"[{d['lo'] * 100:.1f}, {d['hi'] * 100:.1f}]")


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
    # k = 20 is the same quantity as H2 and H3: use the interval of the main test, not a second bootstrap of it
    for q, h in (("gain", "h2"), ("overG", "h3")):
        for i, side in enumerate(("real", "virtual")):
            add_diff(V, f"{q}.k20.{side}", T[h][i])
            T[f"{q}.k20.{side}"] = T[h][i]

    # sensitivity: pre-generated opening messages only
    sens = rows(section(s, "Sensitivity"))
    for h, name in HYP.items():
        r = row(sens, name.split(" =")[0] if h != "h2" else "gain(20) =")
        for side, cell in (("real", r[1]), ("virtual", r[2]), ("diff", r[3])):
            add_diff(V, f"sens.{h}.{side}", diff(cell), comparison=side == "diff")
            T[f"sens.{h}.{side}"] = diff(cell)
        V["sens.items"] = intc(re.search(r"[(](\d+) items", r[1]).group(1))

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
        V[f"f1.{side}.longest"] = f"{float(r[2]) * 100:.1f}\\%"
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
            V[f"f3.{side}.{letter}"] = m(f"{float(cell) * 100:.1f}")
        V[f"f3.{side}.longest"] = m(f"{float(r[5]) * 100:.1f}")
        V[f"f3.{side}.sd"] = m(f"{float(r[6]) * 100:.1f}")
    add_prop(V, "f3.agree", prop(line(f3, "Item-level agreement")))
    add_prop(V, "f3.gagree", prop(line(f3, "For comparison")))
    mc = re.search(r"Columns used: (\d+) of (\d+)", "\n".join(section(f, "F0.")))
    if not mc:
        sys.exit("paper_assets: F0 column count not found")
    V["f0.columns"] = mc.group(1)

    settings(V, meta)
    runs(V, T)
    posthoc(V, T)
    followup(V, T)
    V["repo.commit"] = git("rev-parse", "--short=7", "HEAD")
    return V, T


def posthoc(V, T):
    """Exploratory analyses of the main experiment, from results/exp3/posthoc_summary.md (keys ph.*)."""
    s = sections(RES / "posthoc_summary.md")
    sides = ("real", "virtual")
    p1 = rows(section(s, "P1."))
    for side in sides:
        acc_, split = (r for r in p1 if r[0] == side)  # first table: the rule; second table: the model by letter
        V[f"ph.letter.{side}.own"], V[f"ph.letter.{side}.donor"] = m(acc_[1]), m(acc_[2])
        for key, cell in (("letter", acc_[3]), ("same", split[1]), ("different", split[2])):
            T[f"ph.{key}.{side}"] = diff(cell)
            add_diff(V, f"ph.{key}.{side}", diff(cell))
    p3 = rows(section(s, "P3."))
    for side, name in (("real", "real"), ("virtual", "virtual"), ("diff", "virtual - real")):
        r = next(x for x in p3 if x[0] == name)
        for key, cell in (("pre", r[1]), ("written", r[2])):
            T[f"ph.{key}.{side}"] = diff(cell)
            add_diff(V, f"ph.{key}.{side}", diff(cell), comparison=side == "diff")
            V[f"ph.{key}.items"] = intc(re.search(r"[(](\d+) items", cell).group(1))
    for side, name in (("real", "real"), ("virtual", "virtual"), ("diff", "virtual - real")):
        add_diff(V, f"ph.gap.{side}", diff(line(section(s, "P3."), f"- {name}: ")))
    # pre-generated items are the pre-specified sensitivity analysis: use its interval, not a second bootstrap of it
    for side in ("real", "virtual", "diff"):
        T[f"ph.pre.{side}"] = T[f"sens.h2.{side}"]
        add_diff(V, f"ph.pre.{side}", T[f"sens.h2.{side}"], comparison=side == "diff")
    p2 = section(s, "P2.")
    r = row(rows(p2), "Median of the other")
    T["f0.median"] = (prop(r[1]), prop(r[2]))
    add_prop(V, "ph.median", T["f0.median"][0])
    add_prop(V, "ph.median.norm", T["f0.median"][1])
    add_prop(V, "ph.agentpaired.norm", prop(row(rows(p2), "Agent, full survey text")[4]))
    V["ph.w4.low"], V["ph.w4.high"] = re.search(r"has (\d+) [^)]*[)] or (\d+) ", line(p2, "- Of the")).groups()
    add_diff(V, "ph.agentmedian", diff(line(p2, "- Agent (full survey text) - median of others, all")))
    p4 = section(s, "P4.")
    for key, name in (("d.used.real", "real: two halves"), ("d.used.virtual", "virtual: two halves"),
                      ("d.pre", "real, all conversations: two halves of the pre-generated"),
                      ("d.written", "real, all conversations: two halves of the items the person wrote"),
                      ("d.across", "real, all conversations: pre-generated vs written")):
        add_diff(V, f"ph.{key}", diff(row(rows(p4), name)[1]))
    for key, name in (("pre", "pre-generated"), ("written", "person-written")):
        x = next(re.search(rf"on ([\d.]+)% of the [\d,]+ {name} items", l) for l in p4 if name + " items used" in l)
        V[f"ph.dshort.{key}"] = f"{float(x.group(1)):.1f}\\%"
    V["ph.d.across.n"] = re.search(r"[(]n = (\d+)[)]", row(rows(p4), "real, all conversations: pre-generated vs written")[1]).group(1)
    p5 = rows(section(s, "P5."))
    for side in sides:
        r = row(p5, side)
        V[f"ph.call.{side}.same"], V[f"ph.call.{side}.other"] = m(r[1]), m(r[2])
        add_diff(V, f"ph.call.{side}", diff(r[3]))
    p6 = section(s, "P6.")
    add_prop(V, "ph.agree", prop(line(p6, "- Virtual person and paired real person")))
    a, b = re.search(r": (\d+) of (\d+)", line(p6, "- Pairs matched")).groups()
    V["n.matched"], V["n.fallback"] = a, str(int(b) - int(a))
    V["n.repeated"] = re.search(r": (\d+) of", line(p6, "- Eligible people with an exactly")).group(1)
    for k, real, virtual in rows(section(s, "P7.")):
        add_diff(V, f"ph.swapG.k{k}.real", diff(real))
        add_diff(V, f"ph.swapG.k{k}.virtual", diff(virtual))
    for r in rows(section(s, "P8.")):
        for letter, cell in zip("ABCD", r[1:]):
            V[f"f3.{r[0]}.{letter}.sd"] = m(f"{float(cell) * 100:.1f}")


RUN4 = re.compile(r"calls planned (\d+), recorded (\d+), valid (\d+) \(([\d.]+)%\)\n- people (\d+); estimated cost of this stage "
                  r"\$([\d.]+) .*?\n- input tokens ([\d,]+), of which reported cached ([\d,]+)")


def followup(V, T):
    """The follow-up experiment with shuffled reply order, from results/exp4/ (keys s1-s4, fu.*, run4.*, set4.*)."""
    s = sections(RES4 / "summary.md")
    hyp = rows(section(s, "Hypotheses"))
    for h in ("s1", "s2", "s3", "s4"):
        r = row(hyp, h.upper())
        d = diff(r[2])
        if (r[3] == "holds") != holds(d):
            sys.exit(f"paper_assets: verdict for {h} disagrees with exp4 summary.md")
        add_diff(V, h, d)
        T[h] = d
    for r in rows(section(s, "Accuracy")):
        key = f"fu.acc.{r[0].split()[0].lower()}"
        T[key] = (prop(r[1]), prop(r[2]) if PROP.search(r[2]) else None)
        add_prop(V, key, T[key][0])
    for h, r in zip(("s1", "s2", "s3"), rows(section(s, "By item type"))):
        for key, cell in (("pre", r[1]), ("written", r[2])):
            add_diff(V, f"{h}.{key}", diff(cell))
            T[f"{h}.{key}"] = diff(cell)
    checks = section(s, "Checks")
    add_diff(V, "fu.letter", diff(line(checks, "- Shuffling")))
    drift = line(checks, "- Model change")
    add_diff(V, "fu.drift", diff(drift), comparison=True)
    V["fu.drift.agree"] = re.search(r"same letter predicted on ([\d.]+)%", drift).group(1) + "\\%"

    q = sections(RES4 / "posthoc_summary.md")
    q1 = rows(section(q, "Q1."))
    for key, name in (("all", "All replies"), ("default", "Correct because the default"), ("other", "Correct because another"),
                      ("binary", "Right about default")):
        r = row(q1, name)
        add_diff(V, f"fu.q1.{key}.swap", diff(r[1]))
        add_diff(V, f"fu.q1.{key}.g", diff(r[2]))
    text = line(section(q, "Q1."), "Share of these items")
    V["fu.q1.chosen"] = f"{float(re.search(r'chosen by the person: ([0-9.]+);', text).group(1)) * 100:.1f}\\%"
    for c in ("G", "Own", "Swap"):
        V[f"fu.q1.pred.{c.lower()}"] = f"{float(re.search(rf'{c} ([0-9]+[.][0-9]+)', text).group(1)) * 100:.1f}\\%"
    add_diff(V, "fu.q1.binary.swapG", diff(line(section(q, "Q1."), "Right about default or not, Swap - G")))
    q3 = section(q, "Q3.")
    add_diff(V, "fu.gap", diff(line(q3, "- Pre-generated minus")))
    nodup = line(q3, "- Without test items")
    add_diff(V, "fu.nodup", diff(nodup))
    V["fu.dup.items"] = str(int(V["n.items"].replace("{,}", "")) - int(re.search(r"[(](\d+) items", nodup).group(1)))
    q2 = section(q, "Q2.")
    add_diff(V, "fu.swapG", diff(line(q2, "- Swap - G")))
    add_diff(V, "fu.typicalG", diff(line(q2, "- Typical - G")))

    meta = json.loads((RES4 / "meta.json").read_text())
    V["set4.seed"], V["set4.cap"], V["set4.sha.plan"] = str(meta["seed"]), f"\\${meta['cap_usd']:.0f}", meta["exp4_plan_sha256"]
    for stage in ("pilot", "main"):
        g = RUN4.search((RES4 / f"run_report_{stage}.md").read_text())
        if not g:
            sys.exit(f"paper_assets: cannot read results/exp4/run_report_{stage}.md")
        planned, _, valid, pct, people, cost, tokin, cached = g.groups()
        tin, tc = (int(x.replace(",", "")) for x in (tokin, cached))
        V[f"run4.{stage}.calls"] = intc(planned)
        T["runs"].append((f"follow-up {stage}", "pred", int(people), int(planned), int(valid), float(pct), tin,
                          100 * tc / tin, float(cost)))
    V["run4.total.cost"] = f"\\${sum(r[8] for r in T['runs'][-2:]):.2f}"


def intc(x):
    return f"{int(str(x).replace(',', '')):,}".replace(",", "{,}")


def settings(V, meta):
    """Fixed settings of the plan, as recorded in meta.json (not results, but quoted in the paper)."""
    V["set.seed"] = str(meta["seed"])
    V["set.ks"] = ", ".join(str(k) for k in meta["ks"])
    V["set.cut.hist"], V["set.cut.test"] = str(meta["cut_hist_words"]), str(meta["cut_test_words"])
    V["set.effort"] = meta["effort"]
    V["set.cap"] = f"\\${meta['cap_usd']:.0f}"
    V["set.sha.plan"] = meta["sha256"]["exp3_plan.md"]
    for model, key in ((meta["sim_model"], "sim"), (meta["pred_model"], "pred")):
        pin, pout = meta["cap_prices_per_token"][model]
        V[f"set.price.{key}.in"], V[f"set.price.{key}.out"] = f"\\${pin * 1e6:.2f}", f"\\${pout * 1e6:.2f}"


RUN_LINES = {
    "calls": re.compile(r"calls planned (\d+), recorded (\d+), valid (\d+) \(([\d.]+)%\)"),
    "cost": re.compile(r"people (\d+); estimated cost of this phase \$([\d.]+) \(cap prices\)"),
    "tokens": re.compile(r"input tokens ([\d,]+), of which reported cached [\d,]+ \(([\d.]+)%\); "
                         r"output tokens ([\d,]+); mean input tokens per call (\d+)"),
    "total": re.compile(r"estimated spend across all exp3 stages \$([\d.]+) \(cap \$([\d.]+)\)"),
}


def runs(V, T):
    """Calls, validity, tokens and estimated cost of each stage, from results/exp3/run_report_*.md."""
    T["runs"] = []
    for stage in ("pilot", "main"):
        for phase in ("sim", "pred"):
            txt = (RES / f"run_report_{stage}_{phase}.md").read_text()
            got = {}
            for name, rx in RUN_LINES.items():
                mm = rx.search(txt)
                if not mm:
                    sys.exit(f"paper_assets: '{name}' line not found in run_report_{stage}_{phase}.md")
                got[name] = mm.groups()
            planned, _, valid, pct = got["calls"]
            people, cost = got["cost"]
            tokin, cached, tokout, mean = got["tokens"]
            key = f"run.{stage}.{phase}"
            V[f"{key}.people"], V[f"{key}.calls"], V[f"{key}.valid"] = intc(people), intc(planned), intc(valid)
            V[f"{key}.validpct"] = f"{float(pct):.1f}\\%"
            V[f"{key}.cost"] = f"\\${float(cost):.2f}"
            V[f"{key}.tokin"], V[f"{key}.tokout"], V[f"{key}.meantok"] = intc(tokin), intc(tokout), intc(mean)
            V[f"{key}.cachedpct"] = f"{float(cached):.1f}\\%"
            T["runs"].append((stage, phase, int(people), int(planned), int(valid), float(pct), int(tokin.replace(",", "")),
                              float(cached), float(cost)))
            if stage == "main" and phase == "pred":
                V["run.total.cost"] = f"\\${float(got['total'][0]):.2f}"
    V["run.total.calls"] = intc(sum(r[3] for r in T["runs"]))


# ---------- writing ----------

def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def provenance():
    dirty = git("status", "--porcelain", "--", "results", "paper_assets.py")
    files = [d / n for d, names in ((RES, ("summary.md", "free_summary.md", "posthoc_summary.md")),
                                    (RES4, ("summary.md", "posthoc_summary.md"))) for n in names]
    sha = ", ".join(f"{p.parent.name}/{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}" for p in files)
    return (f"% Analysis repository at commit {git('rev-parse', '--short', 'HEAD')}"
            f"{' (results or paper_assets.py have uncommitted changes)' if dirty else ''}\n"
            f"% sha256 (first 16): {sha}\n")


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
    """A proportion in percent."""
    return f"{d['est'] * 100:.1f} [{d['lo'] * 100:.1f}, {d['hi'] * 100:.1f}]"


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
             ("f0.demo", "Agent, demographics only"),
             ("f0.median", "Median of the other participants (exploratory)")]
    L = [HEADER + provenance(), "\\begin{tabular}{@{}lcc@{}}", "\\toprule",
         "Answers & Accuracy & Normalized by retest \\\\", "\\midrule"]
    for key, label in rows_:
        a, n = T[key]
        L.append(f"{label} & {ci_prop(a)} & {ci_prop(n) if n else '100'} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_shuffled(T):
    names = {"s1": ("S1 (primary)", "Own $-$ Swap"), "s2": ("S2", "Own $-$ G"), "s3": ("S3", "Own $-$ Typical")}
    L = [HEADER + provenance(), "\\begin{tabular}{@{}llccc@{}}", "\\toprule",
         " & Quantity & All items & Pre-generated & Annotator-written \\\\", "\\midrule"]
    for h, (label, q) in names.items():
        L.append(f"{label} & {q} & {ci_pp(T[h])} & {ci_pp(T[h + '.pre'])} & {ci_pp(T[h + '.written'])} \\\\")
        L.append(f" & & {{\\footnotesize ${ptxt(T[h]['p'])}$ {mark(T[h])}}} & {{\\footnotesize ${ptxt(T[h + '.pre']['p'])}$}} & "
                 f"{{\\footnotesize ${ptxt(T[h + '.written']['p'])}$}} \\\\[3pt]")
    L.append(f"S4 & Gain, original $-$ shuffled & {ci_pp(T['s4'])} & -- & -- \\\\")
    L.append(f" & & {{\\footnotesize ${ptxt(T['s4']['p'])}$ {mark(T['s4'])}}} & & \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_shuffled_accuracy(T):
    L = [HEADER + provenance(), "\\begin{tabular}{@{}lcc@{}}", "\\toprule",
         "Condition & Shuffled order (follow-up) & Original order (main experiment) \\\\", "\\midrule"]
    for key, label in (("g", "G (no information)"), ("own", "Own-20"), ("swap", "Swap-20"), ("typical", "Typical-20")):
        a, b = T[f"fu.acc.{key}"]
        if b:  # the interval printed for the same condition in the main experiment, not a second bootstrap of it
            b = T["acc.real." + {"g": "G"}.get(key, key + "20")]
        L.append(f"{label} & {ci_prop(a)} & {ci_prop(b) if b else '--'} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_exploratory(T):
    L = [HEADER + provenance(), "\\begin{tabular}{@{}lcc@{}}", "\\toprule",
         "Own $-$ Swap with a history of 20 choices & Real people & Virtual people \\\\", "\\midrule"]
    for group in ([("letter", "Letter rule (no language model)")],
                  [("same", "Model, donor has the same most frequent letter"), ("different", "Model, donor has a different most frequent letter")],
                  [("pre", "Model, pre-generated opening message"), ("written", "Model, annotator-written opening message")]):
        L += [f"{label} & {ci_pp(T[f'ph.{k}.real'])} & {ci_pp(T[f'ph.{k}.virtual'])} \\\\" for k, label in group]
        L[-1] += "[3pt]"
    L[-1] = L[-1].removesuffix("[3pt]")
    L += ["\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def tab_runs(T):
    names = {"sim": "Virtual choices", "pred": "Prediction"}
    L = [HEADER + provenance(), "\\begin{tabular}{@{}llrrrrr@{}}", "\\toprule",
         "Stage & Phase & People & Calls & Valid & Input tokens (cached) & Cost \\\\", "\\midrule"]
    for stage, phase, people, calls, valid, pct, tokin, cached, cost in T["runs"]:
        if stage == "follow-up pilot":
            L.append("\\midrule")
        L.append(f"{stage.capitalize()} & {names[phase]} & {people:,} & {calls:,} & {pct:.1f}\\% & "
                 f"{tokin:,} ({cached:.1f}\\%) & \\${cost:.2f} \\\\".replace(",", "{,}"))
    total = sum(r[3] for r in T["runs"])
    L += ["\\midrule", f"Total & & & {total:,} & & & \\${sum(r[8] for r in T['runs']):.2f} \\\\".replace(",", "{,}"),
          "\\bottomrule", "\\end{tabular}"]
    return "\n".join(L) + "\n"


def fig_accuracy(T):
    """Accuracy against history size, Own and Swap, with the uninformed model G as a reference band (pgfplots)."""
    dodge = 0.35

    def coords(side, cond, shift):
        pts = []
        for k in (5, 10, 20):
            d = T[f"acc.{side}.{cond.lower()}{k}"]
            est, lo, hi = (100 * d[x] for x in ("est", "lo", "hi"))
            pts.append(f"({k + shift:.2f},{est:.1f}) += (0,{hi - est:.1f}) -= (0,{est - lo:.1f})")
        return " ".join(pts)

    L = [HEADER + provenance(),
         "% Own and Swap are dodged by +/-" f"{dodge} on the k axis so that their intervals do not overlap.",
         "\\begin{tikzpicture}",
         "\\definecolor{accown}{HTML}{257DE0}",
         "\\definecolor{accswap}{HTML}{F47230}",
         "\\definecolor{accref}{HTML}{666666}",
         "\\begin{groupplot}[",
         "  group style={group size=2 by 1, horizontal sep=0.9cm, y descriptions at=edge left},",
         "  width=0.5\\linewidth, height=6.2cm,",
         "  xmin=2, xmax=23, xtick={5,10,20}, xlabel={History size ($k$)},",
         "  ymin=38, ymax=62, ytick={40,45,50,55,60}, ylabel={Accuracy (\\%)},",
         "  axis x line*=bottom, axis y line*=left, axis line style={accref}, tick style={accref}, tick align=outside,",
         "  ymajorgrids, grid style={black!10, line width=0.4pt},",
         "  title style={font=\\small}, label style={font=\\small}, tick label style={font=\\footnotesize},",
         "  error bars/error bar style={line width=0.6pt}, error bars/error mark options={rotate=90, mark size=1.5pt},",
         "]"]
    for i, (side, title) in enumerate((("real", "Real people"), ("virtual", "Virtual people"))):
        g = T[f"acc.{side}.G"]
        opts = f"title={{{title}}}"
        if i == 0:
            opts += (", legend style={at={(0.03,0.97)}, anchor=north west, draw=none, fill=white, fill opacity=0.9,"
                     " text opacity=1, font=\\footnotesize, cells={anchor=west}, row sep=1pt}")
        L += [f"\\nextgroupplot[{opts}]",
              f"\\fill[accref, opacity=0.10] (axis cs:2,{100 * g['lo']:.1f}) rectangle (axis cs:23,{100 * g['hi']:.1f});",
              f"\\addplot[accref, dashed, line width=0.9pt, dash pattern=on 4pt off 3pt, domain=2:23, samples=2] {{{100 * g['est']:.1f}}};",
              f"\\addplot[accown, line width=1.1pt, mark=*, mark size=2.2pt, mark options={{solid, fill=accown, draw=white, line width=0.4pt}},",
              f"  error bars/.cd, y dir=both, y explicit] coordinates {{{coords(side, 'Own', -dodge)}}};",
              f"\\addplot[accswap, line width=1.1pt, mark=square*, mark size=2.0pt, mark options={{solid, fill=accswap, draw=white, line width=0.4pt}},",
              f"  error bars/.cd, y dir=both, y explicit] coordinates {{{coords(side, 'Swap', dodge)}}};"]
        if i == 0:
            L += ["\\legend{G (no information), Own (own history), Swap (another person's history)}"]
    L += ["\\end{groupplot}", "\\end{tikzpicture}"]
    return "\n".join(L) + "\n"


def main():
    V, T = collect()
    GEN.mkdir(parents=True, exist_ok=True)
    files = {"numbers.tex": numbers_tex(V), "tab_verdicts.tex": tab_verdicts(T), "tab_accuracy.tex": tab_accuracy(T),
             "tab_gain_by_k.tex": tab_gain_by_k(T), "tab_validation.tex": tab_validation(T),
             "tab_runs.tex": tab_runs(T), "tab_exploratory.tex": tab_exploratory(T), "tab_shuffled.tex": tab_shuffled(T),
             "tab_shuffled_accuracy.tex": tab_shuffled_accuracy(T), "fig_accuracy.tex": fig_accuracy(T)}
    for name, txt in files.items():
        (GEN / name).write_text(txt)
    print(f"wrote {len(V)} numbers, {len(files) - 2} tables and 1 figure to {GEN.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
