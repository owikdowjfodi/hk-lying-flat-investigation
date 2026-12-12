"""Gemini 4 Neon Independent Audit of Codex Deliverables (Excel + PPT)."""
import json
import pathlib
import openpyxl
from pptx import Presentation

ROOT = pathlib.Path(r"C:\Users\user\OneDrive\桌面\anti\hk-lying-flat-project")
master = json.loads((ROOT / "data" / "master_data.json").read_text(encoding="utf-8"))

wb_f = openpyxl.load_workbook(ROOT / "reports" / "HK_Lying_Flat_Master_Database.xlsx", data_only=False)
wb_v = openpyxl.load_workbook(ROOT / "reports" / "HK_Lying_Flat_Master_Database.xlsx", data_only=True)

err_tokens = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!"}
formulas = 0
errors = []
charts = 0
for s in wb_f.sheetnames:
    ws_f, ws_v = wb_f[s], wb_v[s]
    charts += len(ws_f._charts)
    for row in ws_f.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                formulas += 1
                v = ws_v[c.coordinate].value
                if isinstance(v, str) and v in err_tokens:
                    errors.append((s, c.coordinate, c.value, v))

prs = Presentation(ROOT / "reports" / "HK_Lying_Flat_Academic_Exhibition.pptx")
slides_info = []
for i, sl in enumerate(prs.slides, 1):
    nt = sl.notes_slide.notes_text_frame.text.strip() if sl.has_notes_slide else ""
    texts = [sh.text.strip().splitlines()[0] for sh in sl.shapes if sh.has_text_frame and sh.text.strip()]
    pics = sum(1 for sh in sl.shapes if sh.shape_type == 13)
    slides_info.append({
        "slide": i,
        "pics": pics,
        "notes_len": len(nt),
        "headline": texts[0][:70] if texts else "[no-text]"
    })

print(f"EXCEL: sheets={len(wb_f.sheetnames)} formulas={formulas} charts={charts} errors={len(errors)}")
print("EXCEL_SHEET_NAMES:", wb_f.sheetnames)
for e in errors:
    print("  ERR:", e)
print(f"PPT: slides={len(slides_info)} missing_notes={sum(1 for x in slides_info if x['notes_len']==0)} total_pics={sum(x['pics'] for x in slides_info)}")
for x in slides_info:
    print(f"  S{x['slide']:02d} pics={x['pics']} notes={x['notes_len']:4d} | {x['headline']}")
