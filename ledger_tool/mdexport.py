"""Markdown rendering of the workbook (docs/ledger/VOYNICH_EVIDENCE_LEDGER.md), so git diffs
show every change in reviewable text. Formulas are written as formulas."""
import openpyxl


def cell_text(v):
    if v is None:
        return ""
    s = str(v)
    if isinstance(v, float):
        s = f"{v:.6g}"
    return s.replace("|", "\\|").replace("\r", " ").replace("\n", "<br>")


def render(xlsx_path, header):
    wb = openpyxl.load_workbook(xlsx_path)
    out = [header, ""]
    out.append("Sheets: " + ", ".join(f"[{ws.title}](#{ws.title.lower().replace(' ', '-').replace('&', '').replace('(', '').replace(')', '').replace(chr(39), '')})"
                                      for ws in wb.worksheets))
    for ws in wb.worksheets:
        out += ["", f"## {ws.title}", ""]
        rows = [r for r in ws.iter_rows(values_only=True) if any(v not in (None, "") for v in r)]
        if not rows:
            continue
        width = max(len(r) for r in rows)
        while width > 1 and all((len(r) < width or r[width - 1] in (None, "")) for r in rows):
            width -= 1
        hdr = [cell_text(v) for v in rows[0][:width]] + [""] * (width - len(rows[0][:width]))
        out.append("| " + " | ".join(hdr) + " |")
        out.append("|" + "---|" * width)
        for r in rows[1:]:
            cells = [cell_text(v) for v in r[:width]] + [""] * (width - len(r[:width]))
            out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"
