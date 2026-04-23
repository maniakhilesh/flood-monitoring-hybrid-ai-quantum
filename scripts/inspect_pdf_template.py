from pypdf import PdfReader

p = r"C:\Users\Mani Akhilesh Kumar\Downloads\Telegram Desktop\EDP (VI SEM) Report.pdf"
reader = PdfReader(p)
print("PAGES", len(reader.pages))
for i in range(min(8, len(reader.pages))):
    txt = reader.pages[i].extract_text() or ""
    print("\n" + "=" * 20 + f" PAGE {i+1} " + "=" * 20)
    lines = txt.splitlines()
    print("\n".join(lines[:45]))
