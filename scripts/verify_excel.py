"""Verify the published workbook in desktop Excel on a disposable copy (Windows)."""

import argparse
import base64
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart
from openpyxl.formula import Tokenizer

from build_excel import OUTPUT, ROOT


SHEETS = [
    "1_Executive_Dashboard",
    "2_Housing_PRH_SDU",
    "3_Wages_Labour_Demographics",
    "4_Youth_Surveys_14",
    "5_East_Asia_and_Policies",
    "6_Sources_and_Caveats",
]

EXCEL_CHECK = r"""
$ErrorActionPreference = 'Stop'
$qaExcel = New-Object -ComObject Excel.Application
try {
    $qaExcel.Visible = $false
    $qaExcel.DisplayAlerts = $false
    $qaExcel.EnableEvents = $false
    $qaBook = $qaExcel.Workbooks.Open($env:HK_WORKBOOK_QA_COPY, 0, $false)
    try {
        $qaExcel.CalculateFullRebuild()
        $qaBook.Save()
        $dashboard = $qaBook.Worksheets.Item(1)
        $housing = $qaBook.Worksheets.Item(2)
        $labour = $qaBook.Worksheets.Item(3)
        $surveys = $qaBook.Worksheets.Item(4)
        $crimson = 200 + 62 * 256 + 43 * 65536
        if ($labour.Range('E24').DisplayFormat.Interior.Color -ne $crimson -or
            $dashboard.Range('C20').DisplayFormat.Interior.Color -ne $crimson) {
            throw 'The PRH cliff must show a visible crimson alert in Excel.'
        }
        $bar = $housing.ChartObjects().Item(2).Chart.SeriesCollection(1)
        $barCategories = @($bar.XValues)
        if ($bar.Values.Count -ne 3 -or $barCategories[0] -ne '1P PRH limit') {
            throw "Unexpected Excel bar chart categories ($($barCategories -join ', ')) or values ($($bar.Values -join ', '))."
        }
        if ($housing.ChartObjects().Item(1).Chart.SeriesCollection(1).Values.Count -ne 7 -or
            $labour.ChartObjects().Item(1).Chart.SeriesCollection(1).Values.Count -ne 7) {
            throw 'Unexpected Excel time series point counts.'
        }
        foreach ($qaSheet in $qaBook.Worksheets) {
            foreach ($qaCell in $qaSheet.UsedRange.Cells) {
                if ($qaCell.Text -match '^#{3,}$') {
                    throw "Clipped cell $($qaSheet.Name)!$($qaCell.Address())."
                }
            }
            if ($env:HK_WORKBOOK_QA_PREVIEW) {
                $pdf = Join-Path $env:HK_WORKBOOK_QA_PREVIEW ("sheet-" + $qaSheet.Index + ".pdf")
                $qaSheet.ExportAsFixedFormat(0, $pdf)
            }
        }

        $housing.Range('D22').Value2 = [double]$labour.Range('C12').Value2
        $qaExcel.CalculateFullRebuild()
        if ($dashboard.Range('C20').Value2 -ne 0 -or
            $labour.Range('E24').Value2 -ne 'Within income limit' -or
            $labour.Range('E24').DisplayFormat.Interior.Color -eq $crimson -or
            @($bar.Values)[0] -ne $labour.Range('C12').Value2) {
            throw 'Live PRH cap, eligibility, dashboard or chart link did not update.'
        }

        $housing.Range('F9').Value2 = [double]0
        $qaExcel.CalculateFullRebuild()
        if ($housing.Range('H9').Value2 -ne -1) {
            throw 'RVD change did not distinguish zero from a missing observation.'
        }
        $housing.Range('F8').Value2 = [double]0
        $qaExcel.CalculateFullRebuild()
        if ($housing.Range('H9').Text -ne 'n.a.') {
            throw 'Zero price baseline should yield an unavailable comparison.'
        }

        $surveys.Range('J10').Value2 = [double]0.33
        $qaExcel.CalculateFullRebuild()
        if ([math]::Abs($dashboard.Range('C10').Value2 - 0.33) -gt 0.00000001 -or
            [math]::Abs($surveys.Range('C30').Value2 - 0.33) -gt 0.00000001) {
            throw 'Survey headline and maximum did not refresh.'
        }
        Write-Output ("Excel " + $qaExcel.Version + ": live PRH, chart, RVD and survey edits passed. No ##### cells.")
    } finally {
        $qaBook.Close($false)
    }
} finally {
    $qaExcel.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($qaExcel)
}
"""


def expected_outputs(data):
    market = data["housing_affordability_series"]
    prh = data["prh_and_sdu_metrics"]
    caps = prh["prh_income_asset_limits_1p"]
    cap = caps[-1]["monthly_income_limit_hkd"]
    sdu = prh["subdivided_units"]
    labour = data["wages_and_labour_series"]
    wages = labour["median_monthly_earnings_excl_fdh_hkd"]
    jobs = labour["youth_unemployment_pct"]
    demo = data["demographics_series"]
    surveys = {item["id"]: item for item in data["youth_surveys_compendium"]}
    survey_values = {key: item["key_metric_pct"] / 100 for key, item in surveys.items()}
    latest = market[-1]["demographia_multiple"]

    dashboard = dict(zip(
        (f"C{row}" for row in range(8, 16)),
        (latest, survey_values["S07"], survey_values["S03"], survey_values["S01"],
         cap, survey_values["S11"], survey_values["S08"], demo[-1]["tfr"]), strict=True,
    ))
    dashboard.update({
        "C20": wages[-1]["age_15_24"] - cap,
        "C21": jobs[-1]["age_20_24"] / jobs[-1]["overall_15_plus"],
        "C22": latest / max(item["demographia_multiple"] for item in market) - 1,
        "C23": demo[-1]["tfr"] / demo[0]["tfr"] - 1,
    })

    housing = {
        "C52": sdu["median_floor_area_sqm"] / sdu["overall_hk_median_floor_area_sqm"],
        "C90": cap, "C91": wages[-1]["age_15_24"], "C92": wages[-1]["age_25_34"],
    }
    for col, key in (("H", "rvd_price_index"), ("I", "rvd_rental_index")):
        for row, item in enumerate(market, 8):
            value = item[key]
            housing[f"{col}{row}"] = "n.a." if value is None else value / market[0][key] - 1
    for col, key in (("F", "monthly_income_limit_hkd"), ("G", "net_asset_limit_hkd")):
        for index in range(1, len(caps)):
            housing[f"{col}{20+index}"] = caps[index][key] / caps[index-1][key] - 1

    work = {}
    for col, key in zip("CDE", ("age_15_24", "age_25_34", "overall_15_plus"), strict=True):
        ratio = wages[-1][key] / wages[0][key]
        work[f"{col}17"] = ratio - 1
        work[f"{col}18"] = ratio ** (1 / (wages[-1]["year"] - wages[0]["year"])) - 1
    for row, item in enumerate(labour["income_cliff_comparison_2025_2026"], 23):
        amount = item["monthly_hkd"]
        if row in (23, 24, 27, 28):
            work[f"C{row}"] = amount
        work[f"D{row}"] = amount - cap
        if row != 25:
            work[f"E{row}"] = "Within income limit" if amount <= cap else "Above income limit"
    for row, item in enumerate(jobs, 35):
        work[f"G{row}"] = "n.a." if item["age_20_24"] is None else item["age_20_24"] / item["overall_15_plus"]

    direct = [survey_values[key] for key in ("S01", "S02", "S03")]
    survey_summary = {
        "C26": len(surveys), "C27": sum(item["sample_n"] for item in surveys.values()),
        "C28": mean(direct), "C29": min(direct), "C30": max(direct),
        "C31": mean(survey_values[key] for key in ("S11", "S12", "S13")),
    }
    return dict(zip(SHEETS, (dashboard, housing, work, survey_summary, {}, {}), strict=True))


def verify_structure(book, data):
    assert book.sheetnames == SHEETS, book.sheetnames
    assert book.calculation.calcMode == "autoNoTable"
    assert [sheet.freeze_panes for sheet in book] == ["C8", "C8", "C8", "D8", "C8", "C8"]
    assert all(sheet.sheet_view.showGridLines is False for sheet in book)
    assert all(sheet["B7"].fill.fgColor.rgb.endswith("14171A") for sheet in book)
    assert all(sheet["B9"].fill.fgColor.rgb.endswith("F6F4EF") for sheet in book)
    chart_specs = (
        (book[SHEETS[1]], LineChart, "'2_Housing_PRH_SDU'!$D$8:$D$14", "$B$8:$B$14"),
        (book[SHEETS[1]], BarChart, "'2_Housing_PRH_SDU'!$C$90:$C$92", "$B$90:$B$92"),
        (book[SHEETS[2]], BarChart, "'3_Wages_Labour_Demographics'!$C$59:$C$65", "$B$59:$B$65"),
    )
    assert [len(sheet._charts) for sheet in book] == [0, 2, 1, 0, 0, 0]
    charts = [*book[SHEETS[1]]._charts, *book[SHEETS[2]]._charts]
    for chart, (sheet, chart_type, values, categories) in zip(charts, chart_specs, strict=True):
        assert isinstance(chart, chart_type)
        series, = chart.series
        assert series.val.numRef.f.replace("'", "") == values.replace("'", "")
        category_ref = series.cat.strRef or series.cat.numRef
        assert category_ref.f.replace("'", "") == f"{sheet.title}!{categories}"

    survey_sheet = book[SHEETS[3]]
    assert survey_sheet.tables["YouthSurveys"].ref == "B7:L21"
    for row, item in enumerate(data["youth_surveys_compendium"], 8):
        fields = ("id", "organization", "year", "title", "sample_n", "target_group",
                  "sampling_method", "key_metric_label", "key_metric_pct", "secondary_metrics", "url")
        for col, field in enumerate(fields, 2):
            value = item[field] / 100 if field == "key_metric_pct" else item[field]
            assert survey_sheet.cell(row, col).value == value, (row, field)
        verify_hyperlink(survey_sheet[f"L{row}"], item["url"])

    for index, (sheet_index, first, key, fields) in enumerate((
        (4, 8, "comparative_east_asia_matrix",
         ("region", "local_term", "primary_trigger", "core_behavior", "housing_welfare_nexus", "institutional_response")),
        (4, 17, "policy_responses", ("policy", "year", "agency", "key_measures", "empirical_critique")),
        (5, 8, "academic_citations", ("id", "citation", "doi_or_url")),
        (5, 22, "cultural_glossary", ("term", "meaning", "chinese", "pronunciation")),
    )):
        sheet = book[SHEETS[sheet_index]]
        for row, item in enumerate(data[key], first):
            for col, field in enumerate(fields, 2):
                assert sheet.cell(row, col).value == item[field], (key, row, field)
            if index == 2:
                verify_hyperlink(sheet[f"D{row}"], item["doi_or_url"])
    for row, caveat in enumerate(data["methodological_limitations"], 36):
        assert book[SHEETS[5]][f"C{row}"].value == caveat


def verify_hyperlink(cell, url):
    # Excel adds a trailing slash when it saves bare host URLs.
    target = cell.hyperlink.target
    assert target.rstrip("/") == url.rstrip("/"), (cell.parent.title, cell.coordinate, target, url)


def check_formula_results(book, recalculated, expected):
    for sheet in book:
        cells = {cell.coordinate: cell.value for row in sheet for cell in row if cell.data_type == "f"}
        assert set(cells) == set(expected[sheet.title]), sheet.title
        for address, formula in cells.items():
            assert Tokenizer(formula).items, (sheet.title, address, formula)
        for row in recalculated[sheet.title]:
            for cell in row:
                assert cell.data_type != "e", (sheet.title, cell.coordinate, cell.value)
        for address, value in expected[sheet.title].items():
            actual = recalculated[sheet.title][address].value
            if isinstance(value, (float, int)):
                assert isinstance(actual, (float, int)) and math.isclose(actual, value, abs_tol=1e-12), (
                    sheet.title, address, actual, value,
                )
            else:
                assert actual == value, (sheet.title, address, actual, value)
    return sum(len(items) for items in expected.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview-dir", type=Path, help="Optional directory for print-preview PDFs.")
    parser.add_argument("--save-calculated", action="store_true", help="Publish the verified copy with Excel's saved formula values.")
    args = parser.parse_args()
    data = json.loads((ROOT / "data/master_data.json").read_text(encoding="utf-8"))
    with ZipFile(OUTPUT) as archive:
        assert archive.testzip() is None
    book = load_workbook(OUTPUT)
    verify_structure(book, data)
    expected = expected_outputs(data)

    with tempfile.TemporaryDirectory(prefix="hk-excel-qa-") as directory:
        copy = Path(directory) / OUTPUT.name
        shutil.copyfile(OUTPUT, copy)
        env = os.environ.copy()
        env["HK_WORKBOOK_QA_COPY"] = str(copy)
        if args.preview_dir:
            folder = args.preview_dir.resolve()
            folder.mkdir(parents=True, exist_ok=True)
            env["HK_WORKBOOK_QA_PREVIEW"] = str(folder)
        encoded = base64.b64encode(EXCEL_CHECK.encode("utf-16-le")).decode("ascii")
        process = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
            env=env, capture_output=True, text=True, errors="replace", timeout=90,
        )
        if process.returncode:
            raise RuntimeError(process.stdout + process.stderr)
        print(process.stdout.strip())
        with copy.open("rb") as file:
            recalculated = load_workbook(file, data_only=True)
        formula_count = check_formula_results(book, recalculated, expected)
        if args.save_calculated:
            published = load_workbook(copy)
            verify_structure(published, data)
            check_formula_results(published, recalculated, expected)
            copy.replace(OUTPUT)
    print(f"Verified 6 worksheets, 3 native charts, {formula_count} recalculated formulas, and zero formula errors.")
    print("Verified 14 surveys, 5 comparison regions, 6 policies, 10 references, 10 glossary entries and 5 caveats.")


if __name__ == "__main__":
    main()
