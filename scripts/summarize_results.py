import json, sys, glob, os, numpy as np
from scipy import stats
for R in sys.argv[1:]:
    if os.path.exists(f"{R}/temporal.json"):
        T = json.load(open(f"{R}/temporal.json")); print(f"===== {R}  n={T['n']} test_dist={T['class_dist']['test']}")
        for n in ["majority","nominal-unbal-raw","nominal-unbal-cal","nominal-bal-raw","nominal-bal-cal","ordinal-unbal-raw","ordinal-unbal-cal","ordinal-bal-raw","ordinal-bal-cal","ridge-bal-cal"]:
            c = T["methods"][n]["ci"]; f=c["macro_f1"]; q=c["qwk"]; m=c["mae"]
            print(f"T {n:18s} F1 {f['estimate']:.3f} [{f['ci95'][0]:.3f},{f['ci95'][1]:.3f}] QWK {q['estimate']:.3f} [{q['ci95'][0]:.3f},{q['ci95'][1]:.3f}] MAE {m['estimate']:.3f} acc {c['accuracy']['estimate']:.3f} mcc {T['methods'][n]['mcc']:.3f}")
        for k, v in T["paired"].items():
            print("P " + k + "  " + "  ".join(f"{q}:{v[q]['diff']:+.4f}[{v[q]['ci95'][0]:+.3f},{v[q]['ci95'][1]:+.3f}]p={v[q]['p']:.3f}" for q in ["macro_f1","qwk","mae"]))
        F = [json.load(open(f)) for f in sorted(glob.glob(f"{R}/lopo/*.json"))]
        for A, B in [("ordinal-unbal-cal","nominal-unbal-raw"),("nominal-unbal-cal","nominal-unbal-raw"),("ordinal-unbal-cal","nominal-unbal-cal"),("ordinal-bal-cal","nominal-bal-cal"),("ordinal-unbal-raw","nominal-unbal-raw")]:
            out=[]
            for q in ["macro_f1","qwk","mae"]:
                a=np.array([f["methods"][A][q] for f in F]); b=np.array([f["methods"][B][q] for f in F])
                w=(a<b) if q=="mae" else (a>b); p=stats.wilcoxon(a,b).pvalue if not np.allclose(a,b) else 1
                out.append(f"{q}:{a.mean()-b.mean():+.3f} win{w.sum()}/{len(a)} p={p:.3f}")
            print(f"L {A} vs {B}: " + "  ".join(out))
        print("L folds: " + "; ".join(f"{f['project']}(n={f['n_test']}) oUc={f['methods']['ordinal-unbal-cal']['macro_f1']:.3f} nUr={f['methods']['nominal-unbal-raw']['macro_f1']:.3f} nUc={f['methods']['nominal-unbal-cal']['macro_f1']:.3f}" for f in F))
        for f in sorted(glob.glob(f"{R}/rolling/*.json")):
            r=json.load(open(f)); m=r["methods"]
            print(f"R {r['train_frac']} {r['test_start'][:7]}..{r['test_end'][:7]} " + " ".join(f"{n}={m[n]['macro_f1']:.3f}/{m[n]['qwk']:.3f}" for n in ["nominal-unbal-raw","nominal-unbal-cal","ordinal-unbal-cal","nominal-bal-cal","ordinal-bal-cal"]))
        try:
            MT=json.load(open(f"{R}/mlp/temporal.json"))
            for n,v in MT["methods"].items():
                c=v["ci"]; pp=MT["paired"][f"ordinal-unbal-cal vs {n}"]["macro_f1"]
                print(f"M {n} F1 {c['macro_f1']['estimate']:.3f} [{c['macro_f1']['ci95'][0]:.3f},{c['macro_f1']['ci95'][1]:.3f}] QWK {c['qwk']['estimate']:.3f} MAE {c['mae']['estimate']:.3f}; oUc-minus-this {pp['diff']:+.4f} p={pp['p']:.3f}")
            mf=[json.load(open(f)) for f in sorted(glob.glob(f"{R}/mlp/lopo_*.json"))]; byp={f["project"]:f for f in F}
            a=np.array([byp[m["project"]]["methods"]["ordinal-unbal-cal"]["macro_f1"] for m in mf])
            for n in ["mlp-raw","mlp-cal"]:
                b=np.array([m["methods"][n]["macro_f1"] for m in mf]); print(f"M LOPO {n} mean {b.mean():.3f} vs oUc {a.mean():.3f} oUc wins {(a>b).sum()}/{len(a)} p={stats.wilcoxon(a,b).pvalue:.3f}")
        except FileNotFoundError: print("M none")
    else: print("=====", R, "(split inflation only)")
    try:
        S=json.load(open(f"{R}/split_inflation.json")); s=S["summary"]
        print(f"S rows dup {S['rows_with_duplicates']} dedup {S['rows_deduplicated']}")
        for n in ["majority","nominal-unbal-raw","nominal-unbal-cal","ordinal-unbal-cal","nominal-bal-cal"]:
            print(f"S {n:18s} " + "  ".join(f"{p}: F1 {s[p][n]['macro_f1']['mean']:.3f}[{s[p][n]['macro_f1']['min']:.3f},{s[p][n]['macro_f1']['max']:.3f}] acc {s[p][n]['accuracy']['mean']:.3f}" for p in s))
        for r in S["runs"]:
            if r["protocol"]=="random_dup":
                print(f"S seed{r['seed']} seen_share {r['test_share_seen_in_train']:.3f} " + (f"seen oUc F1 {r['seen_subset']['ordinal-unbal-cal']['macro_f1']:.3f} " if r['seen_subset'] else "") + f"unseen oUc F1 {r['unseen_subset']['ordinal-unbal-cal']['macro_f1']:.3f}")
    except FileNotFoundError: print("S none")
