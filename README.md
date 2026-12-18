# 🛡️ Incident Memory Copilot

An AI-powered IT incident response assistant that uses Hindsight long-term memory to learn from previous incidents and help engineers investigate recurring problems.

## 💡 The Problem

IT teams often troubleshoot similar application, server, and database failures repeatedly. Previous incident reports and resolutions can be difficult to find, causing wasted time and repeated mistakes.

## 🚀 Our Solution

Incident Memory Copilot uses Hindsight to retain and recall previous incident knowledge.

It can:
- Analyze new IT incidents.
- Retrieve relevant previous incidents from Hindsight.
- Use a local AI model to generate investigation suggestions.
- Save verified root causes and resolutions.
- Help engineers reuse lessons from previous incidents.

## 🧠 Technology Stack

- Python
- Hindsight – long-term agent memory
- Ollama – local AI inference
- Qwen 2.5 (7B)
- Streamlit – user interface

## ⚙️ Project Workflow

1. Engineer describes a new incident.
2. Hindsight searches for relevant past incidents.
3. The local AI model analyzes the incident using retrieved memories.
4. The engineer reviews and verifies the recommendations.
5. Verified resolutions are saved to Hindsight for future use.

## 🔒 Human Verification

The application provides recommendations only. Engineers must verify the cause and proposed actions before making changes to production systems.

## 🖥️ Running the Project

Requirements:
- Python
- Ollama
- Qwen 2.5 7B model
- A running local Hindsight API server

Install Python dependencies:

```bash
pip install streamlit requests hindsight-client
