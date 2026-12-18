
import streamlit as st
import requests
import re
from hindsight_client import Hindsight

# Configuration
HINDSIGHT_URL = "http://127.0.0.1:8888"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:7b"
BANK_ID = "incident-memory-copilot"

st.set_page_config(
    page_title="Incident Memory Copilot",
    page_icon="🛡️",
    layout="wide"
)

if "incident_history" not in st.session_state:
    st.session_state.incident_history = []

st.title("🛡️ Incident Memory Copilot")
st.caption("AI-powered incident response with long-term memory")

# Sidebar
with st.sidebar:
    st.header("System Status")
    st.success("Local AI: Qwen 2.5")
    st.success("Memory: Hindsight")
    st.success("Interface: Streamlit")
    st.divider()
    st.metric("Incidents analyzed", len(st.session_state.incident_history))
    st.caption("Human verification is required before taking action.")

# Dashboard
tab1, tab2, tab3 = st.tabs([
    "🔍 Analyze Incident",
    "📝 Save Resolution",
    "📚 Incident History"
])

with tab1:
    st.header("Investigate a New Incident")

    incident = st.text_area(
        "Describe the current incident",
        placeholder="Example: Production application is experiencing database connection timeouts...",
        height=130,
        key="current_incident"
    )

    if st.button("🔍 Analyze Incident", type="primary"):
        if not incident.strip():
            st.warning("Please describe the incident first.")
        else:
            client = None
            try:
                client = Hindsight(base_url=HINDSIGHT_URL)

                with st.spinner("Searching Hindsight memory..."):
                    memories = client.recall(
                        bank_id=BANK_ID,
                        query=incident
                    )

                    recalled = []
                    seen = set()

                    for memory in memories.results:
                        content = memory.text.strip()
                        normalized = re.sub(
                            r"[^a-z0-9]", "", content.lower()
                        )
                        if content and normalized not in seen:
                            recalled.append(content)
                            seen.add(normalized)

                st.subheader("🧠 Relevant Hindsight Memories")

                if recalled:
                    for item in recalled:
                        st.success(item)
                else:
                    st.info("No matching previous incidents found.")

                memory_context = (
                    "\n\n".join(recalled)
                    if recalled else "No previous incidents found."
                )

                prompt = f"""
You are an IT incident response assistant.

PREVIOUS INCIDENT MEMORIES:
{memory_context}

NEW INCIDENT:
{incident}

Provide:
1. Summary of the current problem.
2. Possible causes.
3. Recommended investigation steps.
4. Relevant lessons from previous incidents.
5. Important precautions.

Only suggest actions for a human engineer to verify.
Never present an unverified cause as confirmed.
"""

                with st.spinner("AI is analyzing the incident..."):
                    response = requests.post(
                        OLLAMA_URL,
                        json={
                            "model": MODEL,
                            "prompt": prompt,
                            "stream": False
                        },
                        timeout=180
                    )
                    response.raise_for_status()
                    analysis = response.json()["response"]

                st.subheader("🤖 AI Incident Analysis")
                st.markdown(analysis)
                st.caption(
                    "Recommendations must be verified by a human engineer."
                )

                st.session_state.incident_history.insert(0, {
                    "incident": incident,
                    "memories": recalled,
                    "analysis": analysis
                })

            except Exception as error:
                st.error(f"Something went wrong: {error}")

            finally:
                if client is not None:
                    client.close()

with tab2:
    st.header("Save a Verified Incident Resolution")
    st.write(
        "Store verified incident knowledge so future investigations "
        "can benefit from it."
    )

    incident_id = st.text_input(
        "Incident ID", placeholder="Example: INC-002"
    )
    problem = st.text_area(
        "Incident description",
        placeholder="Describe the actual problem..."
    )
    root_cause = st.text_area("Verified root cause")
    resolution = st.text_area("Resolution steps")
    outcome = st.text_input(
        "Outcome", placeholder="Example: Service restored"
    )

    if st.button("💾 Save to Hindsight", type="primary"):
        if not all([
            incident_id.strip(),
            problem.strip(),
            root_cause.strip(),
            resolution.strip(),
            outcome.strip()
        ]):
            st.warning("Please complete all fields.")
        else:
            client = None
            try:
                client = Hindsight(base_url=HINDSIGHT_URL)

                report = f"""
Incident ID: {incident_id}
System and Problem: {problem}
Root Cause: {root_cause}
Resolution: {resolution}
Outcome: {outcome}
"""

                with st.spinner("Saving to Hindsight..."):
                    client.retain(
                        bank_id=BANK_ID,
                        content=report,
                        context="Verified IT operations incident report"
                    )

                st.success(
                    f"{incident_id} saved successfully to Hindsight!"
                )

            except Exception as error:
                st.error(f"Could not save incident: {error}")

            finally:
                if client is not None:
                    client.close()

with tab3:
    st.header("📚 Recent Incident History")

    if st.session_state.incident_history:
        for index, item in enumerate(
            st.session_state.incident_history, start=1
        ):
            with st.expander(
                f"Incident {index}: {item['incident'][:70]}"
            ):
                st.markdown("**Original incident**")
                st.write(item["incident"])

                st.markdown("**Retrieved memories**")
                if item["memories"]:
                    for memory in item["memories"]:
                        st.write("• " + memory)
                else:
                    st.info("No previous memories were retrieved.")

                st.markdown("**AI analysis**")
                st.markdown(item["analysis"])
    else:
        st.info(
            "No incidents analyzed in this session yet. "
            "Analyze an incident to build your history."
        )
