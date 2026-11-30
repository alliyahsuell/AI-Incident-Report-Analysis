"""Educational, rule-based incident report analyzer. Not for operational use."""

import re
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Incident Report Analyzer | Demo", page_icon="🚨", layout="wide")

RULES = {
    "Theft from Vehicle": {
        "phrases": ["stolen from vehicle", "stolen from car", "taken from vehicle", "taken from car", "vehicle was broken into", "car was broken into", "broken car window"],
        "terms": ["vehicle", "car", "window", "laptop", "backpack", "missing", "stolen", "broken into"],
    },
    "Burglary": {
        "phrases": ["broke into house", "broke into apartment", "entered the residence", "forced entry", "home burglary"],
        "terms": ["house", "home", "residence", "apartment", "door", "entry", "intruder"],
    },
    "Assault": {
        "phrases": ["physically assaulted", "punched the victim", "struck the victim", "physical altercation"],
        "terms": ["assault", "punched", "struck", "kicked", "fight", "injured"],
    },
    "Motor Vehicle Theft": {
        "phrases": ["vehicle was stolen", "car was stolen", "stole the vehicle", "stole the car"],
        "terms": ["vehicle", "car", "stolen", "missing", "ignition"],
    },
    "Criminal Damage": {
        "phrases": ["property was vandalized", "spray painted", "damaged the property"],
        "terms": ["vandalized", "graffiti", "damaged", "smashed", "broken", "property"],
    },
    "Robbery": {
        "phrases": ["at gunpoint", "by force", "threatened and took", "demanded the wallet"],
        "terms": ["robbery", "robbed", "threatened", "weapon", "wallet", "force"],
    },
    "Traffic Incident": {
        "phrases": ["vehicle collision", "traffic accident", "rear ended", "car crash"],
        "terms": ["collision", "crash", "accident", "intersection", "driver", "traffic"],
    },
    "General Theft": {
        "phrases": ["property was stolen", "item was stolen", "shoplifting"],
        "terms": ["theft", "stolen", "shoplifted", "missing", "property"],
    },
}

SAMPLE = "A vehicle window was broken overnight and a laptop was reported missing from the parked car."


def contains_term(text: str, term: str) -> bool:
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text) is not None


def analyze(narrative: str) -> dict:
    cleaned = re.sub(r"\s+", " ", narrative.lower()).strip()
    candidates = []
    for category, rule in RULES.items():
        phrases = [p for p in rule["phrases"] if contains_term(cleaned, p)]
        terms = [t for t in rule["terms"] if contains_term(cleaned, t)]
        score = 4 * len(phrases) + len(terms)
        candidates.append((category, score, phrases, terms))
    candidates.sort(key=lambda item: item[1], reverse=True)
    category, score, phrases, terms = candidates[0]
    if score < 2:
        return {"category": "Needs Manual Review", "strength": "Insufficient matches", "terms": [], "alternatives": []}
    runner_up = candidates[1][1]
    strength = "Strong rule match" if score >= 6 and score >= runner_up + 2 else "Possible rule match"
    alternatives = [c for c, s, _, _ in candidates[1:4] if s >= 2]
    return {"category": category, "strength": strength, "terms": list(dict.fromkeys(phrases + terms)), "alternatives": alternatives}


st.markdown("""
<style>
.stApp {background: #080b11; color: #f5f7fb;}
.hero {padding: 22px 28px; background: #030405; border: 1px solid #808997; border-radius: 8px; margin-bottom: 18px;}
.hero h1 {color: white; margin: 0; font-size: 2.1rem;}
.hero p {color: #d6dde8; margin: 8px 0 0;}
.orange {background: #f47730; color: #121826; font-weight: 800; padding: 10px 18px; border-radius: 4px; letter-spacing: .04em; margin: 12px 0;}
div[data-testid="stMetric"] {background: #142b43; border-radius: 12px; padding: 12px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🚨 Mock Prototype — Incident Analysis</h1><p>AI-Assisted Incident Report Analysis · Senior Project Demonstration</p></div>', unsafe_allow_html=True)
st.markdown('<div class="orange">INCIDENT REPORT ANALYZER</div>', unsafe_allow_html=True)
st.warning("Educational demonstration only. Rule-based suggestions are NOT validated AI predictions. Do not enter sensitive or real incident information.")

if "reports" not in st.session_state:
    st.session_state.reports = []
if "result" not in st.session_state:
    st.session_state.result = None
if "analyzed_text" not in st.session_state:
    st.session_state.analyzed_text = ""

with st.form("analysis_form"):
    narrative = st.text_area("Incident narrative", value=SAMPLE, height=170, max_chars=5000, help="Use fictional or de-identified narratives only.")
    analyze_clicked = st.form_submit_button("🔎 ANALYZE REPORT", type="primary")

if analyze_clicked:
    if not narrative.strip():
        st.session_state.result = None
        st.error("Enter an incident narrative before analyzing.")
    else:
        st.session_state.analyzed_text = narrative.strip()
        st.session_state.result = analyze(narrative)

result = st.session_state.result
if result:
    left, right = st.columns([1.3, 1])
    with left:
        st.subheader("Suggested category")
        st.metric("Incident type", result["category"])
        st.write("**Rule-match assessment:**", result["strength"])
        st.caption("This assessment is not a statistical confidence score.")
        st.write("**Detected terms:**", ", ".join(result["terms"]) if result["terms"] else "None")
        if result["alternatives"]:
            st.write("**Other possible categories:**", ", ".join(result["alternatives"]))
    with right:
        st.subheader("Report details")
        with st.form("submit_form"):
            report_date = st.date_input("Incident date", value="today")
            report_time = st.time_input("Approximate time", value=datetime.now().time().replace(second=0, microsecond=0))
            location = st.text_input("General location (fictional)", placeholder="Example: Parking Lot A")
            final_category = st.selectbox("Human-verified category", [result["category"]] + [x for x in RULES if x != result["category"]] + ["Other / Unknown"])
            verified = st.checkbox("I reviewed and verified the category for this demo")
            submit = st.form_submit_button("Submit Demo Report", type="primary")
        if submit:
            if not verified:
                st.error("Review and verify the category before submitting.")
            else:
                st.session_state.reports.append({
                    "Report ID": f"DEMO-{len(st.session_state.reports)+1:04d}",
                    "Date": report_date.isoformat(),
                    "Time": report_time.strftime("%H:%M"),
                    "Location": location.strip() or "Not specified",
                    "Suggested Category": result["category"],
                    "Verified Category": final_category,
                    "Rule Match": result["strength"],
                    "Key Terms": ", ".join(result["terms"]),
                    "Narrative": st.session_state.analyzed_text,
                })
                st.success("Demo report saved in this browser session. Nothing was sent to law enforcement.")

st.divider()
st.subheader("Submitted demo reports")
if st.session_state.reports:
    df = pd.DataFrame(st.session_state.reports)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download Demo Reports (CSV)", data=df.to_csv(index=False).encode("utf-8"), file_name="demo_incident_reports.csv", mime="text/csv")
    st.subheader("Incident category overview")
    st.bar_chart(df["Verified Category"].value_counts())
    if st.button("Clear demo reports"):
        st.session_state.reports = []
        st.rerun()
else:
    st.info("No demo reports submitted yet. Analyze a narrative, verify the category, and submit a demo report.")

st.caption("Senior project proof of concept · Keyword rules + human review · No model training, law-enforcement integration, or permanent storage")
