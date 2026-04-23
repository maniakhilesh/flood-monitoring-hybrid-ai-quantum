from pptx import Presentation
p = r"C:\Users\Mani Akhilesh Kumar\Downloads\Codes\Flood_Monitoring_System\Hybrid_AI_Quantum_Flood_Report_Template_Exact.pptx"
prs = Presentation(p)
print("SLIDES", len(prs.slides))
for i in [0,1,25]:
    print(f"\\nSLIDE {i+1}")
    for s in prs.slides[i].shapes:
        if getattr(s, "has_text_frame", False):
            t = s.text.strip().replace("\n", " | ")
            if t:
                print(t[:180])
