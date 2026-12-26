"""Milestone 9: build the static website in site/ from the result files.

Rerun this script whenever a result file changes:  python src/m9_build_site.py
No server, no API. Shows only short cleaned quotes (the label quote, max 25 words),
never full posts, usernames, IDs or links to a person's post.
"""
import html
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results"
SITE = ROOT / "site"
SITE.mkdir(exist_ok=True)
E = html.escape

counts_src = pd.read_csv(RES / "m3_counts_v2.csv")
v2c = pd.read_csv(RES / "m6_v2_counts.csv").set_index("measure")["count"]
v1c = pd.read_csv(RES / "m6_counts.csv").set_index("measure")["count"]
reasons = pd.read_csv(RES / "m8_reason_table.csv")
weighting = pd.read_csv(RES / "m8_weighting_before_after.csv")
mix = pd.read_csv(RES / "m8_rating_mix.csv")
sens = pd.read_csv(RES / "m8_sensitivity.csv")
boot = pd.read_csv(RES / "m8_bootstrap.csv")
nine = pd.read_csv(RES / "m8_nine_answers.csv")
survey = pd.read_csv(RES / "m8_survey_questions.csv")
selfag = pd.read_csv(RES / "m7_self_agreement.csv")
human = pd.read_csv(RES / "m7_human_agreement_table.csv")
changes = pd.read_csv(RES / "m6_v1_v2_changes.csv")
labels = [json.loads(l) for l in (ROOT / "data/labels/locked/all_labels_v2_locked.jsonl").read_text(encoding="utf-8").splitlines()]
prompt_v2 = (ROOT / "prompts/label_v2.md").read_text(encoding="utf-8")
codebook = (ROOT / "docs/codebook.md").read_text(encoding="utf-8")


def n(x):
    x = float(x)
    return f"{int(x):,}" if x == int(x) else f"{x:g}"


def table(df, cols=None, names=None):
    df = df[cols] if cols else df
    head = "".join(f"<th scope='col'>{E(str(c))}</th>" for c in (names or df.columns))
    body = ""
    for _, r in df.iterrows():
        body += "<tr>" + "".join(f"<td>{E('' if pd.isna(v) else (n(v) if isinstance(v, float) else str(v)))}</td>" for v in r) + "</tr>"
    return f"<div class='tw'><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"


NAV = [("index.html", "Findings"), ("questions.html", "Nine questions"), ("evidence.html", "Browse evidence"),
       ("reliability.html", "How reliable"), ("how.html", "How it works"), ("try.html", "Try it"), ("evidence-log.html", "Evidence log")]


def page(fname, title, body, script="", h1=None):
    nav = "".join(f"<a href='{h}'{' aria-current=\"page\"' if h == fname else ''}>{t}</a>" for h, t in NAV)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | Why shared expenses stay open</title><link rel="stylesheet" href="style.css"></head>
<body><a class="skip" href="#main">Skip to content</a>
<header><div class="in"><p class="site">Why shared expenses stay open</p><nav aria-label="Pages">{nav}</nav></div></header>
<main id="main"><h1>{E(h1 or title)}</h1>{body}</main>
<footer><div class="in"><p>Independent student project. Not affiliated with any app named here.</p></div></footer>
{script}</body></html>"""
    (SITE / fname).write_text(doc, encoding="utf-8")


CSS = """
:root{--ink:#15233b;--mut:#4a566b;--bg:#fff;--soft:#eef3f8;--line:#c6d0dc;--in:#0a5ca8;--out:#8a94a3;--mark:#ffd24d}
*{box-sizing:border-box}
body{margin:0;font-family:"Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;font-size:18px;line-height:1.6;color:var(--ink);background:var(--bg)}
.in,main{max-width:1040px;margin:0 auto;padding-left:20px;padding-right:20px}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:8px;border:2px solid var(--ink);z-index:2}
header{background:var(--ink);color:#fff;padding:14px 0 0}
.site{margin:0 0 8px;font-weight:650;font-size:18px}
nav{display:flex;flex-wrap:wrap;gap:0 22px}
nav a{padding:8px 0 10px;color:#dbe4f0;text-decoration:none;font-size:17px;border-bottom:4px solid transparent}
nav a:hover{color:#fff;border-color:#7f93b0}
nav a[aria-current=page]{color:#fff;font-weight:650;border-color:var(--mark)}
nav a:focus-visible,button:focus-visible,select:focus-visible,textarea:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #d98a00;outline-offset:2px}
main{padding-top:34px;padding-bottom:56px}
h1{font-size:clamp(29px,4.2vw,42px);line-height:1.16;letter-spacing:-.015em;margin:0 0 14px;max-width:21em;text-wrap:balance}
h2{font-size:26px;line-height:1.25;margin:46px 0 10px}
h3{font-size:19px;margin:26px 0 6px}
p,li{max-width:46em}
.lede{font-size:20px;color:var(--mut);margin:0 0 26px}
a{color:var(--in)}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:16px;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid var(--line);padding:9px 12px 9px 0;text-align:left;vertical-align:top}
th{border-bottom:2px solid var(--ink);font-weight:650}
.note{background:var(--soft);border-radius:8px;padding:12px 18px;margin:18px 0}
.tag{display:inline-block;border:1.5px solid var(--ink);border-radius:5px;padding:0 8px;font-size:15px;font-weight:650}
blockquote{margin:10px 0;padding:0 0 0 16px;border-left:3px solid var(--in);font-size:19px;max-width:42em}
.card{border-bottom:1px solid var(--line);padding:18px 0}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:0;padding:0;list-style:none}
.steps li{background:var(--soft);border-radius:8px;padding:14px 16px;font-size:16px;line-height:1.4}
.steps b{display:block;font-size:32px;line-height:1.15;letter-spacing:-.01em}
.path{display:grid;grid-template-columns:2fr 4fr;gap:6px;margin:18px 0 8px;font-size:16px}
.path>div>p{margin:0 0 6px;font-weight:650}
.path ol{display:grid;gap:6px;margin:0;padding:0;list-style:none}
.path .o ol{grid-template-columns:repeat(2,1fr)}.path .i ol{grid-template-columns:repeat(4,1fr)}
.path li{padding:11px 10px;border-radius:6px;line-height:1.3}
.path .o li{border:1.5px dashed var(--out)}.path .i li{background:#dbe9f6}
.path .i li.hit{background:var(--in);color:#fff;font-weight:650}
.bars{margin:18px 0}
.bar{display:grid;grid-template-columns:minmax(150px,270px) 1fr;gap:4px 16px;align-items:center;margin:0 0 14px}
.bar .t{line-height:1.3}.bar .t small{display:block;color:var(--mut);font-size:15px}
.bar .r{display:flex;align-items:center;gap:10px}
.bar i{display:block;height:28px;border-radius:0 5px 5px 0;background:var(--in);min-width:3px}
.bar.out i{background:repeating-linear-gradient(135deg,#a9b2bf 0 6px,#c9d0d9 6px 12px)}
.bar b{font-size:18px}
details{border-top:1px solid var(--line);padding:6px 0}details:last-of-type{border-bottom:1px solid var(--line)}
summary{cursor:pointer;font-weight:650;font-size:19px;padding:10px 0}
label{font-weight:650;display:block;margin-top:10px}
select,textarea,button{font-size:17px;font-family:inherit;color:inherit}
select{padding:9px;border:1.5px solid #6d7a8e;border-radius:6px;background:#fff;max-width:100%}
textarea{width:100%;min-height:140px;padding:10px;border:1.5px solid #6d7a8e;border-radius:6px}
button{padding:10px 20px;border:0;border-radius:6px;background:var(--in);color:#fff;font-weight:650;cursor:pointer;margin:12px 10px 0 0}
button:hover{background:#084a88}
.filters{display:flex;flex-wrap:wrap;gap:14px}
.pass,.fail{font-weight:650;font-size:20px}.fail{color:#a11d1d}
ul.res li{margin:4px 0}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:.92em;overflow-wrap:anywhere}
footer{background:var(--soft);padding:16px 0;font-size:16px;color:var(--mut)}footer p{margin:4px 0}
@media print{@page{size:A4;margin:16mm}nav,header a,footer{display:none}body{font-size:11pt}h2{break-after:avoid}tr{break-inside:avoid}.tw{overflow:visible}table{min-width:0}}
@media(max-width:760px){.steps{grid-template-columns:repeat(2,1fr)}.path{grid-template-columns:1fr;gap:14px}.path .i ol{grid-template-columns:repeat(2,1fr)}.bar{grid-template-columns:1fr}nav{gap:0 16px}}
"""
(SITE / "style.css").write_text(CSS, encoding="utf-8")

# ---------- Findings ----------
import re


def plain(r):
    """Reason name without its code number; 'not stated' as plain words."""
    r = str(r)
    return "No reason given" if r == "not stated" else re.sub(r"^\d+ ", "", r)


def plain_order(s):
    return re.sub(r"(^| > )\d+ ", r"\1", str(s))


rs = reasons.copy()
rs["reason"] = rs.reason.map(plain)
prob = rs[rs.type == "problem"].copy()
ranked = prob[prob.status == "ranked"].sort_values("rank")
few = prob[prob.status != "ranked"].sort_values("score", ascending=False)
quick = rs[rs.type == "quick-settling"]
cols = ["reason", "A_posts", "A_share_weighted_%", "closeness", "changeable", "score", "B_posts", "C_posts", "blocks_yes"]
names = ["Problem", "Posts in the random reviews", "How common (weighted %)", "Close to settling (1-3)",
         "Product can change it (1-3)", "Score", "Posts in reviews about settling", "Posts in YouTube comments",
         "Posts saying it delays settling"]
top = ranked.iloc[0]
boot2 = boot.assign(**{"top reason": boot["top reason"].map(plain)})
sens2 = sens.assign(**{"top reason": sens["top reason"].map(plain), "order": sens["order"].map(plain_order)})
btop = boot2.set_index("top reason")["times_top_of_1000"]
w2 = weighting.assign(main_reason=weighting.main_reason.map(plain))
paid_out = few[few.reason == "Paid outside the app"].iloc[0]
quote_by_id = {l["id"]: l["quote"] for l in labels}
balance_all = int(prob.loc[prob.reason == "Balance confusing or doubted", ["A_posts", "B_posts", "C_posts"]].sum(axis=1).iloc[0])
total = counts_src[counts_src.source == "Total"].iloc[0]
OUTSIDE = {"Paid plan blocks recording", "Adding people or expenses takes effort"}


def bars(df):
    big = df.score.max()
    out = ""
    for _, r in df.iterrows():
        o = r.reason in OUTSIDE
        out += (f"<div class='bar{' out' if o else ''}'><div class='t'>{E(r.reason)}<small>"
                f"{'Before the 7 days start' if o else 'Inside the 7 days'}, {n(r.A_posts)} random reviews</small></div>"
                f"<div class='r'><i style='width:{80 * r.score / big:.1f}%'></i><b>{r.score:.2f}</b></div></div>")
    return "<div class='bars'>" + out + "</div>"


def q(i):
    return f'<blockquote>"{E(quote_by_id[i])}"</blockquote>'


body = f"""
<p class="lede">This engine read public reviews and comments to find out why shared expenses stay unpaid, even when everyone can see who owes what and paying is easy. The product studied is Splitwise.</p>
<ul class="steps"><li><b>{n(total.collected)}</b>public posts collected</li><li><b>{n(total.cleaned)}</b>left after cleaning</li>
<li><b>{n(v2c['v2 labels saved'])}</b>read and labelled by AI with the final rules</li><li><b>{n(v2c['relevant yes'])}</b>relevant posts in the final set</li></ul>
<h2>Which problems matter for settling within 7 days?</h2>
<p>The 7 days start when an expense is added. Problems before that point can annoy people, but they are mostly outside this goal.</p>
<div class="path"><div class="o"><p>Before the 7 days</p><ol><li>Agree what to share</li><li>Add the expense</li></ol></div>
<div class="i"><p>Inside the 7 days</p><ol><li class="hit">Understand and trust the balance</li><li>Ask, or decide to pay</li><li>Pay</li><li>Mark as settled</li></ol></div></div>
<h2>Ranking of problems</h2>
{bars(ranked)}
<p>Score = how common it is x how close it is to settling (1 to 3) x how much the product can change it (1 to 3). Only problems with 10 or more random reviews are ranked.</p>
<p>The top two are close: when the random reviews were redrawn 1,000 times, "{E(top.reason)}" came first {n(btop.get(top.reason, 0))} times and "{E(ranked.iloc[1].reason)}" {n(btop.get(ranked.iloc[1].reason, 0))} times. Only the second is inside the 7-day goal.</p>
<h2>What people doubt about the balance</h2>
<p>{balance_all} of the {n(v2c['relevant yes'])} relevant posts are mainly about a balance that is wrong, unclear or cannot be traced.</p>
{q("PS-02474")}{q("PS-04481")}{q("PS-03902")}
<p><a href="evidence.html">Browse all the evidence</a></p>
<h2>What this cannot show</h2>
<div class="note"><p>Public posts almost never say how long settling took ({n(v2c['speed stated (relevant)'])} of {n(v2c['relevant yes'])} posts), and only {n(v2c['blocks_settling yes'])} show a problem that clearly delays it. Groups that settle quietly leave no trace. So these results are a direction, and a survey and interviews decide the final choice.</p></div>
<h2>Details</h2>
<details><summary>Full score table</summary>{table(ranked, cols, names)}
<h3>Too few to rank (fewer than 10 random reviews)</h3>{table(few, cols, names)}
<p>"Paid outside the app" has the highest score ({paid_out.score:g}) but only {n(paid_out.A_posts)} random reviews, so it is not ranked.</p></details>
<details><summary>Why each 1 to 3 value was chosen</summary><p>The values were confirmed by the researcher. Product changes stay within the project limits: no automatic reminders or nudges, no rewards, no change to payments or UPI.</p>{table(prob, ['reason', 'closeness', 'closeness_reason', 'changeable', 'changeable_reason'], ['Problem', 'Close to settling', 'Why', 'Product can change it', 'Why'])}</details>
<details><summary>What helps expenses settle quickly</summary><p>These are not problems, so they are not ranked.</p>{table(quick, ['reason', 'A_posts', 'A_share_weighted_%', 'B_posts', 'C_posts', 'blocks_no'], ['Reason', 'Posts in the random reviews', 'How common (weighted %)', 'Posts in reviews about settling', 'Posts in YouTube comments', 'Posts saying money was settled without delay'])}</details>
<details><summary>Is the ranking stable?</summary><p>Leaving out one part of the score at a time:</p>{table(sens2, ['version', 'top reason', 'order'], ['Version', 'Top problem', 'Order'])}</details>
<details><summary>Correcting for who posts</summary><p>Unhappy people post more reviews. The random sample has 26 reviews for each star rating, but the app's real ratings are mostly 5 stars, so each rating is weighted to the real mix.</p>
{table(mix, ['star', 'public_share_%', 'sample_share_%'], ['Stars', 'Real rating mix %', 'Sample %'])}
{table(w2, ['main_reason', 'A_posts', 'share_before_%', 'share_after_weighting_%'], ['Main reason', 'Posts', 'Before weighting %', 'After weighting %'])}</details>
<details><summary>Questions left for the survey and interviews</summary><ul>{''.join(f'<li>{E(x)}</li>' for x in survey.survey_or_interview_question)}</ul></details>
"""
page("index.html", "Findings", body, h1="People can see what they owe, but some cannot see why")

# ---------- Nine questions ----------
qb = ""
for _, r in nine.iterrows():
    qb += f"""<div class="card"><h2 style="margin-top:0">{E(r.question)}</h2>
<p><span class="tag">Evidence: {E(r.strength)}</span> &nbsp; Posts behind it: {E(r.posts_behind)}</p>
<p>{E(r.answer)}</p><blockquote>"{E(r.quote_1)}"</blockquote><blockquote>"{E(r.quote_2)}"</blockquote>
<p><strong>Only the survey or interviews can answer:</strong> {E(r.only_survey_can_answer)}</p></div>"""
page("questions.html", "Nine questions", "<p>Strong = clear and repeated in many posts. Partial = clear in some posts, with gaps. Weak = few posts; direction only.</p>" + qb)

# ---------- Browse evidence ----------
SRC = {"A": "Random Play Store review", "B": "Store review about settling", "C": "YouTube comment"}
ev = [{"q": l["quote"], "r": plain(l["main_reason"]), "g": l["group_type"], "s": l["speed"], "b": l["blocks_settling"],
       "src": SRC[l["sample_group"][0]] + (f" ({l['star'][0]} star)" if l["sample_group"][0] == "A" and l.get("star") else "")}
      for l in labels if l["relevant"] == "yes"]
evjson = json.dumps(ev, ensure_ascii=False).replace("</", "<\\/")
body = f"""<p>{len(ev)} relevant posts. Only the short quote that supports each label is shown, never the full post, names or links.</p>
<div class="filters">
<div><label for="fr">Reason</label><select id="fr"></select></div>
<div><label for="fg">Group type</label><select id="fg"></select></div>
<div><label for="fs">How fast it was settled</label><select id="fs"></select></div>
<div><label for="fb">Does the problem delay settling?</label><select id="fb"></select></div>
</div><button id="reset">Clear filters</button>
<p id="cnt" role="status"></p><div id="list"></div>"""
script = """<script>
const EV = """ + evjson + """;
const F = {fr:'r', fg:'g', fs:'s', fb:'b'};
function opts(id,key){const s=document.getElementById(id);const vals=[...new Set(EV.map(e=>e[key]))].sort((a,b)=>a.localeCompare(b));
 s.add(new Option('All',''));vals.forEach(v=>s.add(new Option(v,v)));s.onchange=draw;}
function draw(){const sel={};for(const id in F)sel[F[id]]=document.getElementById(id).value;
 const rows=EV.filter(e=>Object.keys(sel).every(k=>!sel[k]||e[k]===sel[k]));
 document.getElementById('cnt').textContent=rows.length+' of '+EV.length+' posts shown';
 const L=document.getElementById('list');L.innerHTML='';
 rows.forEach(e=>{const d=document.createElement('div');d.className='card';
  const q=document.createElement('blockquote');q.textContent='"'+e.q+'"';
  const p=document.createElement('p');p.textContent='Reason: '+e.r+' | Group: '+e.g+' | How fast settled: '+e.s+' | Delays settling: '+e.b+' | Source: '+e.src;
  d.append(q,p);L.append(d);});}
for(const id in F)opts(id,F[id]);
document.getElementById('reset').onclick=()=>{for(const id in F)document.getElementById(id).value='';draw();};
draw();
</script>"""
page("evidence.html", "Browse evidence", body, script)

# ---------- How reliable ----------
FIELD = {"relevant": "Is it about sharing costs?", "voice": "Whose voice", "group_type": "Group type",
         "role": "Paid first or owes", "stuck_step": "Where it got stuck", "main_reason": "Main reason",
         "second_reason": "Second reason", "speed": "How fast it was settled", "how_settled": "How it was settled",
         "confidence": "Confidence", "blocks_settling": "Does the problem delay settling?"}
selfag = selfag.assign(field=selfag.field.map(FIELD))
human = human.assign(field=human.field.map(FIELD)).rename(columns={
    "field": "Field", "test 1: 20 posts, label_v1": "Test 1: 20 posts, first rules",
    "test 2: 10 new posts, label_v2": "Test 2: 10 new posts, revised rules"})
corr = [
 ("Counting", "The AI wrote that about 150 older reviews would be left out. A review of the output found the mistake: it was really 585. The researcher approved the correction, and since then every number comes from Python."),
 ("Relevance", "Four YouTube comments the AI marked relevant (reactions to a video) were judged not relevant by the researcher: no real experience of sharing money. This became a rule in the revised labelling rules."),
 ("Reason", "A comment about paying back through rent: the researcher chose 'Paid outside the app' (marked uncertain) over the AI's 'No agreement on how to split'."),
 ("Reason", "A post about withdrawal limits for money paid inside the app: the researcher chose 'Other' over the AI's 'Paid outside the app'."),
 ("Codebook", "The researcher merged three of the AI's draft themes into one, dropped one with only 2 comments, and cut the steps to six."),
]
body = f"""<h2>The AI against a fresh copy of itself (30 random posts, blind)</h2>{table(selfag, ['field', 'agreement'], ['Field', 'Agreement'])}
<p class="note">"How fast it was settled" and "How it was settled" agree on all 30 only because both labellers said "not stated" every time. They do not show reliability.</p>
<h2>The AI against the researcher</h2>
<p>Test 1: 20 posts labelled with the first rules. Test 2: 10 new posts labelled with the revised rules, written after the researcher's corrections. When the researcher said a post was not about sharing costs, only that first question is compared.</p>
{table(human)}
<p class="note">"Where it got stuck" is weak (5 of 16, then 5 of 9). Use it for direction only.</p>
<h2>Checks on every label</h2>
<ul><li>Labels with the first rules: {n(v1c['labels saved'])}; failed a check on the first try: {n(v1c['check failures, attempt 1'])}; rejected: {n(v1c['labels rejected'])}.</li>
<li>Labels with the revised rules: {n(v2c['v2 labels saved'])}; failed a check on the first try: {n(v2c['v2 check failures, attempt 1'])} (all from saving correct labels into the wrong batch file); rejected: {n(v2c['labels rejected'])}.</li>
<li>Posts whose label changed under the revised rules: {n(changes[changes.field=='any field'].changed.iloc[0])} of {n(changes[changes.field=='any field']['of'].iloc[0])}.</li></ul>
<h2>Where the researcher corrected the AI</h2><ul>{''.join(f'<li><strong>{E(a)}:</strong> {E(b)}</li>' for a, b in corr)}</ul>"""
page("reliability.html", "How reliable", body)

# ---------- How it works ----------
src_rows = counts_src.rename(columns={"source": "Source", "collected": "Collected", "after_date_cut": "From 2024",
                                      "5_words_or_more": "5+ words", "cleaned": "Cleaned", "kept": "Kept by word filter"})
body = f"""<ol><li>Collect public posts: Splitwise reviews from the Play Store and App Store (India), and YouTube comments through the official YouTube Data API.</li>
<li>Clean: keep posts from 2024, remove duplicates and posts under 5 words, hide emails, phone numbers and UPI IDs. Never store usernames.</li>
<li>Sample 250 relevant posts in three groups: random Play Store reviews (26 per star), store reviews about settling, and YouTube comments.</li>
<li>The AI reads every post and writes one label with an exact quote. No keyword rules.</li>
<li>Python checks each label: one per post, the quote is found word for word, every answer is allowed, the answers fit together.</li>
<li>The AI labels 30 posts a second time without seeing its first answers, and the researcher labels 30 posts by hand; Python measures agreement.</li>
<li>The researcher corrects the rules; every post is labelled again with the revised rules.</li>
<li>Python weights for rating bias, scores, ranks and tests the ranking.</li></ol>
<h2>Sources</h2>{table(src_rows)}
<p>YouTube lending comments were used only to understand feelings, never to count. Reddit and closed forums were not used. Four web pages could not be opened (blocked), so no blog text was used.</p>
<h2>Who did what</h2>
<ul><li><strong>The researcher</strong> chose the product, approved and changed the themes, labelled 30 test posts by hand, corrected the labelling rules, confirmed the scoring values, and ran the survey and interviews.</li>
<li><strong>AI (Claude)</strong> suggested themes, labelled the posts under those rules, and helped write the code and text.</li>
<li><strong>Python</strong> checked every quote and did all the counting.</li></ul>
<p>The website shows saved results. It does not run any AI.</p>"""
page("how.html", "How it works", body)

# ---------- Try it ----------
public_text = prompt_v2 + "\n\n---\n\n" + codebook
public_text = public_text.replace("The researcher's", "the researcher's").replace("The researcher", "the researcher")
public_text = re.sub(r" ?\((?:PS|YS|AS)-\d{5}\)", "", public_text)  # no post IDs on the public site
P = json.dumps(public_text, ensure_ascii=False).replace("</", "<\\/")
body = """<p>Paste a review. This page builds the full labelling prompt for you to copy into any AI chat. Paste the JSON answer back, and the page runs the same checks as the project's check script. <strong>This page does not run any AI itself.</strong></p>
<p><button id="ex">Load an example</button> Fills in a made-up example review and a correct answer, so you can test the checks in one click.</p>
<label for="rv">1. Paste a review</label><textarea id="rv"></textarea>
<button id="mk">Build prompt</button><button id="cp">Copy prompt</button>
<label for="pr">2. The prompt (copy into an AI chat)</label><textarea id="pr" readonly></textarea>
<label for="js">3. Paste the AI's JSON answer (one line)</label><textarea id="js"></textarea>
<button id="ck">Check answer</button><div id="out" role="status"></div>"""
EXR = json.dumps('EXAMPLE (made up): Our flat of four uses this app for groceries. Last month the balance said I owe 900 but my own sum was 600, so nobody paid until we checked every entry.')
EXJ = json.dumps(json.dumps({'id': 'visitor-1', 'relevant': 'yes', 'voice': 'own experience', 'group_type': 'flatmates', 'role': 'owes money', 'stuck_step': 'balance understood and trusted', 'main_reason': '3 Balance confusing or doubted', 'second_reason': 'none', 'speed': 'not stated', 'how_settled': 'not stated', 'checked_or_doubted': 'balance differed from own sum', 'workaround': 'checked every entry', 'unmet_need': 'not stated', 'blocks_settling': 'yes', 'quote': 'the balance said I owe 900 but my own sum was 600', 'confidence': 'high'}, ensure_ascii=False))
script = """<script>
const PROMPT = """ + P + """;
const EX_REVIEW = """ + EXR + """;
const EX_JSON = """ + EXJ + """;
const NS='not stated';
const R=['1 Paid plan blocks recording','2 Paid outside the app','3 Balance confusing or doubted','4 Only the whole balance can be settled','5 Awkward to ask','6 Ower keeps postponing','7 Small amounts: count or let go','8 Pay your own share now','9 Taking turns, evening out','10 Same person always pays','11 No agreement on what is shared or how to split','12 Adding people or expenses takes effort','13 App does the math, so it settles','14 Other'];
const A={relevant:['yes','no'],voice:['own experience','advice to others','general opinion',NS],group_type:['flatmates','trip','friends','couple','colleagues','family','other',NS],
role:['paid first','owes money','both',NS],stuck_step:['agreed what to share','recorded','balance understood and trusted','someone asks or decides to pay','paid','marked as settled','settled without trouble',NS],
main_reason:R.concat([NS]),second_reason:R.concat(['none']),speed:['within 7 days','more than 7 days','still open',NS],how_settled:['in app','direct UPI','cash','adjusted later','not settled',NS],
blocks_settling:['yes','no',NS],confidence:['high','medium','low']};
const FIELDS=['relevant','voice','group_type','role','stuck_step','main_reason','second_reason','speed','how_settled','checked_or_doubted','workaround','unmet_need','blocks_settling','quote','confidence'];
const PH=['checked_or_doubted','workaround','unmet_need'];
function words(s){return s.trim().split(/\\s+/).filter(Boolean).length}
function check(l,text){const o=[];
 FIELDS.forEach(f=>{if(!(f in l))o.push('missing field: '+f)});if(o.length)return o;
 for(const f in A)if(!A[f].includes(l[f]))o.push(f+' not allowed: '+JSON.stringify(l[f]));
 PH.forEach(f=>{if(typeof l[f]!=='string'||!l[f].trim())o.push(f+' empty');else if(words(l[f])>15)o.push(f+' longer than 15 words')});
 const q=l.quote||'';
 if(l.relevant==='no'){['voice','group_type','role','stuck_step','main_reason','speed','how_settled','blocks_settling'].concat(PH).forEach(f=>{if(l[f]!==NS)o.push('relevant=no but '+f+' is '+JSON.stringify(l[f]))});
  if(l.second_reason!=='none')o.push('relevant=no but second_reason is not none');if(q)o.push('relevant=no but quote given');}
 else if(!q)o.push('relevant=yes but quote empty');
 if(q){if(!text.includes(q))o.push('quote not found word for word in the review');if(words(q)>25)o.push('quote longer than 25 words');}
 const sp=l.speed,st=l.stuck_step,hs=l.how_settled,b=l.blocks_settling;
 if(sp==='still open'&&st==='settled without trouble')o.push('still open + settled without trouble');
 if(sp==='still open'&&![NS,'not settled'].includes(hs))o.push('still open + how_settled '+hs);
 if(hs==='not settled'&&['within 7 days','more than 7 days'].includes(sp))o.push('not settled + speed '+sp);
 if(hs==='not settled'&&st==='settled without trouble')o.push('not settled + settled without trouble');
 if(st==='settled without trouble'&&sp==='more than 7 days')o.push('settled without trouble + more than 7 days');
 if(l.second_reason===l.main_reason)o.push('second_reason same as main_reason');
 if(b==='yes'&&st==='settled without trouble')o.push('blocks_settling yes + settled without trouble');
 if(b==='no'&&(sp==='still open'||hs==='not settled'))o.push('blocks_settling no + still open / not settled');
 if(l.main_reason===NS&&l.second_reason!=='none')o.push('main_reason not stated but second_reason given');
 return o;}
document.getElementById('ex').onclick=()=>{document.getElementById('rv').value=EX_REVIEW;
 document.getElementById('mk').onclick();document.getElementById('js').value=EX_JSON;
 document.getElementById('out').innerHTML='<p>Example loaded (made up). Press "Check answer".</p>';};
document.getElementById('mk').onclick=()=>{const t=document.getElementById('rv').value.trim();
 document.getElementById('pr').value=PROMPT+'\\n\\n---\\n\\nLabel this post. Use "id": "visitor-1". Reply with one JSON line only.\\n\\nPOST:\\n'+t;};
document.getElementById('cp').onclick=()=>{const p=document.getElementById('pr');p.select();navigator.clipboard&&navigator.clipboard.writeText(p.value);};
document.getElementById('ck').onclick=()=>{const out=document.getElementById('out');out.innerHTML='';let l;
 const raw=document.getElementById('js').value.trim().replace(/^```(json)?/,'').replace(/```$/,'').trim();
 try{l=JSON.parse(raw)}catch(e){out.innerHTML='<p class="fail">FAIL: the answer is not valid JSON.</p>';return}
 const errs=check(l,document.getElementById('rv').value);
 if(!errs.length){out.innerHTML='<p class="pass">PASS: all checks passed.</p>';return}
 const p=document.createElement('p');p.className='fail';p.textContent='FAIL: '+errs.length+' problem(s):';
 const ul=document.createElement('ul');ul.className='res';errs.forEach(e=>{const li=document.createElement('li');li.textContent=e;ul.append(li)});out.append(p,ul);};
</script>"""
page("try.html", "Try it", body, script)
# ---------- Evidence log ----------
def md_page(text):
    """Small converter for docs/evidence_log.md: headings, lists, tables, code, bold."""
    def inl(t):
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", E(t, quote=False))
        return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    out, mode = [], None
    def close():
        nonlocal mode
        if mode:
            out.append({"ul": "</ul>", "ol": "</ol>", "t": "</tbody></table></div>"}[mode])
        mode = None
    for line in text.splitlines():
        if line.startswith("# ") or not line.strip():
            close()
        elif line.startswith("## "):
            close(); out.append(f"<h2>{inl(line[3:])}</h2>")
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if mode != "t":
                close(); mode = "t"
                out.append("<div class='tw'><table><thead><tr>" + "".join(f"<th scope='col'>{inl(c)}</th>" for c in cells) + "</tr></thead><tbody>")
            elif not set("".join(cells)) <= set("-: "):
                out.append("<tr>" + "".join(f"<td>{inl(c)}</td>" for c in cells) + "</tr>")
        elif re.match(r"(- |\d+\. )", line):
            kind = "ul" if line.startswith("- ") else "ol"
            if mode != kind:
                close(); mode = kind; out.append(f"<{kind}>")
            out.append("<li>" + inl(re.sub(r"^(- |\d+\. )", "", line)) + "</li>")
        else:
            close(); out.append(f"<p>{inl(line)}</p>")
    close()
    return "\n".join(out)


log_file = ROOT / "docs/evidence_log.md"
if log_file.exists():
    page("evidence-log.html", "Evidence log", md_page(log_file.read_text(encoding="utf-8")), h1="AI evidence log")
print("built", sorted(p.name for p in SITE.iterdir()))
