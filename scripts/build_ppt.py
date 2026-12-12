"""Assemble the research exhibition. Run generate_charts.py first."""
import json
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

from generate_charts import NAMES, secondary

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "data/master_data.json").read_text(encoding="utf-8"))
T = json.loads((ROOT / "docs/design_tokens.json").read_text(encoding="utf-8"))
C = T["colors"]
PAPER, INK, SECOND, HAIR = (C["editorial_light"][k] for k in
                            ["bg_paper", "ink_primary", "ink_secondary", "border_hairline"])
DARK, WHITE, GREY = (C["documentary_dark"][k] for k in ["bg_canvas", "ink_primary", "ink_secondary"])
RED, TEAL, NAVY, GOLD, SLATE = T["chart_palette"]
F = T["typography"]["office_ppt_excel"]
SERIF, BODY, MONO = (F[k] for k in ["heading_font", "body_font", "data_font"])
S = {x["id"]:x for x in D["youth_surveys_compendium"]}
K = {x["id"]:x for x in D["headline_kpis"]}
P = D["prh_and_sdu_metrics"]
L = D["wages_and_labour_series"]
W,H=13.333,7.5
M=.65
ASSETS=ROOT/"reports/assets"
DECK=Presentation()
DECK.slide_width,DECK.slide_height=Inches(W),Inches(H)
DECK.core_properties.title=D["meta"]["project_title"]
DECK.core_properties.subject=D["meta"]["subtitle"]
DECK.core_properties.author="Hong Kong Lying Flat research project"


def rgb(s):
    return RGBColor.from_string(s.lstrip("#"))


def box(sl,x,y,w,h,fill,opacity=1):
    shape=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,*[Inches(n) for n in (x,y,w,h)])
    shape.fill.solid()
    shape.fill.fore_color.rgb=rgb(fill)
    shape.line.fill.background()
    shape.shadow.inherit=False
    if opacity<1:
        alpha=OxmlElement("a:alpha")
        alpha.set("val",str(round(opacity*100000)))
        shape._element.spPr.solidFill[0].append(alpha)
    return shape


def text(sl,x,y,w,h,content,size,font=BODY,color=INK,bold=False,align=None,link=None):
    shape=sl.shapes.add_textbox(*[Inches(n) for n in (x,y,w,h)])
    tf=shape.text_frame
    tf.margin_top=tf.margin_bottom=tf.margin_left=tf.margin_right=0
    tf.word_wrap=True
    tf.auto_size=MSO_AUTO_SIZE.NONE
    tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i,line in enumerate(str(content).split("\n")):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.space_before=p.space_after=Pt(0)
        p.alignment=align or PP_ALIGN.LEFT
        r=p.add_run()
        r.text=line
        r.font.name=font
        r.font.size=Pt(size)
        r.font.bold=bold
        r.font.color.rgb=rgb(color)
    if link:
        shape.click_action.hyperlink.address=link
    return shape


def image_cover(sl,name,x,y,w,h,description):
    path=ASSETS/name
    with Image.open(path) as im:
        ratio=im.width/im.height
    pic=sl.shapes.add_picture(str(path),*[Inches(n) for n in (x,y,w,h)])
    target=w/h
    if target<ratio:
        pic.crop_left=pic.crop_right=(1-target/ratio)/2
    else:
        pic.crop_top=pic.crop_bottom=(1-ratio/target)/2
    pic._element.nvPicPr.cNvPr.set("descr",description)
    return pic


def chart(sl,index,x,y,w):
    path=ROOT/"reports/charts"/(NAMES[index-1]+".png")
    pic=sl.shapes.add_picture(str(path),Inches(x),Inches(y),width=Inches(w))
    pic._element.nvPicPr.cNvPr.set("descr",NAMES[index-1].split("_",1)[1].replace("_"," "))
    return pic


def new(dark=False):
    sl=DECK.slides.add_slide(DECK.slide_layouts[6])
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb=rgb(DARK if dark else PAPER)
    return sl


def header(sl,section,title):
    text(sl,M,.56,12,.25,section.upper(),11,MONO,TEAL,True)
    text(sl,M,.91,12.05,.56,title,30,SERIF)
    box(sl,M,1.61,W-2*M,.014,HAIR)


def footer(sl,source,dark=False):
    col=GREY if dark else SECOND
    box(sl,M,6.64,W-2*M,.012,GREY if dark else HAIR)
    text(sl,M,6.72,11.15,.20,source,9.5,BODY,col)
    text(sl,11.9,6.69,.78,.25,f"{len(DECK.slides):02d} / 18",10,MONO,col,align=PP_ALIGN.RIGHT)


def note(sl,cues,sources):
    body=sl.notes_slide.notes_text_frame
    body.clear()
    first=True
    for head,items in [("Notes",cues),("Sources",sources)]:
        if not first:
            body.add_paragraph()
            body.add_paragraph()
        p=body.paragraphs[0] if first else body.add_paragraph()
        p.text=head
        p.runs[0].font.bold=True
        first=False
        for item in items:
            p=body.add_paragraph()
            p.text=item
            b=OxmlElement("a:buChar")
            b.set("char","•")
            p._p.get_or_add_pPr().append(b)


def cite(*ids):
    return [f'{i} · {S[i]["organization"]}. {S[i]["title"]}. {S[i]["url"]}' for i in ids]


def stat(sl,x,y,w,value,label,detail="",color=TEAL):
    box(sl,x,y,w,.023,HAIR)
    text(sl,x,y+.19,w,.62,value,36,MONO,color,True)
    text(sl,x,y+.88,w,.42,label,18,BODY,INK,True)
    if detail:
        text(sl,x,y+1.35,w,.52,detail,14,BODY,SECOND)


def chart_slide(section,title,index,caption,source,cues,sources):
    sl=new()
    header(sl,section,title)
    chart(sl,index,(W-9.83)/2,1.72,9.83)
    text(sl,M,6.19,12.0,.32,caption,14,BODY,TEAL,True)
    footer(sl,source)
    note(sl,cues,sources)
    return sl


def native_table(sl,x,y,width,height,widths,headers,rows,font_size=16,emphasize=False):
    tbl=sl.shapes.add_table(len(rows)+1,len(headers),*[Inches(v) for v in (x,y,width,height)]).table
    for i,v in enumerate(widths):
        tbl.columns[i].width=Inches(v)
    tbl.rows[0].height=Inches(.48)
    for j,row in enumerate([headers]+rows):
        if j:
            tbl.rows[j].height=Inches((height-.48)/len(rows))
        for i,t in enumerate(row):
            c=tbl.cell(j,i)
            c.fill.solid()
            c.fill.fore_color.rgb=rgb(NAVY if not j else (C["editorial_light"]["bg_muted"] if j%2 else PAPER))
            c.margin_top,c.margin_bottom=Inches(.025),Inches(.025)
            c.margin_left,c.margin_right=Inches(.12),Inches(.11)
            c.vertical_anchor=MSO_ANCHOR.MIDDLE
            c.text=t
            p=c.text_frame.paragraphs[0]
            r=p.runs[0]
            r.font.name=BODY
            r.font.size=Pt(font_size if j else 12)
            r.font.bold=(i==0 or not j)
            r.font.color.rgb=rgb(WHITE if not j else TEAL if emphasize and j==1 else INK)
    return tbl


def opening():
    sl=new(True)
    image_cover(sl,"hero_skyline_dusk.jpg",0,0,W,H,"An editorial view of Victoria Harbour at dusk.")
    box(sl,0,0,W,H,DARK,.72)
    text(sl,M,.7,11,.36,"HONG KONG   /   RESEARCH EXHIBITION",13,MONO,WHITE,True)
    title,sub=D["meta"]["project_title"].split(": ",1)
    text(sl,M,1.69,11.9,1.01,title,47,SERIF,WHITE)
    text(sl,M,2.89,10.2,1.12,sub,29,SERIF,WHITE)
    box(sl,M,4.36,1.15,.035,GOLD)
    subtitle=D["meta"]["subtitle"].rsplit(" (",1)[0]
    text(sl,M,4.64,11.7,.44,subtitle,20,BODY,WHITE)
    text(sl,M,5.54,11,.41,"SURVEYS  /  OFFICIAL STATISTICS  /  SCHOLARSHIP     •     "+D["meta"]["data_window"].replace("-","–"),13,MONO,WHITE)
    footer(sl,"Research exhibition  ·  Hong Kong  |  Victoria Harbour editorial image",True)
    note(sl,["Ask the audience to imagine a first pay rise that could end eligibility for public rental housing. The presentation begins with that household decision and then turns to what young people actually report.",
             "Introduce tangping as a contested term. A student can identify with it, a worker can set limits on overtime, and someone can decline a promotion for housing reasons. Those examples call for different questions."],
         ["Project research brief, executive thesis and research questions. Demographia, Hong Kong Housing Authority and the youth survey compendium.","Cover image: supplied Victoria Harbour editorial illustration."])


def abstract():
    sl=new()
    header(sl,"Executive abstract","Why a pay rise can complicate a young worker’s plans")
    text(sl,M,1.91,11.5,1.28,"The income ceiling for public housing gives young workers a reason to think twice about higher pay. In youth surveys, a minority say they would choose or consider lying flat.",26,SERIF)
    text(sl,M,3.32,11.75,.57,"Many respondents still value work and learning, even when they doubt their chances of moving up.",18,BODY,SECOND)
    keys=["kpi_housing_multiple","kpi_mobility_pessimism","kpi_prh_income_cap","kpi_tfr"]
    labels=["Home price / income","Mobility pessimism","Monthly PRH ceiling","Total fertility rate"]
    details=["Median price ÷ annual median income","Youth aged 15–39","One-person applicants","Children per woman"]
    for i,(key,lab,detail) in enumerate(zip(keys,labels,details)):
        k=K[key]
        val=[f'{k["value"]}×',f'{k["value"]}%',f'HK${k["value"]:,}',f'{k["value"]:.2f}'][i]
        stat(sl,M+3.06*i,4.36,2.84,val,lab,detail,[TEAL,NAVY,RED,TEAL][i])
    footer(sl,"Demographia 2026 edition  ·  HKFYG Youth Value Indicators 2025  ·  HKHA 2026/27  ·  C&SD 2025")
    note(sl,["Read the four figures as separate lenses on housing, expectations, eligibility and family formation. They describe different people and time periods.",
             "The pessimism indicator asks about social mobility. A person who feels useful can still see few prospects for advancement. Later slides show how the surveys capture both positions."],
         [K[k]["source"]+" · "+K[k]["period"] for k in keys])


def research():
    sl=new()
    header(sl,"Research design","Five questions guide the exhibition")
    qs=["Who identifies with lying flat, and how do responses vary across groups?",
        "How do housing costs, pay and working hours shape people’s choices?",
        "How do Hong Kong residents describe withdrawal, endurance and adaptation?",
        "Which pressures does Hong Kong share with other societies?",
        "Which young people do housing and employment policies reach?"]
    for i,(r,q) in enumerate(zip(D["research_questions"],qs)):
        y=1.92+i*.81
        text(sl,M,y,.69,.52,r["id"],15,MONO,TEAL,True)
        text(sl,1.45,y,7.62,.52,q,17)
        box(sl,M,y+.66,8.24,.012,HAIR)
    box(sl,9.22,1.86,3.45,4.49,NAVY)
    text(sl,9.46,2.08,2.94,.37,"Triangulation",21,SERIF,WHITE)
    box(sl,9.48,2.86,.018,2.28,GREY)
    layers=[(f'{len(S)} surveys',"Responses from students, young adults and workers."),
            ("Official series","C&SD, Housing Authority and RVD records."),
            (f'{len(D["academic_citations"])} references',"Research papers and Legislative Council briefs.")]
    for i,(title,body) in enumerate(layers):
        y=2.7+i*1.13
        node=sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.43), Inches(y+.10), Inches(.12), Inches(.12))
        node.fill.solid()
        node.fill.fore_color.rgb=rgb(GOLD)
        node.line.fill.background()
        text(sl,9.68,y,2.75,.33,title,16,MONO,WHITE,True)
        text(sl,9.68,y+.36,2.77,.55,body,14,BODY,WHITE)
    footer(sl,"Project research questions  ·  Youth survey compendium  ·  Official statistics  ·  Academic and policy references")
    note(sl,["Use the research questions as an itinerary. Return to RQ1 when survey percentages appear and to RQ5 when the general housing queue is compared with the singles queue.",
             "The three evidence streams answer different questions. Official series track the housing market and employment, while surveys capture intentions and scholarship helps interpret mechanisms."],
         [r["id"]+" · "+r["question"] for r in D["research_questions"]])


def structural_divider():
    sl=new(True)
    image_cover(sl,"housing_compression.jpg",7.3,0,W-7.3,H,"Editorial image of compact Hong Kong housing.")
    box(sl,7.3,0,W-7.3,H,DARK,.24)
    text(sl,M,.76,5.95,.4,"ACT I   /   HOUSING",14,MONO,WHITE)
    box(sl,M,1.6,.92,.045,GOLD)
    text(sl,M,2.03,6.45,2.26,"The Structural Equation:\nHousing, Rents &\nthe Income Cliff",36,SERIF,WHITE)
    text(sl,M,4.78,6,.99,"What does a higher wage buy when it also changes housing eligibility?",22,BODY,GREY)
    box(sl,0,6.53,W,H-6.53,DARK,.85)
    footer(sl,"Demographia  ·  Rating and Valuation Department  ·  Hong Kong Housing Authority",True)
    note(sl,["Begin with the decision facing a single applicant. A change in earnings can be small in the private housing market and still be decisive for public housing eligibility.",
             "Separate the price of buying, the recurring cost of renting and the eligibility rules. Each can move independently."],
         ["Demographia housing affordability series; RVD private domestic price and rental indices; HKHA one-person PRH income and asset limits.","Supplied housing-compression editorial image."])


def housing_slides():
    h=D["housing_affordability_series"][-1]
    years=re.search(r"for (\d+) consecutive",K["kpi_housing_multiple"]["context"]).group(1)
    chart_slide("Act I   /   Private housing","Buying became less expensive while renting became dearer",1,
        f'Hong Kong ranked least affordable for {years} consecutive years. The 2025 rent index reached {h["rvd_rental_index"]:.1f}, above its 2019 peak.',
        "Demographia International Housing Affordability, 2026 edition  ·  RVD private domestic indices",
        ["Define the median multiple as the median home price divided by annual median household income. The threshold in the left panel comes from Demographia’s affordability categories.",
         "The right panel uses two indices. Trace the rent series back to the first point and the sale-price series back to its own starting point. Dashed sections bridge years without observations in the project data."],
        ["Demographia International Housing Affordability 2026, Hong Kong market and historical series.","RVD private domestic sale-price and rental index series, 2019–2025."])
    limits=P["prh_income_asset_limits_1p"]
    progress="   →   ".join(f'{r["financial_year"]}  HK${r["monthly_income_limit_hkd"]:,}' for r in limits)
    chart_slide("Act I   /   Public rental housing","The “reverse meritocracy” income cliff",2,
        f'{progress}     |     Latest net asset limit  HK${limits[-1]["net_asset_limit_hkd"]:,}',
        "HKHA one-person PRH eligibility limits  ·  C&SD, Lingnan University / Oxfam, JIJIS and UGC",
        ["Read the vertical line as an application eligibility threshold. The chart compares earnings and expenditure benchmarks with that rule. Applicants also face a separate net asset test.",
         "The spending estimate comes from lower-paid working youth surveyed in 2023. JIJIS gives a midpoint for advertised graduate pay, while UGC reports a mean for bachelor’s graduates. These measure different things."],
        ["HKHA, limits for one-person applicants in 2024/25, 2025/26 and 2026/27.","C&SD table 210-06314A; JIJIS advertised graduate salary midpoint; UGC bachelor’s graduate mean."]+cite("S06"))
    space=P["subdivided_units"]
    sl=new()
    header(sl,"Act I   /   Subdivided units","How much space does a household have?")
    sdu=space["median_floor_area_sqm"]; overall=space["overall_hk_median_floor_area_sqm"]
    sqft=overall/(.3048**2)
    # Squares encode area, so side lengths follow the square root of floor area.
    side=2.48
    small=side*(sdu/overall)**.5
    for x,length,v,name,col in [(1.02,side,sqft,"Hong Kong median",NAVY),(4.12,small,space["median_floor_area_sqft"],"Subdivided unit",TEAL)]:
        box(sl,x,4.61-length,length,length,col)
        text(sl,x,4.9,2.67,.45,f"{v:.1f} sq ft",23,MONO,col,True)
        text(sl,x,5.43,2.7,.39,name,18)
    box(sl,7.08,1.99,.016,4.17,HAIR)
    for i,(val,desc) in enumerate([(f'~{space["official_estimate_units"]:,} units',"Housing about "+f'{space["estimated_residents"]:,} residents.'),
                                   (f'{space["rent_to_income_ratio_1p_sdu_pct"]:.1f}% of income',"Rent burden for one-person subdivided households."),
                                   (f'{space["bhu_minimum_area_sqm"]:.0f} square metres',"Minimum floor area under the Basic Housing Units regime.")]):
        y=2.03+i*1.38
        text(sl,7.49,y,5.05,.50,val,25,MONO,TEAL,True)
        text(sl,7.49,y+.52,5.02,.52,desc,16,BODY,SECOND)
    footer(sl,"C&SD and Housing Bureau  ·  Median floor areas and subdivided-unit estimates  ·  Basic Housing Units regime")
    note(sl,[f"The squares are drawn to the same area scale. The overall median of {overall:.0f} square metres converts to {sqft:.1f} square feet. The smaller square represents the {sdu:.0f}-square-metre median for subdivided units.",
             "Distinguish a legal minimum from the observed median. The Basic Housing Units regime also addresses ventilation, fire safety, toilets and utility meters."],
         ["C&SD, 2021 Census and official subdivided-unit estimates; project SDU metrics.","Housing Bureau, Basic Housing Units regime (Cap. 658)."])


def empirical_divider():
    sl=new(True)
    text(sl,M,.78,11,.35,"ACT II   /   EMPIRICAL PREVALENCE",14,MONO,WHITE)
    box(sl,M,1.60,1,.045,GOLD)
    text(sl,M,2.02,12,1.65,"Who Is Actually\nLying Flat?",50,SERIF,WHITE)
    text(sl,M,4.44,11.75,.80,"A student describing a school year and a worker considering a pay cut can use the same words to mean different things.",22,BODY,GREY)
    footer(sl,"SoCO grassroots youth survey  ·  Hong Kong YWCA secondary students study  ·  HKPH youth housing expectations survey",True)
    note(sl,["Invite the audience to say what they think counts as lying flat before showing any rates. Then distinguish identity from an intention to turn down higher pay.",
             "Each of the following comparisons retains the target population and the survey wording. The percentages cannot be pooled into a territory-wide estimate."],cite("S01","S02","S03"))


def evidence():
    chart_slide("Act II   /   Prevalence and agency",f'Across two surveys, {secondary("S03","would NOT"):.1f}% to {secondary("S02","would NOT"):.0f}% declined to lie flat',3,
        f'Endorsement ranged from {S["S02"]["key_metric_pct"]:.0f}% to {S["S03"]["key_metric_pct"]:.1f}%. Lingnan and Oxfam found that some workers “have no conditions to lie flat”.',
        "SoCO 2022  ·  Hong Kong YWCA 2025  ·  HKPH 2024  ·  HKFYG Youth Value Indicators 2025  ·  Lingnan University / Oxfam 2023",
        ["Lingnan and Oxfam found that some lower-paid working youth “have no conditions to lie flat”. Continuing to work can reflect the cost of everyday life as well as ambition.",
         "Notice which questions allow responses beyond yes or no. The HKFYG items address usefulness and lifelong learning. They offer context on agency but give no count of people rejecting lying flat."],cite("S01","S02","S03","S06","S07"))
    sl=new()
    header(sl,"Act II   /   Adolescence","Students distinguish acceptance from participation")
    y=S["S01"]
    nz=secondary("S01","neutral")+secondary("S01","positive attitude")
    h=S["S04"]; b=S["S10"]
    text(sl,M,1.83,11.95,.52,f'YWCA asked {y["sample_n"]:,} secondary students how they used the term “lying flat”.',20,SERIF)
    for i,(val,lab,det) in enumerate([(y["key_metric_pct"],"Identified as lying flat","Share of all students surveyed."),
               (secondary("S01",">1 year"),"For more than a year","Among students who identified as lying flat."),
               (nz,"Neutral or positive","How respondents viewed lying flat.")]):
        stat(sl,M+i*4.1,2.56,3.87,f"{val:.1f}%",lab,det,[TEAL,NAVY,TEAL][i])
    box(sl,M,4.74,12.03,.015,HAIR)
    text(sl,M,4.97,5.72,.37,"Identity formation  /  HKSYU",17,BODY,INK,True)
    text(sl,M,5.43,5.68,.70,f'{h["key_metric_pct"]:.1f}% of secondary students lacked a committed sense of identity.',17,BODY,SECOND)
    text(sl,6.82,4.97,5.83,.37,"Mental well-being  /  BOKSS",17,BODY,INK,True)
    text(sl,6.82,5.43,5.78,.70,f'{b["key_metric_pct"]:.1f}% reported moderate to extremely severe depressive symptoms. {secondary("S10","anxiety"):.1f}% reported anxiety symptoms.',16.5,BODY,SECOND)
    footer(sl,"Hong Kong YWCA 2025  ·  Hong Kong Shue Yan University 2024  ·  Baptist Oi Kwan Social Service 2025")
    note(sl,[f'The acceptance figure combines the {secondary("S01","neutral"):.1f}% neutral and {secondary("S01","positive attitude"):.1f}% positive responses. Duration refers to the students who identified as lying flat.',
             "Introduce the identity panel and symptom survey separately. They concern different student samples, and symptom scores cannot establish a clinical diagnosis or a causal relationship with lying flat."],cite("S01","S04","S10"))
    sl=new()
    header(sl,"Act II   /   Working life","Long hours and burnout shape the working week")
    chart(sl,4,M,2.07,8.42)
    image_cover(sl,"office_burnout_6pm.jpg",9.40,1.92,3.27,2.07,"Editorial photograph of office life near the end of the working day.")
    hours=L["working_hours"]
    text(sl,9.4,4.18,3.26,.60,f'#{hours["kisi_overworked_rank_of_100"]} most overworked',18,MONO,NAVY,True)
    text(sl,9.4,4.92,3.20,1.04,f'Kisi found that {hours["kisi_over_48hrs_pct"]:.1f}% worked more than 48 hours a week. Hong Kong has no universal cap on working hours.',16,BODY,SECOND)
    text(sl,M,6.08,8.52,.39,"The outlook series tracks youth attitudes. Each workforce survey asks a different question.",13.5,BODY,TEAL,True)
    footer(sl,"HKFYG Youth Value Indicators  ·  AXA Mind Health  ·  Jobsdb Workplace Happiness  ·  Randstad Workmonitor  ·  Kisi")
    note(sl,["Point out that mobility pessimism is a separate survey item from negative life outlook. Its marker in the chart is deliberately isolated.",
             "Jobsdb asks about burnout among Gen Z and Millennials. Randstad asks Millennials whether they have quiet quit. The respondents, wording and years differ, so the figures describe related experiences without showing which people reported both."],
         cite("S07","S11","S12","S13")+["Kisi overwork comparison and C&SD working-hours metrics.","Supplied office-life editorial image."])
    s=S["S08"]
    chart_slide("Act II   /   Work and family","Younger jobseekers faced a different labour market",5,
        f'In HKFYG’s six-society comparison, {s["key_metric_pct"]:.1f}% of Hong Kong respondents intended to marry and {secondary("S08","intend to have children"):.1f}% intended to have children.',
        "C&SD unemployment and fertility series  ·  HKFYG International Youth Values Comparative Study 2025",
        ["Follow the two youngest age groups in the left panel. Both unemployment rates rose while the overall rate edged down across the period shown.",
         "The fertility series records an annual population-level measure. HKFYG asked young people about future intentions. The Hong Kong marriage-intention share was the lowest among the six societies surveyed. Neither panel identifies a cause of fertility change."],
         ["C&SD, labour-force unemployment by age and Hong Kong total fertility rate."]+cite("S08"))



def culture():
    sl=new()
    header(sl,"Act III   /   Cultural vocabulary","Hong Kong’s dialects of opting out")
    gloss=D["cultural_glossary"]
    definitions=["Stepping back from competition at work, at home and in spending.",
                 "Capping earnings to retain public housing eligibility.",
                 "A Buddhist-style detachment from pressure to succeed.",
                 "“Let it rot.” Giving up on goals that feel out of reach.",
                 "Competing ever harder for diminishing returns.",
                 "Enduring hardship in the tradition of the Lion Rock Spirit.",
                 "Forgoing a flat, marriage and children. Lau Ngaoi evokes the burden of a mortgage.",
                 "Making a living across multiple jobs or creative roles.",
                 "Planning emigration as a way to start elsewhere.",
                 "Crossing into Shenzhen for cheaper shopping, meals and leisure."]
    for i,(g,gloss_en) in enumerate(zip(gloss,definitions)):
        col,row=divmod(i,5)
        x=M+col*4.77
        y=1.87+row*.90
        name=g["term"] if i!=6 else "Three No’s / Lau Ngaoi"
        text(sl,x,y,4.5,.28,name,16.5,SERIF,TEAL,True)
        text(sl,x,y+.32,4.51,.48,gloss_en,13.5)
        if row<4: box(sl,x,y+.82,4.50,.01,HAIR)
    image_cover(sl,"crossborder_crossroads.jpg",10.14,1.88,2.54,3.91,"A cross-border travel scene used to illustrate Shenzhen weekend trips.")
    text(sl,10.14,5.89,2.54,.46,"Weekend crossings into Shenzhen",12,BODY,SECOND)
    footer(sl,"Hong Kong cultural glossary  ·  Comparative research on cross-border living (Ma, Chan and van Ameijde, 2025)")
    note(sl,["Start with oi, the vocabulary of endurance, and then turn to baai laan, which gives voice to frustration. Some of the other words describe active strategies such as juggling jobs or crossing a border for a cheaper weekend.",
             "Use the terms as speakers might use them in conversation. The glossary does not count how many people adopt each practice."],
         [g["term"]+" · "+g["meaning"] for g in gloss]+["A04 · "+D["academic_citations"][3]["citation"],"Supplied cross-border editorial image."])


def compare():
    sl=new()
    header(sl,"Act III   /   Comparative context","The same frustration takes different forms")
    places=D["comparative_east_asia_matrix"]
    summary=[("Gong Uk Tong Ping","Capping pay to retain public rental housing eligibility.","A one-person income ceiling creates a binary test for applicants."),
             ("Tangping / Bailan","Reducing work and consumption amid intense competition and long hours.","High urban mortgage costs add to the pressure of competing for jobs."),
             ("Satori generation","Choosing stability and scaling back consumption and career ambitions.","Outside prime districts, urban rents can cushion household costs."),
             ("Sampo / N-po","Delaying or forgoing dating, marriage and children.","Large jeonse deposits can put forming a household out of reach."),
             ("Quiet quitting","Staying within contracted duties and setting limits on unpaid overtime.","Urban rents and mortgages add pressure. Some can relocate to smaller cities.")]
    rows=[(r["region"],*row) for r,row in zip(places,summary)]
    native_table(sl,M,1.90,12.03,4.40,[1.72,2.28,3.87,4.16],["SETTING","LOCAL TERM","RESPONSE TO PRESSURE","HOUSING AND WELFARE"],rows,15,True)
    footer(sl,"Comparative East Asian and global matrix  ·  Lee 2024  ·  Zhang et al. 2025  ·  Lu et al. 2023  ·  Legislative Council 2022")
    note(sl,["Read across the Hong Kong row first. The public housing applicant faces a formal income threshold alongside the cost of private housing. The comparison then locates the barriers described in each other setting.",
             "The labels refer to particular cultural accounts. They do not represent every young person in a country or form a ranking of how disengaged young people are."],
         [r["region"]+" · "+r["primary_trigger"]+". "+r["housing_welfare_nexus"] for r in places])


def responses():
    sl=new()
    header(sl,"Act III   /   Housing and employment policy","A shorter general wait leaves a separate queue for singles")
    chart(sl,6,M,2.20,7.47)
    text(sl,M,5.71,7.49,.68,"The general waiting-time measure excludes non-elderly single applicants in the Quota and Points System (QPS).",16,BODY,TEAL,True)
    box(sl,8.35,1.87,.014,4.54,HAIR)
    data=D["policy_responses"]
    policy_labels=[("Youth Development Blueprint","Civic participation and career pathways."),
                   ("Light Public Housing","Temporary modular flats for families waiting for housing."),
                   ("Basic Housing Units","Space, ventilation and safety standards for subdivided units."),
                   ("HOS and White Form market","Extra ballots and youth quotas for subsidised purchases."),
                   ("GBA Youth Employment Scheme","Subsidies for employers hiring youth in the Greater Bay Area."),
                   ("Youth Hostel Scheme","Below-market rental places for young workers.")]
    for i,(name,desc) in enumerate(policy_labels):
        y=1.86+i*.745
        text(sl,8.59,y,4.1,.26,name,14.5,BODY,NAVY,True)
        text(sl,8.59,y+.26,4.10,.46,desc,13,BODY,SECOND)
    footer(sl,"Hong Kong Housing Authority and Housing Bureau  ·  Home and Youth Affairs Bureau  ·  Labour Department")
    note(sl,["The 2024 baseline uses traditional average waiting time. Later composite figures include Light Public Housing. Fewer under-30 applications can reflect several changes and do not identify the reason young people applied less often.",
             "Read the backlog as a stock and the quota as an annual allocation cap. Dividing these figures would not give an individual’s expected wait under a points-based system."],
         [p["policy"]+" · "+p["agency"]+". "+p["key_measures"]+" "+p["empirical_critique"] for p in data])


def caveats():
    sl=new()
    header(sl,"Research limits","What the evidence can tell us about lying flat")
    gallup=S["S14"]
    floor=re.search(r"(\d+)-respondent",D["methodological_limitations"][-1]).group(1)
    rows=[("Survey coverage","Direct estimates come from school, grassroots and online housing cohorts. A territory-wide adult probability survey is still needed."),
          ("Question wording","School disengagement, capping pay, identity uncertainty, burnout and quiet quitting measure different experiences."),
          ("Housing queues","The headline composite wait excludes non-elderly singles in the Quota and Points System."),
          ("Graduate earnings","High-paying professions lift the UGC mean. The JIJIS advertised midpoint describes a different market benchmark."),
          ("Gallup sample",f'The local sample of {gallup["sample_n"]} falls below Gallup’s {floor}-respondent single-year floor. Larger local workforce surveys offer context.')]
    for i,(lab,descr) in enumerate(rows):
        y=1.91+.83*i
        text(sl,M,y,2.7,.57,lab,17.5,SERIF,TEAL,True)
        text(sl,3.44,y,9.19,.60,descr,17)
        box(sl,M,y+.69,12.01,.013,HAIR)
    text(sl,M,6.18,12.08,.31,"Research gap    A repeated representative survey could track the same behaviours and intentions over time.",14,BODY,NAVY,True)
    footer(sl,"Survey sampling notes S01–S14  ·  HKHA QPS rules  ·  UGC and JIJIS salary measures  ·  Gallup reporting floor")
    note(sl,["Use the first two rows when someone asks for a single prevalence number. A representative survey with consistently worded questions could distinguish actual behaviour, intentions and sympathy with a label.",
             "For a policy evaluation, the appropriate comparison population matters as much as the headline trend. The two housing queues demonstrate why."],
         D["methodological_limitations"])


def references():
    sl=new()
    header(sl,"References   /   Academic, policy and survey sources","Research behind the exhibition")
    aa=D["academic_citations"]
    text(sl,M,1.83,7.18,.39,"Academic papers and Legislative Council briefs",19,SERIF)
    short=["Lee (2024). The rise of the lie-flat movement in Hong Kong.",
           "Zhang et al. (2025). Why people ‘lie flat’? Social-psychological pathways.",
           "Zhang et al. (2025). Public housing and household savings.",
           "Ma et al. (2025). Cross-border living in Hong Kong and Shenzhen.",
           "Chan et al. (2025). Transitional housing and the Family Capacity Building Planner.",
           "Zheng et al. (2023). Relative deprivation and self-improvement motivation.",
           "Lu et al. (2023). Quiet quitting during COVID-19 and psychological empowerment.",
           "Ren et al. (2026). A scoping review of tang ping and youth mental health.",
           "Legislative Council (2022). Youth development strategy in selected places.",
           "Legislative Council (2026). Youth employment in Hong Kong."]
    for i,(r,desc) in enumerate(zip(aa,short)):
        y=2.34+i*.387
        text(sl,M,y,.54,.34,r["id"],12.5,MONO,TEAL,True)
        text(sl,1.25,y,6.92,.34,desc,13.5,link=r["doi_or_url"])
    box(sl,8.30,1.93,.014,4.38,HAIR)
    text(sl,8.57,1.83,4.13,.39,"Survey institutions",19,SERIF)
    abbrev=["Hong Kong YWCA","SoCO & New Youth Rights Concern Group","Public Housing Estates Federation & youth coalitions","Hong Kong Shue Yan University","HKU Social Work & CDIA","Lingnan University & Oxfam Hong Kong","HKFYG Youth Research Centre","HKFYG Youth Research Centre","CUHK HKIAPS","Baptist Oi Kwan Social Service","Jobsdb by SEEK","Randstad Hong Kong","AXA Hong Kong","Gallup"]
    for i,(r,name) in enumerate(zip(S.values(),abbrev)):
        y=2.33+i*.269
        text(sl,8.57,y,.50,.24,r["id"],11,MONO,TEAL,True)
        text(sl,9.07,y,3.60,.24,name,11.4,link=r["url"])
    text(sl,M,6.29,12,.24,"Select an entry to open its source. Full citations and survey titles appear in the presenter notes.",12,BODY,SECOND)
    footer(sl,"Academic and policy bibliography A01–A10  ·  Primary survey register S01–S14")
    note(sl,["The academic bibliography includes research papers and two Legislative Council Research Office publications. The survey register identifies the primary institutions for each survey and preserves the two distinct HKFYG studies.",
             "Use the full citations below when tracing a claim. Several survey links lead to the publisher’s home page, so the report title and year are included."],
         [r["id"]+" · "+r["citation"]+" "+r["doi_or_url"] for r in aa]+cite(*S.keys()))


def closing():
    sl=new(True)
    text(sl,M,.77,12,.37,"CLOSING THESIS   /   A CIVIC QUESTION",14,MONO,WHITE)
    box(sl,M,1.53,1.0,.04,GOLD)
    text(sl,M,1.93,12.03,2.26,"What would make a pay rise feel like a step towards a secure home?",43,SERIF,WHITE)
    text(sl,M,4.51,11.55,.77,"Young people can value work and learning while questioning where either will take them. Housing rules help explain why.",21,BODY,GREY)
    box(sl,M,5.63,12.03,.014,SLATE)
    text(sl,M,5.86,11.95,.46,"Continue the exhibition    /    Companion 8-minute documentary    /    Interactive editorial website",15,BODY,WHITE)
    footer(sl,"Hong Kong research exhibition  ·  Housing, work and youth adaptation  ·  "+D["meta"]["data_window"].replace("-","–"),True)
    note(sl,["Return to the worker at the beginning of the talk. Ask what kind of change would let that person accept a pay rise without losing a credible path to stable housing.",
             "Invite visitors to follow one strand into the companion documentary or explore the survey groups and housing thresholds in the interactive editorial website. The civic question is deliberately open."],
         ["Project executive thesis, RQ2 and RQ5; HKHA eligibility and QPS metrics."]+cite("S03","S06","S07"))


def main():
    opening()
    abstract()
    research()
    structural_divider()
    housing_slides()
    empirical_divider()
    evidence()
    culture()
    compare()
    responses()
    caveats()
    references()
    closing()
    target=ROOT/"reports/HK_Lying_Flat_Academic_Exhibition.pptx"
    DECK.save(target)
    print(f"Saved {len(DECK.slides)} slides to {target.name}")


if __name__=="__main__":
    main()

