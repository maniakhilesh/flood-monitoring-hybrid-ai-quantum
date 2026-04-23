from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Pt


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path(r"C:\Users\Mani Akhilesh Kumar\Downloads\Telegram Desktop\EDP Project PPT.pptx")
TARGET = ROOT / "Hybrid_AI_Quantum_Flood_Report_25_Slides_Template_Style.pptx"


def delete_all_slides(prs: Presentation) -> None:
    slide_ids = list(prs.slides._sldIdLst)
    for slide_id in slide_ids:
        rid = slide_id.rId
        prs.part.drop_rel(rid)
        prs.slides._sldIdLst.remove(slide_id)


def set_font(run, size=24, bold=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def pick_layout(prs: Presentation, with_subtitle: bool) -> int:
    for idx, layout in enumerate(prs.slide_layouts):
        names = [ph.name.lower() for ph in layout.placeholders]
        has_title = any("title" in name for name in names)
        has_subtitle = any("subtitle" in name for name in names)
        has_body = any("content" in name or "text" in name for name in names)

        if with_subtitle and has_title and has_subtitle:
            return idx
        if not with_subtitle and has_title and (has_body or has_subtitle):
            return idx

    return 0 if with_subtitle else 1


def set_title_and_body(slide, title: str, body_lines: list[str], title_size=30, body_size=20):
    title_done = False
    body_done = False

    for shape in slide.placeholders:
        if not shape.has_text_frame:
            continue

        name = shape.name.lower()
        tf = shape.text_frame
        tf.clear()

        if ("title" in name) and (not title_done):
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = title
            set_font(r, size=title_size, bold=True)
            title_done = True
            continue

        if ("subtitle" in name or "content" in name or "text" in name) and (not body_done):
            for i, line in enumerate(body_lines):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.alignment = PP_ALIGN.JUSTIFY
                p.level = 0
                r = p.add_run()
                r.text = line
                set_font(r, size=body_size, bold=False)
            body_done = True

    if not title_done:
        tx = slide.shapes.add_textbox(Pt(36), Pt(20), Pt(880), Pt(60)).text_frame
        p = tx.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = title
        set_font(r, size=title_size, bold=True)

    if not body_done:
        tx = slide.shapes.add_textbox(Pt(40), Pt(110), Pt(860), Pt(360)).text_frame
        for i, line in enumerate(body_lines):
            p = tx.paragraphs[0] if i == 0 else tx.add_paragraph()
            p.alignment = PP_ALIGN.JUSTIFY
            p.level = 0
            r = p.add_run()
            r.text = line
            set_font(r, size=body_size, bold=False)


def build_presentation() -> None:
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE}")

    prs = Presentation(str(TEMPLATE))
    delete_all_slides(prs)

    title_layout = prs.slide_layouts[pick_layout(prs, with_subtitle=True)]
    content_layout = prs.slide_layouts[pick_layout(prs, with_subtitle=False)]

    title_slide = prs.slides.add_slide(title_layout)
    set_title_and_body(
        title_slide,
        "Hybrid AI and Quantum-Inspired Real-Time Flood Monitoring and Prediction System using Firebase and React Dashboard",
        [
            "Course: B.Tech / B.E. Final Year Project",
            "Department: Computer Science and Engineering",
            "Institution: [Institution Name]",
            "Student: [Student Name]",
            "Guide: [Guide Name]",
            "Submission Date: [Submission Date]",
        ],
        title_size=34,
        body_size=20,
    )

    slides = [
        ("2. Certificate Page", ["This project is certified as a bona fide work completed under supervision and submitted in partial fulfillment of degree requirements.", "The implemented system integrates realtime flood telemetry, hybrid risk analytics, and dashboard-based decision support.", "Guide and departmental certification elements are included as per university format."]),
        ("3. Declaration Page", ["The student declares originality of this work and confirms that the report has not been submitted to any other institution for award of a degree.", "All sources, frameworks, and technical references are properly acknowledged.", "Responsibility for report authenticity and implementation integrity is accepted by the author."]),
        ("4. Acknowledgement", ["Acknowledgement to guide, department faculty, and institution for mentoring and technical infrastructure support.", "Thanks to open-source ecosystems including React, Firebase, Python, Docker, and cloud documentation resources.", "Family and peers are appreciated for encouragement throughout development and documentation."]),
        ("5. Abstract", ["The project proposes a hybrid AI and quantum-inspired realtime flood monitoring framework using Firebase streaming and React dashboard visualization.", "A Python simulator emulates IoT-style hydrological signals and writes structured payloads to Firebase at fixed intervals.", "The platform computes flood probability, predicted level, hybrid risk, drift, and latency metrics for interpretable decision support."]),
        ("6. Table of Contents", ["Preliminary pages include title, certification, declaration, acknowledgement, abstract, TOC, and indexing sections.", "Core chapters span introduction, literature, architecture, technologies, design, implementation, results, testing, and analysis.", "Final sections include references and appendix with schema, pseudocode, and deployment commands."]),
        ("7. List of Figures", ["Figures cover workflow, architecture views, data streaming, risk engine flow, deployment topology, and observability loops.", "Textual diagram descriptions are included in the report for reproducible academic presentation.", "Figure indexing aligns with chapter-wise technical progression."]),
        ("8. List of Tables", ["Tables summarize module roles, technology choices, schema fields, thresholds, tests, advantages, limitations, and future roadmap.", "Structured tabulation supports evaluator readability and technical comparison.", "Each table corresponds to chapter-level evidence and discussion."]),
        ("9. Abbreviations List", ["Standard abbreviations used include AI, IoT, ML, DFD, API, UI, UX, JSON, NoSQL, RDB, SLA, and VCS.", "Abbreviation expansion ensures consistency during report reading and viva presentation.", "Terms are aligned with implementation context."]),
        ("10. Chapter 1: Introduction", ["Flood monitoring requires timely sensing and prediction to reduce disaster response delay.", "Traditional approaches are often fragmented, less adaptive, and weak in realtime interpretability.", "This project addresses these gaps using cloud-native streaming with hybrid risk analytics."]),
        ("11. Chapter 2: Literature Review", ["Reviewed domains include threshold monitoring, IoT telemetry, machine learning forecasting, cloud hazard platforms, and quantum-inspired analytics.", "Existing methods are effective in parts but frequently lack end-to-end integration and confidence-aware outputs.", "The proposed work provides a unified operational architecture for monitoring and prediction."]),
        ("12. Chapter 3: System Architecture", ["Core pipeline: Simulator -> Firebase Realtime Database -> React Listener -> Analytics Dashboard.", "Hybrid engine computes classical score, quantum-inspired score, adaptive fusion, drift status, and latency observability.", "Deployment supports Firebase Hosting and container-ready backend expansion."]),
        ("13. Chapter 4: Technologies Used", ["React and Vite deliver modular, high-performance dashboard rendering.", "Firebase enables low-latency synchronization and hosting; Python supports fast analytics prototyping.", "Docker and Render readiness provide deployment portability and scalability."]),
        ("14. Chapter 5: System Design", ["Design includes DFD, component relationships, and schema mapping for realtime stream consumption.", "Hydrological simulation combines seasonal, monsoon, burst, smoothing, and drainage dynamics.", "Risk logic includes probability estimation, prediction, status thresholds, drift checks, and latency signals."]),
        ("15. Chapter 6: Implementation Details (Part 1)", ["Frontend listener validates schema and performs safe normalization for resilient rendering.", "Build guards validate environment variables pre-build and detect invalid firebase config in compiled assets.", "Simulator loads env from shell and .env, resolves credentials, and streams updates every fixed interval."]),
        ("16. Chapter 6: Implementation Details (Part 2)", ["Risk formulas produce classical and quantum-inspired scores, then compute adaptive hybrid fusion.", "Drift and latency conditions influence dynamic weights for reliability and sensitivity balance.", "Pseudocode documents runtime flow for reproducibility and future extensibility."]),
        ("17. Chapter 7: Results and Outputs", ["Dashboard displays water level, predicted trend, flood probability gauge, risk comparison, drift, and latency panels.", "Expected outputs show gradual baseline fluctuations and warning escalation during monsoon-like surges.", "Visual modules are designed for technical analysts and operational responders."]),
        ("18. Chapter 8: Testing and Validation", ["Testing includes unit, integration, realtime cadence, Firebase connection, rendering integrity, and simulator correctness checks.", "Validation ensures bounded outputs, stable stream updates, and robust fallback behavior.", "Results indicate reliable end-to-end operation for the current scope."]),
        ("19. Chapter 9: Advantages", ["Advantages include realtime streaming, modular extensibility, uncertainty-aware risk output, and observability-rich monitoring.", "System includes build/runtime safeguards and simulator-driven IoT emulation for fast development.", "Architecture is suitable for scaling toward practical deployments."]),
        ("20. Chapter 10: Limitations", ["Current implementation relies on simulation and single logical sensor path.", "Quantum-inspired model is classically executed and not yet hardware-quantum accelerated.", "Further production hardening is needed for enterprise security and historical analytics pipelines."]),
        ("21. Chapter 11: Future Enhancements", ["Planned upgrades include real IoT hardware integration, satellite rainfall APIs, edge AI inference, and mobile alert applications.", "Multi-location scaling and geospatial risk federation are targeted for broader deployment.", "Governance upgrades include RBAC, auditability, and confidence labeling."]),
        ("22. Chapter 12: Applications", ["Use cases include smart cities, disaster agencies, river authorities, rural alert networks, and environmental observatories.", "Realtime dashboarding supports coordinated response and early warning dissemination.", "The platform is also suitable as an academic teaching and research framework."]),
        ("23. Chapter 13: Conclusion", ["The project demonstrates a practical end-to-end flood intelligence system using cloud streaming and hybrid analytics.", "Quantum-inspired amplification enriches uncertainty representation while preserving bounded operational behavior.", "With field calibration and scaling enhancements, the platform can evolve into a deployable decision-support solution."]),
        ("24. References", ["References are formatted in IEEE style and include flood monitoring, IoT, ML forecasting, cloud architecture, and quantum-inspired analytics sources.", "Framework documentation references include Firebase, React, Vite, Docker, and deployment guides.", "Citation structure follows academic submission expectations."]),
        ("25. Appendix", ["Appendix contains sample Firebase JSON schema, simulator pseudocode, and deployment commands.", "This supports reproducibility for evaluators and future project continuation.", "Operational command set includes build, deploy, and simulator execution flows."]),
    ]

    for title, lines in slides:
        slide = prs.slides.add_slide(content_layout)
        set_title_and_body(slide, title, lines, title_size=28, body_size=18)

    prs.save(str(TARGET))
    print(f"Created: {TARGET}")


if __name__ == "__main__":
    build_presentation()
