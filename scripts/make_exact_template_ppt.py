from pathlib import Path

from pptx import Presentation


TEMPLATE = Path(r"C:\Users\Mani Akhilesh Kumar\Downloads\Telegram Desktop\EDP Project PPT.pptx")
OUTPUT = Path(r"C:\Users\Mani Akhilesh Kumar\Downloads\Codes\Flood_Monitoring_System\Hybrid_AI_Quantum_Flood_Report_Template_Exact.pptx")


SLIDE_DATA = {
    1: {
        "title": "ENGINEERING DEVELOPMENT PROJECT",
        "subtitle": "TOPIC:\nHybrid AI and Quantum-Inspired Real-Time Flood Monitoring and Prediction System using Firebase and React Dashboard",
        "footer": "Name : [Student Name]\nRoll Number : [Roll Number]\nDepartment : Computer Science and Engineering",
    },
    2: {
        "title": "Abstract",
        "body": "This project presents a real-time flood monitoring and prediction framework that integrates Firebase Realtime Database, a React analytics dashboard, and a Python-based hydrological simulator. The system continuously streams sensor-like data including water level, flood probability, predicted level, hybrid risk score, drift, and latency metrics to support time-critical flood awareness. A hybrid prediction mechanism combines classical AI logic with a quantum-inspired amplification component to capture uncertainty-sensitive behavior during nonlinear transitions such as monsoon spikes. The architecture enables low-latency cloud synchronization, interpretable dashboard rendering, and deployment readiness for production extensions using Docker and cloud services.",
    },
    3: {
        "title": "Project Objectives",
        "body": "Develop a real-time flood intelligence pipeline from telemetry generation to visual risk communication.\nDesign a hybrid risk model combining classical flood scoring and quantum-inspired amplification.\nBuild a responsive React dashboard for monitoring status, prediction, drift, and latency observability.\nImplement robust Firebase-based streaming with schema validation and deployment-safe environment controls.",
    },
    4: {
        "title": "Problem Statement",
        "body": "Current Limitation: Traditional flood systems often provide delayed or fragmented updates.\nPrediction Gap: Many dashboards show raw values without uncertainty-aware risk interpretation.\nOperational Risk: Absence of drift and latency visibility can cause false confidence during emergencies.\nNeed: A unified real-time platform for adaptive, interpretable, and cloud-ready flood monitoring.",
    },
    5: {
        "title": "Motivation",
        "body": "Climate and urbanization effects are increasing flood severity and unpredictability.\nDisaster response requires low-latency visibility and early warning confidence.\nModern cloud and AI tooling enables practical full-stack hazard intelligence systems.\nThis project bridges academic innovation and deployment-oriented engineering for resilience.",
    },
    6: {
        "title": "Project Scope",
        "body": "Data Layer: Realtime telemetry path using Firebase Realtime Database (sensors/S001/latest).\nAnalytics Layer: Flood probability, predicted level, hybrid risk, drift monitoring, and latency metrics.\nApplication Layer: React dashboard with monitor, analytics, and interpretation panels.\nDeployment Scope: Firebase Hosting frontend with Docker/Render-ready backend extension architecture.",
    },
    7: {
        "title": "Existing System vs. Proposed System",
        "body": "Existing System: Threshold-only alerts, delayed updates, low interpretability, and limited observability.\nProposed System: Realtime streaming architecture with hybrid AI + quantum-inspired scoring.\nExisting dashboards often miss data-health signals such as drift and latency diagnostics.\nProposed dashboard includes confidence-aware indicators and adaptive risk visibility.",
    },
    8: {
        "title": "System Architecture (The Workflow)",
        "body": "Telemetry Emulation: Python hydrological simulator generates realistic dynamic flood signals.\nRealtime Stream: Structured payload is written to Firebase Realtime Database at fixed intervals.\nDashboard Sync: React listener subscribes to latest path and updates live visual modules.\nDecision Layer: Operators interpret status, probability, hybrid risk, drift, and latency together.",
    },
    9: {
        "title": "Hydrological Sensing Logic",
        "body": "Seasonal Component: Cyclical baseline rainfall behavior is modeled over time windows.\nMonsoon Spikes: Periodic high-intensity rainfall bursts emulate extreme weather transitions.\nDrainage Dynamics: Outflow adapts to water level and rainfall smoothing for realistic lag effects.\nResult: Water-level trajectories reflect plausible rise-fall patterns for predictive testing.",
    },
    10: {
        "title": "AI Brain Part 1 — Classical Risk Engine",
        "body": "Classical Engine computes baseline flood risk from current level, predicted level, and trend.\nSigmoid-based nonlinear transforms keep score bounded and responsive to threshold transitions.\nThis layer provides deterministic stability and interpretable baseline risk behavior.\nOutput serves as the foundational component for hybrid risk fusion.",
    },
    11: {
        "title": "AI Brain Part 2 — Quantum-Inspired Layer",
        "body": "Quantum-inspired component introduces controlled probabilistic amplification/dampening.\nTemporal modulation and trend-sensitive perturbation capture uncertainty during rapid transitions.\nThe approach is classical in execution but inspired by quantum uncertainty modeling concepts.\nIt enriches interpretability without requiring immediate quantum hardware deployment.",
    },
    12: {
        "title": "Digital Signal and Data Smoothing Pipeline",
        "body": "Raw rainfall and dynamic level signals include stochastic noise and burst discontinuities.\nExponential smoothing stabilizes telemetry before risk computation to reduce jitter effects.\nBounded clamps maintain physical plausibility for level and probability outputs.\nThis pipeline improves dashboard readability and model consistency across update cycles.",
    },
    13: {
        "title": "Signal/Data Quality & Drift Logic",
        "body": "Rolling average of hybrid risk forms a baseline for drift comparison.\nDrift value is computed as current hybrid score minus rolling baseline.\nAbsolute drift threshold triggers driftAlert for confidence-aware monitoring.\nThis mechanism highlights model behavior shifts and potential regime transitions.",
    },
    14: {
        "title": "Interactive Dashboard (UI/UX)",
        "body": "Frontend built with React and Vite for modular, responsive realtime rendering.\nKey modules: Water level monitor, flood gauge, predicted trend, risk comparison, drift and latency cards.\nData completeness checks display missing-field diagnostics to avoid silent failures.\nThe interface supports quick interpretation for both technical and non-technical users.",
    },
    15: {
        "title": "Simulation & Safety Monitoring Mode",
        "body": "Simulator runs as IoT emulation engine with configurable hydrological dynamics.\nSafe defaults and bounded formulas prevent invalid value propagation into dashboard modules.\nContinuous writes every 5 seconds emulate production-like telemetry cadence.\nUseful for academic demonstration, testing, and operator training scenarios.",
    },
    16: {
        "title": "Automated Flood Alerts",
        "body": "Status Logic: SAFE (<1.2m), WARNING (1.2m–2.5m), DANGER (>2.5m).\nFlood probability and hybrid risk jointly improve alert confidence and prioritization.\nDrift alerts indicate model behavior deviation and potential recalibration need.\nAlerting is designed for actionable interpretation in operational control workflows.",
    },
    17: {
        "title": "Software Stack & Technical Tools",
        "body": "Frontend: React.js + Vite + TypeScript for analytics dashboard implementation.\nCloud: Firebase Realtime Database + Firebase Hosting for streaming and deployment.\nAnalytics: Python simulator with hybrid risk computation and observability fields.\nDevOps: GitHub version control and Docker/Render readiness for backend expansion.",
    },
    18: {
        "title": "Data Logging & Review Capability",
        "body": "Each payload carries timestamped telemetry and analytics metrics for traceability.\nStructured JSON schema supports future archival and post-event analysis workflows.\nRealtime stream validation ensures dashboard receives complete analytics fields.\nThis enables reproducible experiments and model behavior reviews.",
    },
    19: {
        "title": "Result Analysis: Normal Conditions",
        "body": "Observation: Under non-monsoon cycles, level and risk remain stable in SAFE range.\nFlood probability stays low with minor variations from stochastic turbulence.\nHybrid score follows classical baseline with limited quantum amplification.\nConclusion: System maintains stable and interpretable behavior in calm scenarios.",
    },
    20: {
        "title": "Result Analysis: High-Risk Simulation",
        "body": "Scenario: Monsoon spikes and burst rainfall produce rapid level escalation.\nSystem Reaction: Predicted level and flood probability increase ahead of critical thresholds.\nHybrid risk rises with adaptive weighting and may trigger WARNING/DANGER states.\nDashboard clearly reflects escalation for early-response decision support.",
    },
    21: {
        "title": "Result Analysis: Drift and Robustness",
        "body": "Scenario: Rapid risk movement relative to rolling baseline.\nSystem Reaction: drift metric rises and driftAlert toggles when threshold is crossed.\nOperational Value: Highlights confidence shift rather than hiding model instability.\nOutcome: Supports informed intervention and model governance decisions.",
    },
    22: {
        "title": "Technology Readiness Level (TRL)",
        "body": "Current Status: TRL 4–5 (validated integrated components in controlled environment).\nAchievements: End-to-end pipeline from telemetry simulation to cloud dashboard is functional.\nReadiness: Suitable for pilot extension with real IoT feeds and multi-location scaling.\nNext step: Field calibration and reliability hardening for operational deployment.",
    },
    23: {
        "title": "Sustainable Development Goals (SDGs)",
        "body": "SDG 11 (Sustainable Cities): Supports resilient urban flood preparedness and response.\nSDG 13 (Climate Action): Enables data-driven adaptation to extreme weather events.\nSDG 9 (Industry, Innovation): Demonstrates practical AI + cloud integration in disaster tech.\nSDG 3 (Well-being): Improves community safety through earlier and clearer flood risk awareness.",
    },
    24: {
        "title": "Graduate Attributes & Outcomes",
        "body": "Engineering Design: Built a complete system integrating cloud, analytics, and UI layers.\nModern Tool Usage: Applied React, Firebase, Python, Docker-ready workflows, and version control.\nProblem Analysis: Addressed realtime, uncertainty, and observability limitations in traditional systems.\nSocietal Impact: Proposed a scalable platform relevant to disaster management and public safety.",
    },
    25: {
        "title": "Future Scope & Enhancements",
        "body": "Integrate real IoT sensors and satellite rainfall APIs for stronger field accuracy.\nScale to multi-location basin monitoring with geospatial risk aggregation.\nIntroduce edge-AI inference and mobile emergency notification workflows.\nExplore hybrid classical-quantum cloud acceleration for advanced uncertainty modeling.",
    },
    26: {
        "title": "Conclusion",
        "body": "The project demonstrates a robust realtime flood intelligence framework using Firebase streaming and a React dashboard. By combining classical predictive logic with a quantum-inspired amplification component, the system delivers interpretable and uncertainty-aware flood risk monitoring. The architecture is deployment-ready for cloud extension and offers a strong foundation for practical disaster-management decision support.",
    },
}


def text_shapes(slide):
    return [s for s in slide.shapes if getattr(s, "has_text_frame", False)]


def set_shape_text(shape, value: str):
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    for idx, line in enumerate(value.split("\n")):
        para = p if idx == 0 else tf.add_paragraph()
        para.text = line


def update_title_slide(slide, data):
    shapes = sorted(text_shapes(slide), key=lambda s: (s.top, s.left))
    if len(shapes) >= 3:
        set_shape_text(shapes[0], data["title"])
        set_shape_text(shapes[1], data["subtitle"])
        set_shape_text(shapes[2], data["footer"])


def update_content_slide(slide, slide_no: int, data):
    shapes = text_shapes(slide)

    number_shape = None
    other_shapes = []
    for shape in shapes:
        txt = shape.text.strip()
        if txt.isdigit():
            number_shape = shape
        else:
            other_shapes.append(shape)

    if number_shape is not None:
        set_shape_text(number_shape, str(slide_no))

    if not other_shapes:
        return

    other_shapes = sorted(other_shapes, key=lambda s: (s.top, s.left))

    if len(other_shapes) == 1:
        set_shape_text(other_shapes[0], data["title"] + "\n" + data["body"])
        return

    title_shape = other_shapes[0]
    body_shape = other_shapes[-1]

    set_shape_text(title_shape, data["title"])
    set_shape_text(body_shape, data["body"])


def build():
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE}")

    prs = Presentation(str(TEMPLATE))

    if len(prs.slides) != 26:
        raise RuntimeError(f"Unexpected template slide count: {len(prs.slides)} (expected 26)")

    for idx, slide in enumerate(prs.slides, start=1):
        data = SLIDE_DATA[idx]
        if idx == 1:
            update_title_slide(slide, data)
        else:
            update_content_slide(slide, idx, data)

    prs.save(str(OUTPUT))
    print(f"Created: {OUTPUT}")


if __name__ == "__main__":
    build()
