from pptx import Presentation

p = r"C:\Users\Mani Akhilesh Kumar\Downloads\Telegram Desktop\EDP Project PPT.pptx"
prs = Presentation(p)
print("SLIDE_COUNT", len(prs.slides))
for i, slide in enumerate(prs.slides, start=1):
    print(f"\n=== SLIDE {i} ===")
    print("LAYOUT", slide.slide_layout.name)
    for j, shape in enumerate(slide.shapes, start=1):
        if not getattr(shape, "has_text_frame", False):
            continue
        text = shape.text.strip().replace("\n", " | ")
        if text:
            print(f"SHAPE {j}: {text[:220]}")
