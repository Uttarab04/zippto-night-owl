"""Builds report/CFO_memo.pdf and report/Zippto_report.pdf."""
import re, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer

ss = getSampleStyleSheet()
for k in ("BodyText",): ss[k].fontSize, ss[k].leading = 9.5, 12.5
P = lambda t, s="BodyText": Paragraph(t, ss[s])
H = lambda t: P(t, "Heading2")
def T(rows, widths=None):
    cell = ss["BodyText"]
    t = Table([[Paragraph(str(c), cell) for c in r] for r in rows], colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID",(0,0),(-1,-1),.4,colors.grey),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#e8e8e8")),("VALIGN",(0,0),(-1,-1),"TOP")]))
    return t
def build(path, story):
    SimpleDocTemplate(path, pagesize=A4, leftMargin=45, rightMargin=45, topMargin=40, bottomMargin=40).build(story)

# CFO memo
build("report/CFO_memo.pdf", [
 P("Memo to the CFO: Zippto night delivery", "Title"),
 H("Decision"),
 P("<b>Do not keep night delivery as it runs today.</b> (1) End free night delivery now. (2) Stop night delivery in Gurugram and Hyderabad. "
   "(3) Keep Bengaluru and Mumbai on the Rs 25 fee for an 8-week trial, and close them too if margin after refunds stays below zero."),
 P("Night lost <b>Rs 6.3 lakh</b> in 8 weeks (Rs -21.52 per order, against Rs +97.17 by day). Under the plan, the two remaining cities would make "
   "about <b>Rs +0.7 lakh</b> per 8 weeks before refunds, if they behave like today's fee-paying group."),
 H("Evidence"),
 P("<b>1. Two cities cause 84% of the loss.</b> Margin per night order, before refunds:"),
 T([["City","Today","All users paying Rs 25 (estimate)"],["Bengaluru","-1.77","+7.9"],["Mumbai","-9.41","-0.7"],["Gurugram","-50.65","-47.9"],["Hyderabad","-52.14","-43.8"]],[140,100,220]),
 P("Gurugram and Hyderabad stores get about 23 night orders each per night, too few to cover Rs 2,300 of store cost."),
 P("<b>2. Free delivery buys a short-lived lift.</b> Night orders per user rose 14.85%, but the lift fell from 37% in week 1 to 0% in week 8. "
   "Conversion and order value did not clearly change. Total margin fell Rs 7.47 per user (95% interval Rs 1.16 to 13.77)."),
 P("<b>3. The habit claim is only partly true.</b> 86% of night customers ordered at night at least twice. But only about a third of week-1 night users order at night "
   "in any later week, and night users' daytime orders did not rise compared with other users."),
 H("Risks and limits"),
 P("- <b>Refunds make it worse.</b> The cost sheet leaves them out. Deducting them lowers night margin from Rs -21.52 to about Rs -34, so Bengaluru and Mumbai may still lose money."),
 P("- The estimate assumes demand matches the fee-paying group and that closing a city's nights removes its store cost."),
 P("- Closing nights was not tested. Some customers may leave altogether; watch daytime orders in Gurugram and Hyderabad."),
 P("- A higher fee might close the gap (about Rs 44 to 48 more per order in those two cities), but no higher fee was tested and demand would likely fall."),
 P("- The data covers only 8 weeks after launch."),
])

# Full report
def md_table(path):
    lines = [l for l in open(path) if l.startswith("|")]
    return T([[c.strip() for c in l.strip().strip("|").split("|")] for l in lines if not set(l) <= set("|- \n")])
def csv_table(path, names):
    d = pd.read_csv(path)[list(names)].rename(columns=names)
    return T([list(d.columns)] + d.astype(str).values.tolist())

story = [P("Zippto Night Owl: are late-night orders making or losing money?", "Title"),
 P("<b>Answer: losing.</b> Rs -21.52 per night order and Rs -6.3 lakh over the 8 weeks since launch. The recommendation is in the CFO memo."),
 H("M1. Data quality"), md_table("report/data_quality.md"),
 P("Order of work: fix city names and convert UTC to IST first, so copies of one order match; then remove duplicates on order_id and status; then test orders. "
   "Refund rows are stamped 6 hours after their order, so each is attributed to the original order's time and city. "
   "17 of the duplicate rows are copies of test orders."),
 H("M2. Unit economics (since launch, Rs per order)"),
 P("Margin = 22% of (GMV - discount) + delivery fee - rider - packaging - night store cost. Store cost is Rs 2,300 for each of 16 stores on each of 56 nights."),
 csv_table("report/margin_city.csv", {"city":"City","daypart":"Part","orders":"Orders","net_rev_po":"Net revenue","rider_po":"Rider","packaging_po":"Packing","store_po":"Store","cm_po":"Margin","cm_po_after_refunds":"After refunds"}),
 Spacer(1,8), P("By hour band and city:"),
 csv_table("report/margin_hour_band.csv", {"city":"City","hour_band":"Hour band","orders":"Orders","cm_po":"Margin per order"}),
 P("No orders were placed from 04:00 to 06:00."),
 H("M3. The 12 questions"), P("Queries are in sql/03_questions.sql and report/answers.md.")]

answers = [["#","Question","Answer"]]
for b in re.split(r"^## Q", open("report/answers.md").read(), flags=re.M)[1:]:
    title = b.split("\n")[0].split(". ",1)[1]
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in b.split("```sql")[0].split("\n") if l.startswith("|")]
    head, body = rows[0], rows[2:]
    ans = "<br/>".join(", ".join(f"{h} = {v}" for h, v in zip(head, r)) for r in body)
    answers.append([len(answers), title, ans])
story += [T(answers, [25,230,250]),
 H("M4. Experiment: free night delivery against a Rs 25 fee"),
 P("42,000 assigned users (21,098 free, 20,902 control), including those who never ordered. Sample-ratio check p = 0.339, and no clear pre-launch or city differences."),
 T([["Measure","Free","Control","Difference (95% interval)","p"],
   ["Night conversion, %","21.53","21.18","0.35 (-0.43 to 1.14)","0.377"],
   ["Night orders per user","0.747","0.650","0.097 (0.067 to 0.126)","&lt;0.001"],
   ["Night AOV, Rs","475.5","474.5","1.0 (-4.2 to 6.2)","0.708"],
   ["Night margin per order, before store cost","37.3","62.0","-24.7 (-25.9 to -23.6)","&lt;0.001"],
   ["Night margin per user, before store cost","27.8","40.3","-12.5 (-14.2 to -10.8)","&lt;0.001"],
   ["Day orders per user","3.45","3.42","0.03 (-0.03 to 0.09)","0.275"],
   ["Total margin per user, before store cost","364.4","371.8","-7.5 (-13.8 to -1.2)","0.020"]], [165,45,50,185,45]),
 P("Novelty: weekly lift was 37%, 27%, 12%, 14%, 10%, 13%, 7% and 0%. The downward trend is significant (p &lt; 0.001)."),
 P("Could it be wrong? Both groups share stores and riders; 8 weeks is short; the week-8 interval (-8% to +7%) still allows a small lift; "
   "and the test compares free delivery with a fee, not night delivery with none."),
 H("M5. Dashboard"), P("Streamlit app in app/streamlit_app.py. The live link is in the README."),
 H("Bonus: do night users order more in the day?"),
 P("No clear sign. Change in day orders per user per week, night users minus others: -0.007 (95% interval -0.014 to 0.001). This is observational, because users chose to order at night."),
 H("M7. AI judgment"),
 P("<b>Where AI helped:</b> profiling the files and writing the SQL, statistics, dashboard and drafts."),
 P("<b>How it was checked:</b> duplicate pairs have identical IST times after conversion; delivered count, night share and margins were recomputed separately in pandas; dashboard figures were compared with the answer table."),
 P("<b>Where it was wrong:</b> an AI-written break-even check split night orders by experiment group but divided each group by all 896 store-nights. "
   "It showed about 15 to 18 orders per store-night against about 33 in reality. It was caught on reading the output and removed."),
]
build("report/Zippto_report.pdf", story)
