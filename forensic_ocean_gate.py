import streamlit as st
import pandas as pd
from datetime import datetime
from docx import Document
from io import BytesIO

# --- 1. PAGE SETUP ---
st.set_page_config(page_title="NIMASA Ocean-Gate: Forensic Gateway", layout="wide")

# Initialize the internal database if it doesn't exist
if 'vessel_db' not in st.session_state:
    st.session_state.vessel_db = []

# --- 2. DOCUMENT GENERATOR ---
def generate_forensic_brief(v):
    doc = Document()
    doc.add_heading('NIMASA ISPS-SHIP UNIT: FORENSIC AUDIT', 0)
    doc.add_heading('Statutory Compliance Summary', level=1)
    doc.add_paragraph(f"Vessel: {v['vessel']} | IMO: {v['imo']}")
    doc.add_paragraph(f"Lead Time: {v['lead_hrs']:.1f} hours")
    doc.add_paragraph(f"Penalty Status: {'N300,000 Fine Applicable (Part VIII/8)' if v['lead_hrs'] < 72 else 'Compliant'}")
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# --- 3. SIDEBAR NAVIGATION ---
st.sidebar.title("🛡️ Ocean-Gate Control")
# This is the toggle you need to use to switch between the form and the dashboard
mode = st.sidebar.radio("Navigate To:", ["1. Shipowner/Agent Entry Portal", "2. NIMASA Command Center"])

st.sidebar.divider()
if st.sidebar.button("Clear Database / New Session"):
    st.session_state.vessel_db = []
    st.rerun()

# =========================================================
# INTERFACE 1: THE SHIPOWNER FORM
# =========================================================
if mode == "1. Shipowner/Agent Entry Portal":
    st.header("📤 Pre-Arrival Information (PAI) Statutory Filing")
    st.markdown("#### In accordance with SOLAS XI-2/9 and NIMASA ISPS Regulations 2014")

    with st.form("forensic_pai_form", clear_on_submit=True):
        # Section A: Identity
        st.subheader("Section A: Vessel & Agency Identity")
        c1, c2, c3 = st.columns(3)
        with c1:
            v_name = st.text_input("Vessel Name", value="MV THOR CHAICHANA")
            imo = st.text_input("IMO Number", value="9638501")
        with c2:
            agent_name = st.text_input("Shipping Agent Name")
            agent_contact = st.text_input("Agent Email/Phone")
        with c3:
            sso_phone = st.text_input("SSO Satellite Number")
            v_pos = st.text_input("Vessel Location at Submission")

        # Section B: Voyage & Cargo
        st.subheader("Section B: Voyage & Cargo Particulars")
        c4, c5, c6 = st.columns(3)
        with c4:
            eta = st.datetime_input("Expected Arrival Time (ETA)")
        with c5:
            terminal = st.selectbox("Assign Terminal", ["ECM Calabar", "Five Star Lagos", "Onne", "PTML"])
        with c6:
            cargo_desc = st.text_input("Cargo Description", value="Wheat in Bulk")
            cargo_qty = st.number_input("Cargo Quantity (MT)", value=10000.0)

        # Section C: Security certification
        st.subheader("Section C: Security Certification")
        c7, c8, c9 = st.columns(3)
        with c7:
            issc = st.selectbox("ISSC Status", ["Valid", "Expired", "Interim"])
        with c8:
            ssp = st.radio("SSP on Board?", ["Yes", "No"])
        with c9:
            issuing_govt = st.text_input("Issuing Country (Flag Administration)")

        # Section D: History
        st.subheader("Section D: STS & Port History")
        sts = st.text_area("STS History (Last 10 transfers/Proposed)", placeholder="Date, Vessel, Location, Cargo")
        ports = st.text_area("Last 10 Ports of Call (Mandatory)", value="1. Tincan NG\n2. Durban SA\n3. Kismayo SO")
        
        # Section E: Crew
        st.subheader("Section E: Crew Manifest")
        crew_summ = st.text_area("Crew List Summary (Total/Nationalities)")
        fal5 = st.file_uploader("Upload FAL Form 5 (Crew List)", type=['pdf'])

        if st.form_submit_button("SUBMIT STATUTORY FILING"):
            sub_time = datetime.now()
            lead = (eta - sub_time).total_seconds() / 3600
            st.session_state.vessel_db.append({
                "vessel": v_name, "imo": imo, "eta": eta, "sub_time": sub_time,
                "lead_hrs": lead, "terminal": terminal, "sso_phone": sso_phone,
                "location": v_pos, "cargo_desc": cargo_desc, "cargo_qty": cargo_qty,
                "issc": issc, "ssp": ssp, "issuing_govt": issuing_govt,
                "sts_history": sts, "history": ports, "crew": crew_summ
            })
            st.success("PAI Successfully Logged. Switch to 'NIMASA Command Center' to view.")

# =========================================================
# INTERFACE 2: THE COMMAND CENTER (YOUR SCREENSHOT VIEW)
# =========================================================
elif mode == "2. NIMASA Command Center":
    st.header("🛡️ ISPS Forensic Command Dashboard")
    
    if not st.session_state.vessel_db:
        st.warning("No filings pending. Go to 'Shipowner Portal' in the sidebar to enter vessel data.")
    else:
        for v in st.session_state.vessel_db:
            with st.expander(f"AUDIT: {v['vessel']} (Terminal: {v['terminal']})", expanded=True):
                st.write(f"*Agent:* {v['sso_phone']} | *Position:* {v['location']}")
                
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("PAI Lead Time", f"{v['lead_hrs']:.1f} hrs")
                    if v['lead_hrs'] < 72:
                        st.error("🚩 72HR BREACH: Part VIII/8")
                        st.write("Penalty: N300,000 (Joint Liability)")
                with c2:
                    st.write("*Security Vetting*")
                    st.write(f"SSP: {v['ssp']} | ISSC: {v['issc']}")
                    if "Kismayo" in v['history']: st.error("🚩 HIGH RISK PORT DETECTED")
                with c3:
                    st.write("*Cargo Oversight*")
                    st.write(f"{v['cargo_desc']} ({v['cargo_qty']:,} MT)")

                st.download_button(f"Generate Audit Brief for {v['vessel']}", generate_forensic_brief(v), f"Brief_{v['vessel']}.docx")