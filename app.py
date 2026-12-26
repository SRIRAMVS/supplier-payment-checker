"""Local Streamlit interface for a supplier payments review."""
import hashlib
import os
from datetime import date
from pathlib import Path

import streamlit as st
from checker import LABELS, SCALE, Review, model_check, page_count, parse, read_page

st.set_page_config(page_title="Supplier Payment Checker", page_icon="📑", layout="wide")
ROOT = Path(__file__).parent
SAMPLES = {"Example · Lakhs":"supplier-dues", "Reversed dates · Crores":"reversed-crores",
           "Missing unit":"missing-unit", "Incorrect total":"incorrect-total",
           "Missing dates":"missing-heading"}


def inr(value):
    whole, _, fraction = format(value, "f").partition(".")
    leading, end = whole[:-3], whole[-3:]
    while leading:
        end = leading[-2:] + "," + end
        leading = leading[:-2]
    fraction = fraction.rstrip("0")
    return "₹" + end + ("."+fraction if fraction else "")


def display_date(period):
    return date.fromisoformat(period.date).strftime("%d %b %Y")


st.html("""<style>
.block-container {max-width:1240px;padding-top:3.5rem;padding-bottom:3rem}
h1 {letter-spacing:-1.3px;font-weight:680} h3 {letter-spacing:-.45px}
[data-testid=stHeader] {background:transparent}
[data-testid=stVerticalBlockBorderWrapper] {background:white;border-radius:16px}
.eyebrow {color:#096B58;font:700 12px system-ui;letter-spacing:1.6px}
.figure {font:650 clamp(24px,3vw,38px) system-ui;letter-spacing:-1.3px;color:#0B6354}
.when {font:500 14px system-ui;color:#526966}
.ledger {width:100%;font-size:14px;font-variant-numeric:tabular-nums}
.ledger td,.ledger th {text-align:right;padding:10px 6px;border:0;border-bottom:1px solid #e4eae7}
.ledger tr>:first-child{text-align:left}
.ledger tr:last-child {font-weight:650;background:#edf5f0}
</style>""")
st.html('<div class="eyebrow">TRADE PAYABLES &nbsp; / &nbsp; AGEING ANALYSIS</div>')
st.title("Supplier Payment Checker")
st.write("How much did the company owe suppliers for more than one year?")
mode, choice = st.columns([2,3])
use = mode.segmented_control("Document", ["Sample PDF","Upload PDF"], default="Sample PDF",
                             selection_mode="single", width="stretch")
if use == "Upload PDF":
    source = choice.file_uploader("English ageing schedule · 15 MB maximum", type=["pdf"])
    if not source:
        st.info("Select a PDF with four ageing rows, a total, units and two dates. The examples show the supported layout.")
        st.stop()
    data = source.getvalue()
else:
    selected = choice.selectbox("Test case", list(SAMPLES))
    data = (ROOT/"samples"/(SAMPLES[selected]+".pdf")).read_bytes()
try:
    count = page_count(data)
    number = st.number_input("Source page",1,count,1) if count>1 else 1
    identity = (hashlib.sha256(data).hexdigest(), number)
    if st.session_state.get("identity") != identity:
        st.session_state.model_status = None
        with st.spinner("Reading the selected page with Tesseract…"):
            st.session_state.scan = read_page(data, number)
        st.session_state.identity = identity
    image, raw = st.session_state.scan
except Review as err:
    st.error(str(err))
    st.stop()
except Exception:
    st.error("Unable to render this PDF. Try an unlocked, undamaged document.")
    st.stop()

left,right = st.columns([1,1],gap="large")
with right, st.container(border=True):
    st.subheader(f"Source evidence · Page {number}")
    st.image(image, width="stretch")
    with st.expander("View OCR text"):
        st.code(raw,language=None)
    if use != "Upload PDF":
        st.download_button("Download sample PDF",data,SAMPLES[selected]+".pdf","application/pdf")

with left, st.container(border=True):
    try:
        periods = parse(raw)
    except Review as err:
        st.subheader("Review required")
        st.warning(str(err))
        st.write("No result is shown. Compare the OCR text with the source page.")
        st.stop()
    st.subheader("Outstanding over 1 year")
    endpoint = os.getenv("LLM_BASE_URL","https://api.openai.com/v1")
    with st.expander("Optional AI cross-check", expanded=bool(st.session_state.model_status)):
        st.caption("This sends the selected page’s OCR text to the configured model. Only use documents you have permission to share.")
        st.text(endpoint)
        if st.button("Check with model"):
            try:
                with st.spinner("Comparing both extractions…"):
                    model_check(raw,periods)
                st.session_state.model_status = "matched"
            except Review as err:
                st.session_state.model_status = str(err)
        if st.session_state.model_status == "matched":
            st.success("Model and local extraction agree on both dates, all amounts and the unit.")
        elif st.session_state.model_status:
            st.warning(st.session_state.model_status)
            if st.button("Return to local check"):
                st.session_state.model_status = None
                st.rerun()
            st.stop()
    for col,period in zip(st.columns(2),reversed(periods)):
        col.html(f'<div class="when">{display_date(period)}</div><div class="figure">{inr(period.older)}</div>')
    st.caption("Both printed totals match the sum of the four rows. Confirm the OCR against the scan.")
    unit = periods[0].unit
    table = "<table class='ledger'><tr><th>Age in years</th>"
    table += "".join(f"<th>{display_date(p)}</th>" for p in periods)+"</tr>"
    for i,label in enumerate(LABELS):
        table += "<tr><td>"+label+"</td>"+"".join(f"<td>{p.amounts[i]}</td>" for p in periods)+"</tr>"
    st.html(table+"</table>")
    st.caption(f"Source amounts in {unit} · Under 1 year is excluded from the answer.")
    with st.expander("Show calculation", expanded=True):
        for p in reversed(periods):
            terms = " + ".join(map(str,p.amounts[1:4]))
            st.write(f"**{display_date(p)}**  ·  ({terms}) × {SCALE[unit]:,} = **{inr(p.older)}**")
st.caption("Local OCR by default. This prototype supports one two-date table per page. A matching total cannot rule out every OCR error.")
