from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "Hybrid_AI_Quantum_Flood_Report_25_Slides.pptx"


def set_run_font(run, size=20, bold=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_header_band(slide):
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0),
        Inches(0),
        Inches(13.33),
        Inches(0.65),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = RGBColor(230, 230, 230)
    band.line.fill.background()


def add_title_slide(prs, title, subtitle_lines):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_band(slide)

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.7), Inches(1.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = title
    set_run_font(run, size=34, bold=True)

    body_box = slide.shapes.add_textbox(Inches(1.2), Inches(3.0), Inches(10.9), Inches(3.6))
    btf = body_box.text_frame
    btf.word_wrap = True
    for i, line in enumerate(subtitle_lines):
        p = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = line
        set_run_font(run, size=20, bold=False)

    return slide


def add_content_slide(prs, title, lines, slide_no):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_band(slide)

    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.75), Inches(12.1), Inches(0.9))
    ttf = title_box.text_frame
    tp = ttf.paragraphs[0]
    tp.alignment = PP_ALIGN.LEFT
    tr = tp.add_run()
    tr.text = title
    set_run_font(tr, size=28, bold=True)

    body_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.9), Inches(5.0))
    btf = body_box.text_frame
    btf.word_wrap = True

    for i, line in enumerate(lines):
        p = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
        p.alignment = PP_ALIGN.JUSTIFY
        p.level = 0
        run = p.add_run()
        run.text = line
        set_run_font(run, size=18)

    footer = slide.shapes.add_textbox(Inches(12.2), Inches(7.0), Inches(1.0), Inches(0.3))
    ftf = footer.text_frame
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.RIGHT
    fr = fp.add_run()
    fr.text = str(slide_no)
    set_run_font(fr, size=12)

    return slide


def build_slides():
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    add_title_slide(
        prs,
        "Hybrid AI and Quantum-Inspired Real-Time Flood Monitoring and Prediction System using Firebase and React Dashboard",
        [
            "Course: B.Tech / B.E. Final Year Project",
            "Department: Computer Science and Engineering",
            "Institution: [Institution Name]",
            "Student: [Student Name] | Guide: [Guide Name]",
            "Submission Date: [Submission Date]",
        ],
    )

    slides = [
        ("2. Certificate Page", [
            "This project work is certified as a bona fide record completed under supervision for partial fulfillment of the engineering degree requirements.",
            "The report confirms the implementation of a hybrid AI and quantum-inspired flood prediction architecture with realtime Firebase and React dashboard integration.",
            "Guide Signature, HOD Signature, Department details, and academic year declaration are included as per university submission standards.",
        ]),
        ("3. Declaration Page", [
            "I declare that this project is my original work carried out under institutional supervision and has not been submitted elsewhere for any other degree.",
            "All references, tools, and external technical resources used in implementation and writing are properly acknowledged in the report.",
            "Responsibility for authenticity, accuracy, and integrity of technical content is assumed by the student author.",
        ]),
        ("4. Acknowledgement", [
            "Gratitude is expressed to project guide, department faculty, and institution for technical mentorship, infrastructure support, and review feedback.",
            "Open-source communities and documentation ecosystems around React, Firebase, Python, Docker, and cloud deployment practices are acknowledged.",
            "Family and peers are acknowledged for motivation and continuity support throughout development, testing, and final documentation.",
        ]),
        ("5. Abstract", [
            "This project presents a cloud-native realtime flood monitoring platform that integrates simulated hydrological telemetry, predictive analytics, and a live React dashboard.",
            "The system streams data to Firebase Realtime Database and computes flood probability, predicted level, hybrid risk score, drift alert, and latency metrics at fixed intervals.",
            "A quantum-inspired amplification layer enriches classical risk modeling by representing uncertainty-aware behavior, improving interpretability and operational decision support.",
        ]),
        ("6. Table of Contents", [
            "Preliminary Pages: Title, Certificate, Declaration, Acknowledgement, Abstract, TOC, List of Figures, List of Tables, Abbreviations.",
            "Core Chapters: Introduction, Literature Review, Architecture, Technologies, Design, Implementation, Results, Testing, Advantages, Limitations, Future Enhancements, Applications, Conclusion.",
            "Final Sections: References and Appendix with database schema, pseudocode, and deployment commands.",
        ]),
        ("7. List of Figures", [
            "Figure set includes workflow pipeline, frontend architecture, Firebase streaming architecture, simulation logic, hybrid risk fusion model, and deployment topology.",
            "Design and observability figures cover DFD, component relationships, drift monitor behavior, and latency feedback loop.",
            "All figures are structured to explain system flow textually for reproducibility in engineering viva and report defense.",
        ]),
        ("8. List of Tables", [
            "Tables document module responsibilities, technology rationale, database schema definitions, threshold mapping, testing matrix, and enhancement roadmap.",
            "Comparative and validation tables are included to show engineering choices, known constraints, and expected deployment behavior.",
            "Tabular organization improves readability and supports evaluators during chapter-wise assessment.",
        ]),
        ("9. Abbreviations List", [
            "Key abbreviations used: AI, IoT, DFD, JSON, ML, NoSQL, RDB, SLA, UI, UX, API, and VCS.",
            "A standardized abbreviation list ensures clarity and consistency in technical interpretation of architecture and algorithmic sections.",
            "All abbreviations are expanded at first use in the report chapters for academic compliance.",
        ]),
        ("10. Chapter 1: Introduction", [
            "Flood monitoring requires low-latency sensing, prediction, and communication due to time-critical disaster response windows.",
            "Traditional systems face delayed telemetry, poor model adaptability, and fragmented operator interfaces.",
            "This project addresses those gaps through realtime cloud streaming, hybrid AI scoring, and actionable dashboard visualization.",
        ]),
        ("11. Chapter 2: Literature Review", [
            "Reviewed concepts: threshold-based monitoring, IoT telemetry systems, ML forecasting models, cloud-native hazard platforms, and quantum-inspired optimization ideas.",
            "Existing work indicates strengths in isolated modules but frequent integration gaps between sensing, prediction, and user-facing interpretability.",
            "The proposed system contributes an end-to-end integration model with uncertainty-aware analytics and operational observability.",
        ]),
        ("12. Chapter 3: System Architecture", [
            "Pipeline: Hydrological simulator -> Firebase Realtime Database -> React listener -> analytics rendering -> status alerts.",
            "Hybrid engine computes classical risk, quantum-inspired risk, adaptive weighted fusion, drift indicator, and latency observability metrics.",
            "Deployment model supports Firebase Hosting for frontend and container-ready backend extension with Render compatibility.",
        ]),
        ("13. Chapter 4: Technologies Used", [
            "React and Vite provide responsive modular UI and fast development cycles; Firebase provides realtime synchronization and hosting.",
            "Python enables dynamic simulation and analytics prototyping; Docker and Render support portable, cloud-ready backend deployment.",
            "GitHub version control ensures traceability, reproducibility, and collaborative engineering workflow governance.",
        ]),
        ("14. Chapter 5: System Design", [
            "Design includes DFD decomposition, component interaction contracts, and flat low-latency Firebase schema for dashboard ingestion.",
            "Hydrological simulation models seasonal trend, monsoon spikes, burst rainfall, smoothing, drainage dynamics, and bounded water-level transitions.",
            "Risk logic includes probability estimation, predicted level projection, threshold-based status classification, drift monitoring, and latency tracking.",
        ]),
        ("15. Chapter 6: Implementation Details (Part 1)", [
            "Frontend implementation uses realtime listeners on sensors/S001/latest with schema validation, fallback normalization, and stable rendering logic.",
            "Build guard scripts verify required Firebase environment variables before build and validate compiled dist bundles for undefined config leakage.",
            "Simulator initialization supports shell and .env loading with robust credential resolution and resilient error handling.",
        ]),
        ("16. Chapter 6: Implementation Details (Part 2)", [
            "Flood probability, predicted level, classical score, quantum-inspired score, and hybrid score are computed with bounded nonlinear formulas.",
            "Adaptive weighting increases quantum contribution under drift and rebalances toward classical reliability under latency stress.",
            "Pseudocode and algorithm flow are documented to support code review, viva explanation, and future replacement with hardware sensor feeds.",
        ]),
        ("17. Chapter 7: Results and Output Screenshots Description", [
            "Dashboard modules include water-level monitor, prediction trend, flood gauge, risk comparison, quantum amplification, drift alert, and latency panels.",
            "Expected behavior: stable low-risk baseline under normal cycles and progressive escalation with warning/danger transitions during monsoon bursts.",
            "Visual outputs are designed for both analyst-level interpretation and quick decision support by non-technical stakeholders.",
        ]),
        ("18. Chapter 8: Testing and Validation", [
            "Validation includes unit testing for utility functions, integration testing for stream-to-dashboard flow, and realtime cadence verification.",
            "Firebase tests include permissions, path connectivity, and error callbacks; dashboard tests include rendering integrity and responsiveness.",
            "Simulator correctness checks include bounded outputs, drift threshold validation, and stable operation over continuous update cycles.",
        ]),
        ("19. Chapter 9: Advantages of the Proposed System", [
            "Advantages include realtime synchronization, modular architecture, uncertainty-aware hybrid scoring, drift transparency, and latency observability.",
            "Additional strengths: deployment safeguards, simulator-based IoT emulation, cloud readiness, schema extensibility, and maintainable open-source stack.",
            "The system is practical for academic demonstration and extensible for real disaster-monitoring deployments.",
        ]),
        ("20. Chapter 10: Limitations of the System", [
            "Current version relies on simulated telemetry and single logical sensor stream, limiting field-grade calibration and large-scale geospatial variance.",
            "Quantum-inspired module is classical in execution and does not yet use actual quantum hardware acceleration or hardware noise models.",
            "Production hardening needs deeper security controls, historical storage strategy, and advanced operational monitoring policies.",
        ]),
        ("21. Chapter 11: Future Enhancements", [
            "Planned enhancements: IoT hardware integration, satellite rainfall APIs, quantum service acceleration, and edge inference capability.",
            "Platform expansion includes mobile app support, multi-location risk federation, and geospatial analytics dashboards.",
            "Governance and reliability enhancements include RBAC, auditability, confidence labeling, and automated incident alert pipelines.",
        ]),
        ("22. Chapter 12: Applications", [
            "Applicable domains: smart cities, disaster management agencies, river basin authorities, rural alert networks, and environmental platforms.",
            "The architecture supports control-room operations, flood preparedness analytics, and cross-functional emergency coordination.",
            "The project also serves as a strong academic case study for cloud, AI, and real-time system engineering.",
        ]),
        ("23. Chapter 13: Conclusion", [
            "The project demonstrates a complete cloud-native flood intelligence platform integrating realtime streaming, predictive analytics, and actionable visualization.",
            "Hybrid AI plus quantum-inspired amplification adds uncertainty-aware interpretability while maintaining bounded operational stability.",
            "With future hardware integration and production governance, the system can evolve from academic prototype to practical decision-support solution.",
        ]),
        ("24. References", [
            "IEEE-style references include works on flood forecasting, IoT monitoring, machine learning prediction, cloud architecture, and quantum-inspired analytics.",
            "Technical documentation references include Firebase, React, Vite, Docker, and deployment platform guidance.",
            "Reference formatting follows academic report standards for traceable source attribution.",
        ]),
        ("25. Appendix", [
            "Appendix includes sample Firebase JSON schema, simulator pseudocode, and deployment command list used during implementation.",
            "Operational commands cover dependency setup, production build, Firebase hosting deployment, simulator run, and optional container workflow.",
            "This section supports reproducibility, demonstration readiness, and practical handover.",
        ]),
    ]

    for idx, (title, lines) in enumerate(slides, start=2):
        add_content_slide(prs, title, lines, idx)

    prs.save(TARGET)
    print(f"Created: {TARGET}")


if __name__ == "__main__":
    build_slides()
