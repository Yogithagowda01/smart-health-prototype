# Smart Health District Command Center
An AI-powered serverless healthcare logistics platform optimizing regional public health infrastructure dynamically.

## 🔗 Live Application URL
👉 [PASTE_YOUR_STREAMLIT_LIVE_APP_URL_HERE]

## 🏗️ Core Architecture Overview
The platform decouples real-time data ingestion from contextual logic execution:
1. **Data Warehouse Layer:** Implemented on a **Google BigQuery** data lake tracking clinic supply metrics, baseline safe capacities, and utilization rates across geographic nodes.
2. **Analytical Engine Layer:** A **Streamlit** enterprise matrix interface rendering descriptive data, interactive geospatial map distributions via **Plotly**, and depletion runtimes.
3. **Cognitive Optimization Layer:** Core telemetry payloads are dispatched to **Gemini 2.5 Flash** using advanced structural schema guardrails. The AI computes localized supply reallocations based on spatial proximities and usage velocity without manual routing definitions.

## 🌟 Advanced Production Features
* **Live Crisis & Outbreak Simulation Matrix:** Administrators can actively inject localized patient surges into any specific health facility node via an active slider controller to evaluate how the Gemini cognitive layer recalculates regional logistical responses in real time.
* **Geospatial Proximity Traversal Mapping:** Interactive map layouts detailing operational statuses across Andhra Pradesh clusters using actual latitude and longitude parameters.
* **Predictive Run Time Forecasting:** Programmatic evaluation indices identifying supply depletion state horizons before stockouts interrupt public healthcare pipelines.

## 🛠️ Infrastructure Build Guide
Ensure you have certified Google Cloud SDK bindings configured on your deployment framework:
```bash
pip install -r requirements.txt
gcloud auth application-default login
streamlit run app.py
