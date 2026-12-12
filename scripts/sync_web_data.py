"""Compile Single Source of Truth JSONs into offline-safe JS bundles for web/ and video/."""
import json
import pathlib

ROOT = pathlib.Path(r"C:\Users\user\OneDrive\桌面\anti\hk-lying-flat-project")
master = json.loads((ROOT / "data" / "master_data.json").read_text(encoding="utf-8"))
tokens = json.loads((ROOT / "docs" / "design_tokens.json").read_text(encoding="utf-8"))

bundle = (
    "// Auto-generated from data/master_data.json & docs/design_tokens.json — DO NOT EDIT BY HAND\n"
    f"window.HK_MASTER_DATA = {json.dumps(master, ensure_ascii=False, indent=2)};\n"
    f"window.HK_DESIGN_TOKENS = {json.dumps(tokens, ensure_ascii=False, indent=2)};\n"
)
(ROOT / "web" / "data_bundle.js").write_text(bundle, encoding="utf-8")
(ROOT / "video" / "data_bundle.js").write_text(bundle, encoding="utf-8")
print("SYNCED_DATA_BUNDLES_OK")
