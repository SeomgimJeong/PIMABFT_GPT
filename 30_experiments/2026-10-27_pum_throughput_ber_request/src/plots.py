"""Standalone CSV-backed reliability figures; no native PIM throughput."""
import csv
from collections import defaultdict
from pathlib import Path
import math


def create(root,reweighted,permanent,timing):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    root=Path(root);folder=root/"figures";folder.mkdir(exist_ok=True)
    byprofile=defaultdict(list)
    for row in reweighted:byprofile[row["profile_id"]].append(row)
    # Each profile has a fixed fixture seed and fixed N. Avoid pooling inputs,
    # panels, different code strengths or missing tails into a reliability rate.
    for profile,rows in byprofile.items():
        rows=sorted(rows,key=lambda r:r["p"])
        x=[r["p"] for r in rows];positive=[v for v in x if v>0]
        fig,axes=plt.subplots(1,2,figsize=(10,3.5),layout="constrained")
        for metric,label,style in (("exact_accepted","Exact accepted","-"),("due","DUE","--"),("wrong_accepted","SDC",":")):
            y=[r.get(metric+"_estimate_known_mass",float("nan")) for r in rows]
            axes[0].plot(x,y,style,label=label)
            axes[0].fill_between(x,[r.get(metric+"_CI_low",0) for r in rows],
                [r.get(metric+"_CI_high",1) for r in rows],alpha=.12)
        for metric,label,style in (("conditional_data_correction","Conditional correction","-"),("masking_given_injection","Masking given injection","--")):
            axes[1].plot(x,[r.get(metric) if r.get(metric) is not None else float("nan") for r in rows],style,label=label)
        for ax in axes:
            if positive:ax.set_xscale("symlog",linthresh=min(positive)/2)
            ax.set_xlabel("BER per declared opportunity");ax.set_ylim(-.02,1.02);ax.grid(alpha=.25);ax.legend(fontsize=7)
        axes[0].set_ylabel("Probability / conservative 95% bounds")
        axes[1].set_ylabel("Conditional ratio")
        fig.suptitle(profile,fontsize=8)
        fig.savefig(folder/(profile+".svg"));plt.close(fig)
    prop=root/"propagation.csv"
    if prop.exists():
        heats=defaultdict(lambda:defaultdict(int))
        with prop.open() as stream:
            for row in csv.DictReader(stream):
                if row.get("family")!="fixed_f":continue
                f=row.get("stratum_f") or row.get("f") or row.get("F")
                if f is None or f=="":continue
                try:
                    q=int(row.get("Q_data",0) or 0)+int(row.get("Q_check",0) or 0)
                    heats[row["profile_id"]][int(f),q]+=int(row["count"])
                except (ValueError,TypeError):continue
        for profile,heat in heats.items():
            maxf,maxq=max(k[0] for k in heat),max(k[1] for k in heat)
            if maxf<=1000 and maxq<=1000:
                data=[[heat[f,q] for q in range(maxq+1)] for f in range(maxf+1)]
                fig,ax=plt.subplots(figsize=(6,4),layout="constrained")
                im=ax.imshow([[math.log10(1+v) for v in row] for row in data],aspect="auto",origin="lower")
                ax.set_xlabel("Wrong data + check symbols at checkpoint")
                ax.set_ylabel("Injected F stratum (GEMV)")
                ax.set_title(profile+"\nCheckpoint observations; log10(1 + count)",fontsize=7)
                fig.colorbar(im,ax=ax);fig.savefig(folder/(profile+"_F_to_Q.svg"));plt.close(fig)
    if permanent:
        mappings=defaultdict(lambda:defaultdict(lambda:[0,0,0,0]))
        for item in permanent:
            lane=item.get("lane")
            if lane is None:continue
            for i,key in enumerate(("trials","exact_accepted","due","wrong_accepted")):
                mappings[item.get("mapping","unknown")][int(lane)][i]+=item[key]
        for mapping,rows in mappings.items():
            lanes=sorted(rows);fig,ax=plt.subplots(figsize=(10,3.5),layout="constrained")
            bottom=[0.]*len(lanes)
            for index,label in ((1,"Exact accepted"),(2,"DUE"),(3,"SDC")):
                values=[rows[k][index]/rows[k][0] for k in lanes]
                ax.bar(lanes,values,bottom=bottom,label=label)
                bottom=[a+b for a,b in zip(bottom,values)]
            ax.set_xlabel("Fixed physical lane");ax.set_ylabel("Fraction of enumerated workload/mode cases")
            ax.set_title(mapping+": deterministic catalogue; not device error probability")
            ax.legend();fig.savefig(folder/("hard_lane_"+mapping+".svg"));plt.close(fig)
    if timing:
        selected=[r for r in timing if r.get("latency_proxy_seconds")]
        if selected:
            fig,ax=plt.subplots(figsize=(8,4),layout="constrained")
            for row in selected:
                spec=row["spec"]
                x=row["latency_proxy_seconds"]
                ax.scatter(x,2*spec["M"]*spec["K"]/x/1e9,label=spec.get("arm","?")+str(spec.get("t",spec.get("h",""))))
            ax.set_xscale("log");ax.set_yscale("log")
            ax.set_xlabel("PuD_PROXY latency (seconds)");ax.set_ylabel("Useful work / latency (GOPS)")
            ax.set_title("p0 resource sensitivity; conservative C2M adapter")
            fig.savefig(folder/"p0_throughput_latency.svg");plt.close(fig)
