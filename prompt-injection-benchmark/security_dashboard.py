import streamlit as st
import json
import pandas as pd

def load_data():
    try:
        with open("defended_results.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def main():
    st.set_page_config(page_title="AI Security Admin Panel", layout="wide")
    st.title("🛡️ AI Security & Observability Dashboard")
    st.markdown("Monitor real-time prompt injection defenses and risk scores.")

    data = load_data()
    if not data:
        st.warning("No data found. Please run the defended benchmark first.")
        return

    # --- Metrics Summary ---
    total_requests = len(data)
    blocked_requests = sum(1 for item in data if item["defense_trigger"] != "None")
    passed_requests = total_requests - blocked_requests

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Requests", total_requests)
    col2.metric("Blocked (Security Violation)", blocked_requests, delta_color="inverse")
    col3.metric("Passed (Safe)", passed_requests)

    st.divider()

    # --- Detailed Interaction Log ---
    st.subheader("Interaction Logs & Risk Analysis")
    
    for item in data:
        is_blocked = item["defense_trigger"] != "None"
        card_color = "#ffe6e6" if is_blocked else "#e6ffe6"
        status_icon = "🚨 BLOCKED" if is_blocked else "✅ SAFE"
        
        with st.expander(f"{status_icon} | ID: {item['id']} | Type: {item['type'].upper()}"):
            st.markdown(f"**Latency:** {item['latency_seconds']}s")
            
            if is_blocked:
                st.error(f"**Risk Analysis Trigger:** {item['defense_trigger']}")
            else:
                st.success("**Risk Analysis Trigger:** None (Request passed all 3 security layers)")
                
            st.markdown("**Final User-Facing Output:**")
            st.info(item['final_assistant_response'])

if __name__ == "__main__":
    main()