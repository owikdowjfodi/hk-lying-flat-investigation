"""Build the six exhibition figures from the canonical project data."""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/master_data.json").read_text(encoding="utf-8"))
TOKENS = json.loads((ROOT / "docs/design_tokens.json").read_text(encoding="utf-8"))
LIGHT = TOKENS["colors"]["editorial_light"]
PAPER, INK, MUTED, RULE = (LIGHT[k] for k in ("bg_paper", "ink_primary", "ink_secondary", "border_hairline"))
RED, TEAL, NAVY, OCHRE, SLATE = TOKENS["chart_palette"]
FONTS = TOKENS["typography"]["office_ppt_excel"]
SURVEY = {r["id"]: r for r in DATA["youth_surveys_compendium"]}
PRH = DATA["prh_and_sdu_metrics"]
LABOUR = DATA["wages_and_labour_series"]
OUT = ROOT / "reports/charts"
NAMES = ["chart1_housing_divergence", "chart2_income_cliff", "chart3_prevalence_vs_rejection",
         "chart4_burnout_and_outlook", "chart5_demographics_unemployment", "chart6_prh_policy_paradox"]


def secondary(sid, wording):
    """Read the percentage immediately preceding a specific source phrase."""
    metrics = SURVEY[sid]["secondary_metrics"]
    match = re.search(r"(\d+(?:\.\d+)?)%\s+" + re.escape(wording), metrics, re.IGNORECASE)
    if not match:
        raise ValueError(f"Missing percentage for {sid}: {wording}")
    return float(match.group(1))


def figure(title, footer):
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": [FONTS["body_font"], "DejaVu Sans"],
                         "figure.facecolor": PAPER, "axes.facecolor": PAPER, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                         "axes.spines.bottom": False, "font.size": 12, "savefig.dpi": 300})
    fig = plt.figure(figsize=(12, 5.4))
    fig.text(.025, .975, title, fontsize=20, fontname=FONTS["heading_font"], va="top")
    fig.add_artist(Line2D([.025,.975],[.9,.9],color=RULE,linewidth=.9, transform=fig.transFigure))
    fig.add_artist(Line2D([.025,.975],[.092,.092],color=RULE,linewidth=.9, transform=fig.transFigure))
    fig.text(.025, .053, footer, fontsize=9.2, color=MUTED, va="center")
    return fig


def panel(fig, x, title):
    fig.text(x, .85, title, size=13, weight="bold", va="center")


def axes(fig, bounds, grid="y"):
    ax = fig.add_axes(bounds)
    ax.tick_params(length=0, pad=6, labelsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis=grid, color=RULE, lw=.65)
    return ax


def label(ax, x, y, value, color=INK, offset=(0, 7), ha="center"):
    ax.annotate(value, (x,y), xytext=offset, textcoords="offset points",
                ha=ha, va="bottom" if offset[1] >= 0 else "top",
                color=color, weight="bold", fontsize=11)


def line(ax, xs, ys, color, style="-"):
    ax.plot(xs, ys, style, color=color, linewidth=2.3, marker="o", markersize=5.2,
            markeredgecolor=PAPER, markeredgewidth=.8)


def housing():
    rows = DATA["housing_affordability_series"]
    fig = figure("Home prices fell from their peak as rents recovered",
                 "Sources: Demographia International Housing Affordability and Rating and Valuation Department (RVD). Dashed segments bridge missing index years.")
    panel(fig,.025,"Median home price ÷ median annual household income")
    panel(fig,.525,"RVD private domestic indices")
    a = axes(fig,[.06,.207,.395,.535])
    xs = [r["year"] for r in rows]
    ratios = [r["demographia_multiple"] for r in rows]
    line(a,xs,ratios,TEAL)
    for x,y in zip(xs,ratios): label(a,x,y,f"{y:.1f}", TEAL)
    boundary = float(re.search(r">(\d+\.\d+)x",DATA["headline_kpis"][0]["context"]).group(1))
    a.axhline(boundary,color=RED,ls="--",lw=1.25)
    a.text(xs[0],boundary+.65,f'{boundary:.1f}×  “Impossibly unaffordable”',color=RED,fontsize=11)
    a.set(xlim=(xs[0]-.35,xs[-1]+.35),ylim=(6,26.7),xticks=xs,yticks=[10,15,20,25])
    b = axes(fig,[.55,.207,.41,.535])
    for key,col,name in [("rvd_price_index",NAVY,"Sale price"),("rvd_rental_index",TEAL,"Rent")]:
        obs = [(r["year"],r[key]) for r in rows if r[key] is not None]
        for (x0,y0),(x1,y1) in zip(obs,obs[1:]):
            b.plot([x0,x1],[y0,y1],color=col,lw=2.2,ls="--" if x1-x0>1 else "-")
        b.scatter(*zip(*obs),color=col,s=25,zorder=3)
        x,y=obs[0]
        label(b,x,y,f"{name}  {y:.1f}",col,ha="left")
        x,y=obs[-1]
        label(b,x,y,f"{y:.1f}",col,ha="right")
    b.set(xlim=(xs[0]-.25,xs[-1]+.25),ylim=(145,435),xticks=xs,yticks=[150,200,250,300,350,400])
    return fig


def cliff():
    rows=LABOUR["income_cliff_comparison_2025_2026"]
    cap=rows[0]["monthly_hkd"]
    fig=figure("The one-person public rental housing income ceiling",
               "Sources: Hong Kong Housing Authority, C&SD earnings table 210-06314A, Lingnan University / Oxfam, JIJIS advertised salary midpoint and UGC.")
    a=axes(fig,[.32,.23,.63,.51],grid="x")
    names=["Median earnings · ages 15–24 (2025)","Living costs · ages 18–29 (2023)",
           "Advertised graduate pay · JIJIS midpoint","Median earnings · ages 15+ (2025)",
           "Median earnings · ages 25–34 (2025)","Bachelor’s graduate pay · UGC mean (2024/25)"]
    for i,(r,n) in enumerate(zip(rows[1:],names)):
        v=r["monthly_hkd"]
        a.barh(i,v,color=NAVY if i!=1 else OCHRE,height=.43)
        a.text(v+350,i,f"{v:,}",va="center",fontsize=12,weight="bold")
    a.axvline(cap,color=RED,lw=2.6)
    a.annotate(f"Reverse meritocracy cliff  ·  HK${cap:,}",(cap,1),xycoords=("data","axes fraction"),
               xytext=(0,14),textcoords="offset points",ha="center",color=RED,fontsize=13,weight="bold")
    a.set(yticks=range(len(names)),yticklabels=names,xlim=(0,31000),ylim=(5.7,-.7),xlabel="Hong Kong dollars per month")
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f"{x:,.0f}"))
    return fig


def prevalence():
    fig=figure("What different groups of young people said about lying flat",
               "Sources: SoCO (2022), Hong Kong YWCA (2025), Federation of Public Housing Estates and youth coalitions (2024), HKFYG Youth Value Indicators 2025.")
    entries=[("SoCO · would choose to lie flat",SURVEY["S02"]["key_metric_pct"],TEAL),
             ("YWCA · students identifying as lying flat",SURVEY["S01"]["key_metric_pct"],TEAL),
             ("HKPH · would consider capping pay for housing",SURVEY["S03"]["key_metric_pct"],TEAL),
             ("HKPH · would decline to cut pay for housing",secondary("S03","would NOT"),NAVY),
             ("SoCO · would decline to lie flat",secondary("S02","would NOT"),NAVY),
             ("HKFYG · feel useful",secondary("S07","feel"),OCHRE),
             ("HKFYG · value lifelong learning",secondary("S07","value lifelong"),OCHRE)]
    a=axes(fig,[.345,.22,.60,.575],grid="x")
    pos=[0,1,2,3.45,4.45,5.9,6.9]
    for y,(name,v,col) in zip(pos,entries):
        a.hlines(y,0,v,color=col,lw=2)
        a.scatter(v,y,color=col,s=48)
        a.text(v+2,y,f"{v:.1f}%",va="center",fontsize=12,weight="bold")
    for y in (2.73,5.18): a.axhline(y,color=RULE,lw=.7)
    a.set(yticks=pos,yticklabels=[r[0] for r in entries],ylim=(7.55,-.65),xlim=(0,100),
          xlabel="Share of respondents in each survey (%)")
    return fig


def burnout():
    trend=DATA["hkfyg_outlook_trend"]
    fig=figure("Youth outlook and four measures of working life",
               "Sources: HKFYG Youth Value Indicators 2025, AXA Mind Health (2024), Jobsdb by SEEK Workplace Happiness (2026) and Randstad Workmonitor (2025).")
    panel(fig,.025,"Young people reporting a negative life outlook")
    panel(fig,.515,"What employees reported (%)")
    a=axes(fig,[.06,.22,.37,.53])
    xs=[r["year"] for r in trend]; ys=[r["negative_life_outlook_pct"] for r in trend]
    line(a,xs,ys,TEAL)
    for x,y in zip(xs,ys): label(a,x,y,f"{y:.1f}%",TEAL)
    mob=SURVEY["S07"]["key_metric_pct"]
    a.scatter(xs[-1],mob,marker="D",s=43,color=RED)
    label(a,xs[-1],mob,f"Mobility pessimism  {mob:.1f}%",RED,(-8,-1),"right")
    a.set(xticks=xs,ylim=(0,68),xlim=(xs[0]-.4,xs[-1]+.4),yticks=[0,20,40,60])
    a.yaxis.set_major_formatter(FuncFormatter(lambda x,p:f"{x:.0f}%"))
    b=fig.add_axes([.515,.18,.45,.59]); b.axis("off")
    measures=[("Burnout · AXA employees",SURVEY["S13"]["key_metric_pct"],TEAL),
              ("Burnout · Jobsdb Gen Z and Millennials",SURVEY["S11"]["key_metric_pct"],TEAL),
              ("Quiet quitting · Randstad Millennials",SURVEY["S12"]["key_metric_pct"],NAVY),
              ("Happy at work · Jobsdb employees",secondary("S11","happy at work"),OCHRE)]
    for i,(name,v,c) in enumerate(measures):
        y=.94-i*.245
        b.text(0,y,name,fontsize=11.8,va="top",transform=b.transAxes)
        b.add_patch(Rectangle((0,y-.145),1,.044,facecolor=RULE,transform=b.transAxes))
        b.add_patch(Rectangle((0,y-.145),v/100,.044,facecolor=c,transform=b.transAxes))
        b.text(v/100+.025,y-.123,f"{v:.0f}%",fontsize=12,weight="bold",va="center",transform=b.transAxes)
    return fig


def demography():
    fig=figure("Youth unemployment rose as the city’s fertility rate fell",
               "Sources: Census and Statistics Department (unemployment and total fertility rate) and HKFYG International Youth Values Comparative Study (2025).")
    panel(fig,.025,"Unemployment rate by age (%)")
    panel(fig,.525,"Total fertility rate (children per woman)")
    rows=LABOUR["youth_unemployment_pct"][-3:]
    xs=[r["year"] for r in rows]
    a=axes(fig,[.053,.205,.40,.55])
    for key,name,c,dy in [("age_15_19","15–19",RED,6),("age_20_24","20–24",NAVY,-9),
                          ("age_25_29","25–29",TEAL,3),("overall_15_plus","All 15+",MUTED,-3)]:
        ys=[r[key] for r in rows]
        line(a,xs,ys,c)
        label(a,xs[0],ys[0],f"{ys[0]:.1f}",c,(-5,dy),"right")
        label(a,xs[-1],ys[-1],f"{name}  {ys[-1]:.1f}%",c,(6,dy),"left")
    a.set(xticks=xs,xlim=(xs[0]-.38,xs[-1]+.91),ylim=(0,13.8),yticks=[0,4,8,12])
    b=axes(fig,[.56,.205,.405,.55])
    rows=DATA["demographics_series"]
    xs=[r["year"] for r in rows]; ys=[r["tfr"] for r in rows]
    line(b,xs,ys,NAVY)
    for i,dy in [(0,7),(-2,7),(-1,-9)]:
        label(b,xs[i],ys[i],f"{ys[i]:.2f}",NAVY,(0,dy))
    b.set(xticks=[xs[0],xs[1],xs[3],xs[-1]],xlim=(xs[0]-.5,xs[-1]+.5),ylim=(.55,1.43),yticks=[.6,.8,1,1.2,1.4])
    b.text(.98,.91,f'{SURVEY["S08"]["key_metric_pct"]:.1f}% inclined to marry',color=TEAL,
           transform=b.transAxes,ha="right",fontsize=12,weight="bold")
    return fig


def policy():
    rows=PRH["prh_waiting_time_series"]; rules=PRH["qps_structural_rules"]
    fig=figure("The general housing wait and the separate queue for single adults",
               "Source: Hong Kong Housing Authority. Traditional average waiting time in 2024; subsequent composite figures include Light Public Housing.")
    panel(fig,.025,"General applicants’ reported wait (years)")
    panel(fig,.535,"Non-elderly singles · Quota and Points System")
    a=axes(fig,[.06,.24,.39,.48])
    vals=[r["general_wait_years"] for r in rows]
    a.bar(range(len(rows)),vals,color=[SLATE,TEAL,TEAL,TEAL],width=.52)
    for i,v in enumerate(vals): label(a,i,v,f"{v:.1f}",INK)
    a.set(xticks=range(4),xticklabels=[r["period"].replace("End-","End\n").replace(" 2026","\n2026") for r in rows],
          ylim=(0,6.4),yticks=[0,2,4,6])
    b=fig.add_axes([.535,.17,.432,.59]); b.axis("off")
    for y,val,txt in [(.91,f'{rows[-1]["qps_1p_applications"]:,}',f'pending applications at {rows[-1]["period"]}'),
                      (.59,f'~{rules["annual_quota_cap_units"]:,}',"flats available per year at the quota cap")]:
        b.text(0,y,val,size=26,weight="bold",color=NAVY,va="center",transform=b.transAxes)
        b.text(0,y-.135,txt,size=12,color=MUTED,va="center",transform=b.transAxes)
    b.axhline(.32,color=RULE,lw=1)
    delta=abs(rules["under_30_applications_change_2019_to_2024_pct"])
    b.text(0,.22,f'Under-30 applications fell {delta:.0f}%',size=14,weight="bold",color=TEAL,transform=b.transAxes)
    b.text(0,.055,f'{rules["under_30_applications_2019_20"]:,} in 2019/20  →  {rules["under_30_applications_2023_24"]:,} in 2023/24',
           size=12,transform=b.transAxes)
    return fig


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for name,plot in zip(NAMES,[housing,cliff,prevalence,burnout,demography,policy]):
        fig=plot()
        fig.savefig(OUT/f"{name}.png",dpi=300,metadata={"Title":fig.texts[0].get_text()})
        plt.close(fig)


if __name__ == "__main__":
    main()

