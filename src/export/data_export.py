"""Export atmospheric calculation results to various formats."""
import csv
import json
import os
from typing import List, Dict


FIELD_NAMES = [
    "z_geom_m", "z_geop_m", "T_K", "P_Pa", "rho_kgm3",
    "c_ms", "mu_kgs", "Re_per_m_per_M"
]
HEADERS = [
    "Geometric_Alt_m", "Geopotential_Alt_m", "Temperature_K",
    "Pressure_Pa", "Density_kgm3", "Speed_of_Sound_ms",
    "Viscosity_kgms", "Re_per_m_per_Mach"
]


def export_csv(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to CSV file."""
    if not results:
        raise ValueError("No results to export")
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        for r in results:
            writer.writerow([f"{r.get(fn, '')}" for fn in FIELD_NAMES])


def export_excel(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to Excel (.xlsx) file."""
    import openpyxl
    if not results:
        raise ValueError("No results to export")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Atmosphere Data"
    for col, header in enumerate(HEADERS, 1):
        ws.cell(row=1, column=col, value=header)
        ws.cell(row=1, column=col).font = openpyxl.styles.Font(bold=True)
    for row_idx, r in enumerate(results, 2):
        for col_idx, fn in enumerate(FIELD_NAMES, 1):
            ws.cell(row=row_idx, column=col_idx, value=r.get(fn))
    for col in range(1, len(HEADERS) + 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20
    wb.save(filepath)


def export_json(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to JSON file."""
    if not results:
        raise ValueError("No results to export")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)


def export_txt(results: List[Dict[str, float]], filepath: str) -> None:
    """Export results to formatted text file."""
    if not results:
        raise ValueError("No results to export")
    header = (
        f"{'H_geom(m)':>12s} {'H_geop(m)':>12s} {'T(K)':>10s} {'P(Pa)':>14s} "
        f"{'rho(kg/m3)':>12s} {'c(m/s)':>10s} {'mu(kg/ms)':>14s} {'Re/(m*M)':>14s}"
    )
    separator = "-" * len(header)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("1976 U.S. Standard Atmosphere Calculation Results\n")
        f.write("=" * len(header) + "\n\n")
        f.write(header + "\n")
        f.write(separator + "\n")
        for r in results:
            line = (
                f"{r['z_geom_m']:12.2f} {r['z_geop_m']:12.2f} {r['T_K']:10.3f} "
                f"{r['P_Pa']:14.6e} {r['rho_kgm3']:12.6e} {r['c_ms']:10.2f} "
                f"{r['mu_kgs']:14.6e} {r['Re_per_m_per_M']:14.4e}"
            )
            f.write(line + "\n")
        f.write("\n" + separator + "\n")
        f.write(f"Total: {len(results)} altitude points\n")


def export_data(results: List[Dict[str, float]], filepath: str,
                fmt: str = None) -> str:
    """Export results. Format inferred from extension if None."""
    if fmt is None:
        _, ext = os.path.splitext(filepath)
        fmt = ext.lower().lstrip(".")
    exporters = {
        "csv": export_csv, "xlsx": export_excel, "excel": export_excel,
        "json": export_json, "txt": export_txt,
    }
    if fmt not in exporters:
        raise ValueError(f"Unsupported format: {fmt}. Supported: {list(exporters.keys())}")
    exporters[fmt](results, filepath)
    return filepath
