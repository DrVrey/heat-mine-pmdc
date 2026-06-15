import streamlit as st
import pandas as pd
import numpy as np
import re
import time
import json
import threading
import queue
from datetime import datetime

st.set_page_config(page_title="Heat Mine + Micro‑PMDC", page_icon="🔥", layout="wide")

# ---------- Sidebar Navigation ----------
st.sidebar.title("⚡ Heat Mine")
page = st.sidebar.radio(
    "Navigate",
    ["🔥 Problem", "💡 Thermo‑Galvanic", "♻️ Circular Economy", "📊 Heat Calculator", "📦 Micro‑PMDC Simulation", "📄 Research & Contact"]
)

# ========================= HEAT MINE PAGES =========================
if page == "🔥 Problem":
    st.title("🔥 The Invisible Energy Crisis")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Global electricity used by data centers", "1.5%", delta="and growing")
        st.metric("… of which is spent on cooling", "~50%", delta="literally throwing heat away")
    with col2:
        st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/0/09/Datacenter_in_Clondalkin_%28cropped%29.jpg/800px-Datacenter_in_Clondalkin_%28cropped%29.jpg", caption="Data center exhaust – constant waste heat")
    st.markdown("""
    **Every email, AI query, or stream** generates heat. Today we pay billions to blow that heat away.  
    But that 'waste' is **digital gold** – a low‑grade heat source (38‑47°C) that flows 24/7/365.
    """)

elif page == "💡 Thermo‑Galvanic":
    st.title("💡 Thermo‑Galvanic Cells: Heat → Electricity")
    st.markdown("""
    Unlike traditional thermoelectrics, **thermo‑galvanic cells** use a redox reaction in a liquid/gel electrolyte.  
    They are:
    - **Silent** – no moving parts  
    - **Durable** – run 24/7 for years  
    - **Optimised for low‑grade heat** (38‑47°C) – exactly what data centers produce.
    """)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("How it works")
        st.markdown("""
        1. One side touches the **hot exhaust** (data center vent).  
        2. The other side stays at **room temperature**.  
        3. The temperature difference drives an electrochemical reaction → DC current.
        """)
    with col2:
        st.subheader("Key metric: Seebeck coefficient")
        st.latex(r"S = \frac{\Delta V}{\Delta T} \quad (\text{mV/K})")
        st.markdown("""
        - Standard ferro/ferricyanide: **~1.4 mV/K**  
        - Enhanced with additives: **up to 4.2 mV/K**  
        - Our proprietary amalgam electrodes: **target 2.5‑3.5 mV/K**
        """)
    st.info("Your own research shows that copper‑enriched recycled amalgam provides a high‑conductivity, corrosion‑resistant electrode – perfect for these cells.")

elif page == "♻️ Circular Economy":
    st.title("♻️ From Hazardous Waste to Energy Hardware")
    st.markdown("**We get *paid* to take waste, then turn it into energy‑harvesting cells.**")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 🦷 Dental amalgam scrap")
        st.markdown("Dental clinics pay for safe disposal. We recover mercury/silver/tin.")
    with col2:
        st.markdown("#### ⛏️ South African mining legacy")
        st.markdown("Gold mines used mercury amalgamation. Remediation is paid – we turn tailings into electrodes.")
    with col3:
        st.markdown("#### 🔧 Copper addition (12‑30% Cu)")
        st.markdown("Adding **12‑30% copper** eliminates the corrosive γ2 phase, improves conductivity, and creates stable electrodes.")
    st.success("**Two revenue streams:** disposal fees + selling energy cells. Negative‑cost raw material.")

elif page == "📊 Heat Calculator":
    st.title("📊 How much power can you harvest?")
    st.markdown("Estimate electrical output from a data center exhaust vent using thermo‑galvanic cells.")
    col1, col2 = st.columns(2)
    with col1:
        exhaust_temp = st.slider("Exhaust air temperature (°C)", 35.0, 55.0, 42.0, 0.5)
        ambient_temp = st.slider("Ambient room temperature (°C)", 18.0, 30.0, 24.0, 0.5)
        airflow = st.number_input("Airflow (m³/h)", min_value=100, max_value=10000, value=1000, step=100)
    with col2:
        st.markdown("#### Cell performance assumptions")
        st.markdown("- Seebeck coefficient: **2.8 mV/K** (amalgam‑based)")
        st.markdown("- Heat exchanger efficiency: **40%**")
        st.markdown("- Conversion efficiency: **2‑5%** of thermal power")

    delta_T = exhaust_temp - ambient_temp
    if delta_T <= 0:
        st.error("Exhaust temperature must be higher than ambient to generate power.")
    else:
        cp_air = 1005
        rho_air = 1.2
        mass_flow = airflow * rho_air / 3600
        thermal_power = mass_flow * cp_air * delta_T
        conversion = 0.03 * (delta_T / 20.0)
        conversion = min(conversion, 0.08)
        electrical_power = thermal_power * conversion
        st.success(f"### Estimated electrical power: **{electrical_power:.1f} watts**")
        st.caption(f"ΔT = {delta_T:.1f}°C, {airflow} m³/h, {conversion*100:.1f}% conversion.")
        annual_kwh = electrical_power * 24 * 365 / 1000
        st.metric("Annual energy per vent", f"{annual_kwh:.0f} kWh", delta="enough to power a small server")
        st.markdown("---")
        st.markdown("**Note:** A single data center hall has dozens of vents. A drone swarm could tap them all.")

# ========================= MICRO-PMDC SIMULATION PAGE =========================
elif page == "📦 Micro‑PMDC Simulation":
    st.title("📦 Micro‑PMDC Simulator")
    st.markdown("**Virtual Prefabricated Modular Data Centers** – scale, isolate, and recover like a federal AI workload.")
    st.caption("Simulation only (no root/namespaces required) – demonstrates the same behaviour: parallel processing, surge scaling, crash recovery, and checkpoints.")

    # ---------- Initialise session state ----------
    if "pmdc_running" not in st.session_state:
        st.session_state.pmdc_running = False
        st.session_state.pmdc_threads = []
        st.session_state.work_queue = queue.Queue()
        st.session_state.results = []
        st.session_state.checkpoint = set()
        st.session_state.logs = []
        st.session_state.next_pmdc_id = 1
        st.session_state.stop_event = threading.Event()

    # Helper functions
    def redact_doc(text):
        text = re.sub(r'\d{3}-\d{2}-\d{4}', '[SSN]', text)
        text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL]', text)
        return text

    def pmdc_worker(pmdc_id, work_q, results_list, ckpt_set, log_list, stop_ev):
        log_list.append(f"[PMDC-{pmdc_id}] Started")
        processed = 0
        while not stop_ev.is_set():
            try:
                doc = work_q.get(timeout=0.5)
                if doc is None:
                    break
                if doc['id'] in ckpt_set:
                    continue
                redacted = redact_doc(doc['text'])
                time.sleep(random.uniform(0.01, 0.03))
                processed += 1
                ckpt_set.add(doc['id'])
                results_list.append({"pmdc_id": pmdc_id, "doc_id": doc['id'], "time": datetime.now().strftime("%H:%M:%S")})
                if processed % 10 == 0:
                    log_list.append(f"[PMDC-{pmdc_id}] Processed {processed} docs")
            except queue.Empty:
                continue
        log_list.append(f"[PMDC-{pmdc_id}] Stopped. Total: {processed}")

    # ---------- Sidebar controls for simulation ----------
    with st.sidebar:
        st.markdown("---")
        st.subheader("📦 PMDC Simulation Controls")
        num_pmdcs = st.number_input("Initial PMDCs", min_value=1, max_value=10, value=4, key="pmdc_init")
        total_docs = st.number_input("Total documents", min_value=50, max_value=2000, value=500, key="pmdc_total")
        surge_threshold = st.number_input("Surge threshold (pending docs)", value=50, key="pmdc_surge")
        surge_extra = st.number_input("Extra PMDCs on surge", value=2, key="pmdc_extra")
        inject_crash = st.checkbox("Simulate random PMDC crash after 15s", key="pmdc_crash")
        
        col_start, col_stop = st.columns(2)
        with col_start:
            if st.button("▶️ Start Simulation"):
                # Reset everything
                st.session_state.pmdc_running = True
                st.session_state.pmdc_threads = []
                st.session_state.work_queue = queue.Queue()
                st.session_state.results = []
                st.session_state.checkpoint = set()
                st.session_state.logs = []
                st.session_state.next_pmdc_id = 1
                st.session_state.stop_event.clear()
                
                # Generate docs
                for i in range(total_docs):
                    st.session_state.work_queue.put({
                        "id": i,
                        "text": f"Patient: John Doe SSN: 123-45-6789 Email: john@example.com Record {i}"
                    })
                st.session_state.logs.append(f"📥 Loaded {total_docs} documents")
                
                # Launch initial PMDCs
                for _ in range(num_pmdcs):
                    pid = st.session_state.next_pmdc_id
                    st.session_state.next_pmdc_id += 1
                    t = threading.Thread(target=pmdc_worker, args=(
                        pid, st.session_state.work_queue, st.session_state.results,
                        st.session_state.checkpoint, st.session_state.logs, st.session_state.stop_event
                    ))
                    t.daemon = True
                    t.start()
                    st.session_state.pmdc_threads.append({"id": pid, "thread": t})
                    st.session_state.logs.append(f"✅ PMDC-{pid} launched")
                
                # Surge & crash monitor
                def monitor():
                    extra_added = False
                    crash_injected = False
                    start_time = time.time()
                    while st.session_state.pmdc_running and (st.session_state.work_queue.qsize() > 0 or any(t["thread"].is_alive() for t in st.session_state.pmdc_threads)):
                        pending = st.session_state.work_queue.qsize()
                        # Surge detection
                        if pending > surge_threshold and not extra_added:
                            st.session_state.logs.append(f"⚠️ Surge detected: {pending} pending docs. Adding {surge_extra} PMDCs")
                            for _ in range(surge_extra):
                                pid = st.session_state.next_pmdc_id
                                st.session_state.next_pmdc_id += 1
                                t = threading.Thread(target=pmdc_worker, args=(
                                    pid, st.session_state.work_queue, st.session_state.results,
                                    st.session_state.checkpoint, st.session_state.logs, st.session_state.stop_event
                                ))
                                t.daemon = True
                                t.start()
                                st.session_state.pmdc_threads.append({"id": pid, "thread": t})
                                st.session_state.logs.append(f"✅ PMDC-{pid} launched (surge)")
                            extra_added = True
                        
                        # Crash injection
                        if inject_crash and not crash_injected and time.time() - start_time > 15:
                            if len(st.session_state.pmdc_threads) > 1:
                                crashed = st.session_state.pmdc_threads.pop(0)
                                st.session_state.logs.append(f"💥 Simulating crash of PMDC-{crashed['id']}")
                                # Spawn replacement (checkpoint recovery)
                                pid = st.session_state.next_pmdc_id
                                st.session_state.next_pmdc_id += 1
                                new_t = threading.Thread(target=pmdc_worker, args=(
                                    pid, st.session_state.work_queue, st.session_state.results,
                                    st.session_state.checkpoint, st.session_state.logs, st.session_state.stop_event
                                ))
                                new_t.daemon = True
                                new_t.start()
                                st.session_state.pmdc_threads.append({"id": pid, "thread": new_t})
                                st.session_state.logs.append(f"🔄 Replacement PMDC-{pid} launched (checkpoint recovery)")
                            crash_injected = True
                        
                        time.sleep(1)
                    st.session_state.logs.append("🏁 Simulation finished.")
                    st.session_state.pmdc_running = False
                
                threading.Thread(target=monitor, daemon=True).start()
        
        with col_stop:
            if st.button("⏹️ Stop Simulation"):
                st.session_state.pmdc_running = False
                st.session_state.stop_event.set()
                st.session_state.logs.append("🛑 Manual stop")

    # ---------- Main simulation display ----------
    if st.session_state.pmdc_running or st.session_state.results:
        # Auto-refresh
        placeholder_metrics = st.empty()
        placeholder_logs = st.empty()
        placeholder_results = st.empty()
        
        # We'll update in a loop using a temporary rerun trick
        # Because Streamlit doesn't support continuous background updates, we use a simple while loop with time.sleep and st.rerun()
        # But that blocks. Instead, we'll just show static metrics and let user manually refresh? Better to use st.empty() and rerun every second.
        # Since we can't run a blocking loop, we'll use a refresh button or just show current state and let user click "Refresh".
        # For simplicity, we'll display current state and provide a "Refresh" button.
        if st.button("🔄 Refresh simulation status"):
            st.rerun()
        
        pending = st.session_state.work_queue.qsize() if hasattr(st.session_state, 'work_queue') else 0
        processed = len(st.session_state.results)
        active = len([t for t in st.session_state.pmdc_threads if t["thread"].is_alive()])
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Pending documents", pending, delta=f"{processed}/{total_docs} processed")
        col2.metric("Active PMDCs", active)
        col3.metric("Total processed", processed)
        
        st.subheader("📋 Activity log (last 20 lines)")
        log_text = "\n".join(st.session_state.logs[-20:])
        st.text_area("Log", log_text, height=200)
        
        st.subheader("📊 Recent results")
        if st.session_state.results:
            df = pd.DataFrame(st.session_state.results[-20:])
            st.dataframe(df)
        else:
            st.info("No results yet.")
        
        if not st.session_state.pmdc_running and processed >= total_docs:
            st.success("✅ Simulation completed successfully!")
    else:
        st.info("Simulation not running. Configure settings in the sidebar and click 'Start Simulation'.")

    st.caption("💡 This simulation demonstrates the core micro‑PMDC concepts: parallel processing, automatic scaling under load, and crash recovery via checkpoints. The real production version uses Linux cgroups and namespaces for full isolation.")

# ========================= RESEARCH & CONTACT PAGE =========================
elif page == "📄 Research & Contact":
    st.title("📄 Full Literature Review & Investor Contact")
    st.markdown("Download the complete research paper on **Optimal Free Copper Addition to Recycled Dental Amalgam**.")
    
    pdf_path = "copper_amalgam_review.pdf"
    try:
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        st.download_button(
            label="📥 Download PDF (copper amalgam review)",
            data=pdf_bytes,
            file_name="copper_amalgam_review.pdf",
            mime="application/pdf"
        )
    except FileNotFoundError:
        st.warning("PDF file not found. Please upload `copper_amalgam_review.pdf` to the same GitHub repository.")
        st.markdown("""
        **How to add the PDF:**  
        1. In your GitHub repo, tap **Add file** → **Upload files**.  
        2. Select the PDF from your phone.  
        3. Commit the change.  
        4. Reload this page.
        """)
    
    st.markdown("---")
    st.subheader("📧 Interested in investing or piloting?")
    with st.form("contact_form"):
        name = st.text_input("Name")
        email = st.text_input("Email")
        message = st.text_area("Message", height=100)
        submitted = st.form_submit_button("Send")
        if submitted:
            st.success("Demo message sent (in production, this would email you).")
            st.info("Replace with your own FormSubmit endpoint: https://formsubmit.co/your@email.com")
    
    st.caption("© 2026 Data Center Heat Mine – turning waste into watts")

# ---------- Sidebar footer ----------
st.sidebar.markdown("---")
st.sidebar.caption("🔥 Heat Mine + 📦 Micro‑PMDC | Zero‑capital deployment")
