"""Build the Hong Kong Lying Flat master workbook from the canonical JSON."""

import json
import math
import textwrap
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.axis import ChartLines
from openpyxl.chart.data_source import AxDataSource, StrRef
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter, quote_sheetname
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.table import Table
from openpyxl.workbook.properties import CalcProperties


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports/HK_Lying_Flat_Master_Database.xlsx"
TOKENS = json.loads((ROOT / "docs/design_tokens.json").read_text(encoding="utf-8"))
LIGHT = TOKENS["colors"]["editorial_light"]
ACCENTS = TOKENS["colors"]["accents"]
DARK = LIGHT["ink_primary"][1:]
WHITE = LIGHT["bg_surface"][1:]
PAPER = LIGHT["bg_paper"][1:]
MUTED = LIGHT["bg_muted"][1:]
RULE = LIGHT["border_hairline"][1:]
CRIMSON = ACCENTS["signal_crimson"][1:]
TEAL = ACCENTS["housing_teal"][1:]
NAVY = ACCENTS["harbour_navy"][1:]
FONTS = TOKENS["typography"]["office_ppt_excel"]
BODY = FONTS["body_font"]
HEADING = FONTS["heading_font"]
CURRENCY = '"HK$"#,##0'
PERCENT = "0.0%"
DECIMAL = "0.0"
RATIO = '0.0"x"'
COUNT = "#,##0"
YEAR = "0"
PRECISE = "0.00"


def fill(color):
    return PatternFill("solid", fgColor=color)


def percent(value):
    return value / 100 if value is not None else None


def link(sheet, address):
    return f"{quote_sheetname(sheet.title)}!{address}"


def worksheet(book, name, title, subtitle, widths, freeze="C8", zoom=90):
    sheet = book.create_sheet(name)
    sheet.sheet_view.showGridLines = False
    sheet.sheet_view.zoomScale = zoom
    sheet.freeze_panes = freeze
    sheet.column_dimensions["A"].width = 3
    sheet.sheet_format.defaultRowHeight = 15
    for col, width in enumerate(widths, 2):
        sheet.column_dimensions[get_column_letter(col)].width = width
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A3
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 1
    sheet.page_margins = PageMargins(left=.25, right=.25, top=.25, bottom=.25)
    sheet.print_options.gridLines = False
    sheet.print_title_rows = "1:3"
    sheet.oddFooter.right.text = "Page &P of &N"
    title_cell = sheet["B2"]
    title_cell.value = title
    title_cell.font = Font(name=HEADING, size=14, bold=True, color=DARK)
    title_cell.alignment = Alignment(vertical="center")
    sheet.row_dimensions[2].height = 26
    for col in range(2, len(widths) + 2):
        sheet.cell(2, col).border = Border(bottom=Side(style="thin", color=RULE))
    note(sheet, 3, subtitle, len(widths) + 1)
    return sheet


def note(sheet, row, value, last_col):
    sheet.merge_cells(start_row=row, start_column=2, end_row=row, end_column=last_col)
    cell = sheet.cell(row, 2, value)
    cell.font = Font(name=BODY, size=10, italic=True, color=DARK)
    cell.alignment = Alignment(vertical="center", wrap_text=True)
    width = sum(sheet.column_dimensions[get_column_letter(col)].width for col in range(2, last_col + 1))
    sheet.row_dimensions[row].height = max(22, 14 * math.ceil(len(value) / (width * .9)) + 8)


def band(sheet, row, title, last_col):
    sheet.merge_cells(start_row=row, start_column=2, end_row=row, end_column=last_col)
    marker = sheet.cell(row, 1, "x")
    marker.font = Font(name=BODY, size=9, color=LIGHT["ink_muted"][1:])
    marker.alignment = Alignment(horizontal="center", vertical="center")
    for col in range(2, last_col + 1):
        cell = sheet.cell(row, col)
        cell.fill = fill(DARK)
    cell = sheet.cell(row, 2)
    cell.value = title
    cell.font = Font(name=HEADING, size=11, bold=True, color=WHITE)
    cell.alignment = Alignment(vertical="center", indent=1)
    sheet.row_dimensions[row].height = 23
    sheet.row_dimensions[row + 1].height = 6


def table(sheet, start, title, headers, records, formats=None, urls=()):
    """Write a consistently formatted block and return the first and last data row."""
    formats = formats or {}
    band(sheet, start, title, len(headers) + 1)
    header_row = start + 2
    for col, label in enumerate(headers, 2):
        cell = sheet.cell(header_row, col, label)
        cell.font = Font(name=BODY, size=10, bold=True, color=WHITE)
        cell.fill = fill(DARK)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if col < len(headers) + 1:
            cell.border = Border(right=Side(style="thin", color=WHITE))
    sheet.row_dimensions[header_row].height = 29
    first = header_row + 1
    last = header_row
    for row, values in enumerate(records, first):
        lines = 1
        for col, value in enumerate(values, 2):
            cell = sheet.cell(row, col, value)
            has_url = col in urls and bool(value)
            cell.font = Font(name=BODY, size=10, color=NAVY if has_url else DARK,
                             underline="single" if has_url else None)
            cell.fill = fill(WHITE if (row - first) % 2 == 0 else PAPER)
            cell.alignment = Alignment(horizontal="right" if col in formats else "left",
                                       vertical="center", wrap_text=True, indent=1)
            if col in formats:
                cell.number_format = formats[col]
            if has_url:
                cell.hyperlink = value
            if cell.data_type == "s" and value:
                width = sheet.column_dimensions[cell.column_letter].width
                wrap_width = max(8, int(width * .87) - 3)
                lines = max(lines, sum(len(textwrap.wrap(line, width=wrap_width)) or 1
                                       for line in value.splitlines()))
        sheet.row_dimensions[row].height = 16 if lines == 1 else 13.5 * lines + 7
        last = row
    return first, last


def records(rows, *keys):
    return (tuple(row[key] for key in keys) for row in rows)


def relative_change(current, base):
    return f'=IF(COUNT({current},{base})<2,"n.a.",IFERROR({current}/{base}-1,"n.a."))'


def housing_sheet(sheet, data):
    series = data["housing_affordability_series"]
    first = 8
    market_rows = {
        item["year"]: row for row, item in enumerate(series, first)
    }
    baseline = market_rows[2019]
    first, last = table(
        sheet, 5, "House prices, rents and affordability",
        ("Data year", "Report edition", "Median multiple", "Global rank",
         "RVD price index", "RVD rental index", "Price change vs. 2019", "Rent change vs. 2019"),
        ((item["year"], item["edition"], item["demographia_multiple"], item["global_rank"],
          item["rvd_price_index"], item["rvd_rental_index"],
          relative_change(f"F{row}", f"$F${baseline}"),
          relative_change(f"G{row}", f"$G${baseline}"))
         for row, item in enumerate(series, first)),
        {2: YEAR, 4: RATIO, 5: COUNT, 6: DECIMAL, 7: DECIMAL, 8: PERCENT, 9: PERCENT},
    )
    note(sheet, last + 1, "Sources: Demographia International Housing Affordability and the Rating and Valuation Department (RVD). Blanks indicate unavailable observations.", 9)
    prh = data["prh_and_sdu_metrics"]
    caps = prh["prh_income_asset_limits_1p"]
    start = last + 3
    cap_first = start + 3
    cap_rows = {item["financial_year"]: row for row, item in enumerate(caps, cap_first)}
    _, last = table(
        sheet, start, "Public Rental Housing limits for a one-person household",
        ("Financial year", "Effective date", "Monthly income limit", "Net asset limit",
         "Income limit YoY", "Asset limit YoY"),
        ((item["financial_year"], date.fromisoformat(item["effective_date"]),
          item["monthly_income_limit_hkd"], item["net_asset_limit_hkd"],
          relative_change(f"D{row}", f"D{row-1}") if row > cap_first else None,
          relative_change(f"E{row}", f"E{row-1}") if row > cap_first else None)
         for row, item in enumerate(caps, cap_first)),
        {3: "yyyy-mm-dd", 4: CURRENCY, 5: CURRENCY, 6: PERCENT, 7: PERCENT},
    )
    _, last = table(
        sheet, last + 2, "General waiting time and non-elderly single backlog",
        ("Period", "General wait (years)", "Waiting-time measure",
         "General applications", "QPS one-person applications"),
        records(prh["prh_waiting_time_series"], "period", "general_wait_years",
                "type", "general_applications", "qps_1p_applications"),
        {3: DECIMAL, 5: COUNT, 6: COUNT},
    )
    note(sheet, last + 1, "Source: Hong Kong Housing Authority. The general wait excludes non-elderly singles under the Quota and Points System (QPS). The traditional and composite series have different coverage.", 9)
    qps = prh["qps_structural_rules"]
    _, last = table(
        sheet, last + 3, "Quota and Points System benchmarks", ("Measure", "Value"),
        [
            ("Annual allocation cap (flats)", qps["annual_quota_cap_units"]),
            ("Annual allocation cap (share)", percent(qps["annual_quota_cap_pct"])),
            ("Under-30 applications, 2019/20", qps["under_30_applications_2019_20"]),
            ("Under-30 applications, 2023/24", qps["under_30_applications_2023_24"]),
            ("Under-30 applications change, as reported", percent(qps["under_30_applications_change_2019_to_2024_pct"])),
            ("Under-30 new registrations change", percent(qps["under_30_new_registrations_change_pct"])),
        ],
        {3: COUNT},
    )
    for row in (last - 4, last - 1, last):
        sheet.cell(row, 3).number_format = PERCENT

    sdu = prh["subdivided_units"]
    start = last + 2
    sdu_first = start + 3
    _, last = table(
        sheet, start, "Subdivided units (SDUs) and Basic Housing Units (BHUs)",
        ("Benchmark", "Value"),
        [
            ("SDUs (2021 Census)", sdu["census_2021_units"]),
            ("SDUs (official estimate)", sdu["official_estimate_units"]),
            ("Estimated residents", sdu["estimated_residents"]),
            ("SDU median floor area (m²)", sdu["median_floor_area_sqm"]),
            ("SDU median floor area (sq ft)", sdu["median_floor_area_sqft"]),
            ("Hong Kong overall median floor area (m²)", sdu["overall_hk_median_floor_area_sqm"]),
            ("SDU median as share of overall median area", f'=IFERROR(C{sdu_first+3}/C{sdu_first+5},"n.a.")'),
            ("SDU median monthly rent", sdu["median_monthly_rent_hkd"]),
            ("Task Force benchmark monthly rent", sdu["task_force_benchmark_rent_hkd"]),
            ("Median rent-to-income ratio, all SDUs", percent(sdu["rent_to_income_ratio_all_sdu_pct"])),
            ("Median rent-to-income ratio, one-person SDUs", percent(sdu["rent_to_income_ratio_1p_sdu_pct"])),
            ("BHU minimum floor area (m²)", sdu["bhu_minimum_area_sqm"]),
        ],
        {3: COUNT},
    )
    for offset, fmt in {3: DECIMAL, 4: DECIMAL, 5: DECIMAL, 6: PERCENT,
                        7: CURRENCY, 8: CURRENCY, 9: PERCENT, 10: PERCENT,
                        11: DECIMAL}.items():
        sheet.cell(sdu_first + offset, 3).number_format = fmt
    note(sheet, last + 1, "Sources: C&SD 2021 Population Census and the Housing Bureau's Task Force on Tackling the Issue of Subdivided Units.", 9)
    return market_rows, cap_rows, last + 3


def labour_sheet(sheet, data, cap_ref):
    labour = data["wages_and_labour_series"]
    wages = labour["median_monthly_earnings_excl_fdh_hkd"]
    wage_start, wage_end = table(
        sheet, 5, "C&SD median monthly earnings excluding foreign domestic helpers (FDHs)",
        ("Year", "Ages 15–24", "Ages 25–34", "Overall ages 15+"),
        records(wages, "year", "age_15_24", "age_25_34", "overall_15_plus"),
        {2: YEAR, 3: CURRENCY, 4: CURRENCY, 5: CURRENCY},
    )
    wage_rows = {item["year"]: row for row, item in enumerate(wages, wage_start)}
    _, last = table(
        sheet, wage_end + 2, "Earnings growth, 2015–2025",
        ("Measure", "Ages 15–24", "Ages 25–34", "Overall ages 15+"),
        [
            ("10-year change", *(relative_change(f"{col}{wage_end}", f"{col}{wage_start}") for col in "CDE")),
            ("Compound annual growth rate",
             *(f'=IFERROR(({col}{wage_end}/{col}{wage_start})^(1/(B{wage_end}-B{wage_start}))-1,"n.a.")'
               for col in "CDE")),
        ],
        {3: PERCENT, 4: PERCENT, 5: PERCENT},
    )
    comparison = labour["income_cliff_comparison_2025_2026"]
    start = last + 2
    comparison_first = start + 3
    wage_latest = wage_rows[2025]
    amounts = (f"={cap_ref}", f"=C{wage_latest}", comparison[2]["monthly_hkd"],
               comparison[3]["monthly_hkd"], f"=E{wage_latest}", f"=D{wage_latest}",
               comparison[6]["monthly_hkd"])
    cliff_base = f"$C${comparison_first}"
    _, last = table(
        sheet, start, "Income cliff benchmarks",
        ("Benchmark", "Monthly amount", "Delta vs. 1P PRH cap", "Meets 1P PRH income test?", "Source"),
        ((item["benchmark"], amount, f"=C{row}-{cliff_base}",
          f'=IF(C{row}<={cliff_base},"Within income limit","Above income limit")' if i != 2
          else "n/a (expenditure)", item["source"])
         for i, (row, item, amount) in enumerate(zip(range(comparison_first, comparison_first + len(comparison)),
                                                     comparison, amounts, strict=True))),
        {3: CURRENCY, 4: CURRENCY},
    )
    mark_above_limit(sheet, f"D{comparison_first}:E{last}", f'$E{comparison_first}="Above income limit"')
    note(sheet, last + 1, "The result covers the income test only. The Lingnan/Oxfam benchmark measures expenditure. The UGC mean and JIJIS advertised midpoint use different bases.", 6)

    start = last + 3
    unemployment = labour["youth_unemployment_pct"]
    unemp_first, last = table(
        sheet, start, "C&SD youth unemployment",
        ("Year", "Ages 15–19", "Ages 20–24", "Ages 25–29", "Overall ages 15+", "Ages 20–24 / overall"),
        ((item["year"], *(percent(item[key]) for key in ("age_15_19", "age_20_24", "age_25_29", "overall_15_plus")),
          f'=IF(COUNT(D{row},F{row})<2,"n.a.",IFERROR(D{row}/F{row},"n.a."))')
         for row, item in enumerate(unemployment, start + 3)),
        {2: YEAR, 3: PERCENT, 4: PERCENT, 5: PERCENT, 6: PERCENT, 7: RATIO},
    )
    unemp_rows = {item["year"]: row for row, item in enumerate(unemployment, unemp_first)}
    note(sheet, last + 1, "Source: C&SD Table 210-06401. Missing age-specific observations are blank.", 7)

    hours = labour["working_hours"]
    _, last = table(
        sheet, last + 3, "Working hours and rankings",
        ("Benchmark", "Value", "Source"),
        [
            ("Median weekly hours, excluding FDHs (2025)", hours["csd_2025_median_excl_fdh_hrs"], "C&SD Table 210-06312"),
            ("Median weekly hours, including FDHs (2025)", hours["csd_2025_median_incl_fdh_hrs"], "C&SD Table 210-06312"),
            ("Retail and hospitality peak weekly hours (2025)", hours["csd_2025_retail_hospitality_peak_hrs"], "C&SD Table 210-06312"),
            ("Average weekly hours in global comparison", hours["ubs_global_avg_hrs"], "UBS Prices and Earnings"),
            ("Longest hours rank among 71 cities", hours["ubs_global_rank_of_71"], "UBS Prices and Earnings"),
            ("Overwork rank among 100 cities", hours["kisi_overworked_rank_of_100"], "Kisi Work–Life Balance Index"),
            ("Full-time workers above 48 weekly hours", percent(hours["kisi_over_48hrs_pct"]), "Kisi Work–Life Balance Index"),
            ("Universal statutory working-hours cap", hours["statutory_max_hours_cap"], "Hong Kong labour framework"),
        ],
        {3: DECIMAL},
    )
    for offset, fmt in {4: PRECISE, 3: COUNT, 2: COUNT, 1: PERCENT, 0: "General"}.items():
        sheet.cell(last - offset, 3).number_format = fmt
    sheet.cell(last, 3).alignment = Alignment(vertical="center", wrap_text=True, indent=1)

    demographics = data["demographics_series"]
    demo_first, demo_end = table(
        sheet, last + 2, "C&SD fertility and median age at first marriage",
        ("Year", "Total fertility rate", "Men (years)", "Women (years)"),
        records(demographics, "year", "tfr", "male_first_marriage_age", "female_first_marriage_age"),
        {2: YEAR, 3: PRECISE, 4: DECIMAL, 5: DECIMAL},
    )
    _, last = table(
        sheet, demo_end + 2, "Net migration",
        ("Period", "Net movement"), records(data["net_migration_windows"], "window", "net_movement"),
        {3: COUNT},
    )
    return wage_rows, unemp_rows, (demo_first, demo_end), comparison_first, last + 2


def mark_above_limit(sheet, area, formula):
    sheet.conditional_formatting.add(
        area, FormulaRule(formula=[formula],
                          fill=PatternFill("solid", fgColor=CRIMSON, bgColor=CRIMSON),
                          font=Font(name=BODY, bold=True, color=WHITE)),
    )


def survey_sheet(sheet, data):
    surveys = data["youth_surveys_compendium"]
    first, last = table(
        sheet, 5, "Hong Kong survey compendium",
        ("ID", "Organization", "Year", "Study", "Sample n", "Target group",
         "Methodology", "Key metric", "Exact %", "Secondary findings", "Source URL"),
        ((item["id"], item["organization"], item["year"], item["title"],
          item["sample_n"], item["target_group"], item["sampling_method"],
          item["key_metric_label"], percent(item["key_metric_pct"]),
          item["secondary_metrics"], item["url"]) for item in surveys),
        {4: YEAR, 6: COUNT, 10: PERCENT}, urls=(12,),
    )
    sheet.add_table(Table(displayName="YouthSurveys", ref=f"B{first-1}:L{last}"))
    direct = ",".join(survey_pct(sid) for sid in ("S01", "S02", "S03"))
    workforce = ",".join(survey_pct(sid) for sid in ("S11", "S12", "S13"))
    start = last + 2
    summary_first, last = table(
        sheet, start, "Survey coverage and descriptive summaries",
        ("Measure", "Value", "Interpretation"),
        [
            ("Survey count", "=COUNTA(YouthSurveys[ID])", "Studies"),
            ("Sum of reported sample sizes", "=SUM(YouthSurveys[Sample n])", "Sum of n, possible participant overlap"),
            ("Direct lying-flat average", f"=AVERAGE({direct})", "S01–S03, unweighted"),
            ("Direct lying-flat minimum", f"=MIN({direct})", "S01–S03"),
            ("Direct lying-flat maximum", f"=MAX({direct})", "S01–S03"),
            ("Workplace headline average", f"=AVERAGE({workforce})", "S11–S13, unweighted"),
        ],
        {3: PERCENT},
    )
    for row in (summary_first, summary_first + 1):
        sheet.cell(row, 3).number_format = COUNT
    note(sheet, last + 1, "The averages summarize study headlines with different questions and samples. Each study counts equally in the average. Some URLs identify publishers rather than individual reports.", 9)
    _, last = table(
        sheet, last + 3, "HKFYG Youth Value Indicators negative life outlook",
        ("Year", "Negative life outlook"), ((item["year"], percent(item["negative_life_outlook_pct"]))
                                          for item in data["hkfyg_outlook_trend"]),
        {2: YEAR, 3: PERCENT},
    )


def survey_pct(survey_id):
    return f'INDEX(YouthSurveys[Exact %],MATCH("{survey_id}",YouthSurveys[ID],0))'


def policy_sheet(sheet, data):
    _, last = table(
        sheet, 5, "Regional comparison",
        ("Region", "Local term", "Primary trigger", "Core behavior", "Housing and welfare", "Institutional response"),
        records(data["comparative_east_asia_matrix"], "region", "local_term", "primary_trigger",
                "core_behavior", "housing_welfare_nexus", "institutional_response"),
    )
    table(
        sheet, last + 2, "HKSAR policy measures and empirical critiques",
        ("Policy", "Period", "Agency", "Key measures", "Empirical critique"),
        records(data["policy_responses"], "policy", "year", "agency", "key_measures", "empirical_critique"),
    )


def source_sheet(sheet, data):
    _, last = table(
        sheet, 5, "Academic and Legislative Council references",
        ("ID", "Citation", "DOI or URL"),
        records(data["academic_citations"], "id", "citation", "doi_or_url"), urls=(4,),
    )
    _, last = table(
        sheet, last + 2, "Cultural glossary",
        ("Term", "Definition", "Source-language spelling", "Pronunciation"),
        records(data["cultural_glossary"], "term", "meaning", "chinese", "pronunciation"),
    )
    table(
        sheet, last + 2, "Methodological limitations",
        ("Item", "Limitation"), enumerate(data["methodological_limitations"], 1), {2: YEAR},
    )


def chart_axes(chart, gridlines=True):
    for axis in (chart.x_axis, chart.y_axis):
        axis.delete = False
        axis.tickLblPos = "low"
        axis.majorTickMark = "none"
        axis.minorTickMark = "none"
        axis.spPr = GraphicalProperties(ln=LineProperties(solidFill=RULE))
    chart.x_axis.numFmt = YEAR
    chart.x_axis.majorGridlines = None
    chart.y_axis.majorGridlines = (
        ChartLines(spPr=GraphicalProperties(ln=LineProperties(solidFill=RULE))) if gridlines else None
    )


def finish_charts(housing, labour, market_rows, housing_chart_row, demo, labour_chart_row, comparison_first):
    first, last = min(market_rows.values()), max(market_rows.values())
    line = LineChart()
    line.title = "Hong Kong housing price-to-income multiple"
    line.y_axis.numFmt = RATIO
    line.y_axis.scaling.min = 0
    line.legend = None
    chart_axes(line)
    line.style = 2
    line.width, line.height = 16, 9
    line.add_data(Reference(housing, min_col=4, min_row=first, max_row=last))
    line.set_categories(Reference(housing, min_col=2, min_row=first, max_row=last))
    line.series[0].graphicalProperties.line.solidFill = TEAL
    line.series[0].graphicalProperties.line.width = 28575
    line.series[0].smooth = False
    line.series[0].marker.symbol = "circle"
    line.series[0].marker.size = 5
    line.series[0].marker.graphicalProperties.solidFill = TEAL
    line.series[0].marker.graphicalProperties.line.solidFill = TEAL
    band(housing, housing_chart_row, "Housing affordability and youth earnings", 9)
    housing.add_chart(line, f"B{housing_chart_row+2}")

    start = housing_chart_row + 27
    benchmark_first, benchmark_last = table(
        housing, start, "Chart values for the income-cap comparison", ("Benchmark", "Monthly amount"),
        ((label, f"={link(labour, f'C{comparison_first+offset}')}")
         for label, offset in (("1P PRH limit", 0), ("Ages 15–24 median", 1),
                               ("Ages 25–34 median", 5))),
        {3: CURRENCY},
    )
    bars = BarChart()
    bars.type = "bar"
    bars.title = "1P PRH income limit vs. median wages"
    bars.y_axis.numFmt = CURRENCY
    bars.y_axis.scaling.min = 0
    bars.x_axis.scaling.orientation = "maxMin"
    bars.y_axis.crosses = "max"
    bars.legend = None
    chart_axes(bars, gridlines=False)
    bars.x_axis.numFmt = "General"
    bars.y_axis.tickLblPos = "none"
    bars.style = 2
    bars.width, bars.height = 16, 9
    bars.add_data(Reference(housing, min_col=3, min_row=benchmark_first, max_row=benchmark_last))
    categories = Reference(housing, min_col=2, min_row=benchmark_first, max_row=benchmark_last)
    bars.series[0].cat = AxDataSource(strRef=StrRef(f=str(categories)))
    for index, color in enumerate((CRIMSON, TEAL, TEAL)):
        point = DataPoint(idx=index)
        point.graphicalProperties.solidFill = color
        point.graphicalProperties.line.noFill = True
        bars.series[0].data_points.append(point)
    bars.dataLabels = DataLabelList(
        showVal=True, showLegendKey=False, showCatName=False, showSerName=False,
        showPercent=False, showBubbleSize=False, dLblPos="outEnd", numFmt=CURRENCY,
    )
    housing.add_chart(bars, f"F{housing_chart_row+2}")
    housing.print_area = ["B1:I42", f"B43:I{benchmark_last}"]

    demo_first, demo_last = demo
    fertility = BarChart()
    fertility.title = "Hong Kong total fertility rate (children per woman)"
    fertility.y_axis.scaling.min = 0
    fertility.y_axis.numFmt = DECIMAL
    fertility.legend = None
    chart_axes(fertility)
    fertility.style = 2
    fertility.width, fertility.height = 22, 10
    fertility.add_data(Reference(labour, min_col=3, min_row=demo_first, max_row=demo_last))
    fertility.set_categories(Reference(labour, min_col=2, min_row=demo_first, max_row=demo_last))
    fertility.series[0].graphicalProperties.solidFill = TEAL
    fertility.series[0].graphicalProperties.line.noFill = True
    band(labour, labour_chart_row, "Fertility trend", 7)
    labour.add_chart(fertility, f"B{labour_chart_row+2}")
    labour.print_area = ["B1:G30", "B32:G54", f"B56:G{labour_chart_row+29}"]


def dashboard_sheet(sheet, housing, labour, data, market_rows, cap_ref, wage_rows, unemp_rows, demo):
    current_multiple = link(housing, f"D{market_rows[2025]}")
    all_multiples = link(housing, f"D{market_rows[2019]}:D{market_rows[2025]}")
    demo_first, demo_end = demo
    formulas = [
        f"={current_multiple}",
        f"={survey_pct('S07')}",
        f"={survey_pct('S03')}",
        f"={survey_pct('S01')}",
        f"={cap_ref}",
        f"={survey_pct('S11')}",
        f"={survey_pct('S08')}",
        f"={link(labour, f'C{demo_end}')}",
    ]
    kpis = data["headline_kpis"]
    first, last = table(
        sheet, 5, "Headline indicators",
        ("Indicator", "Value", "Unit", "Reference period", "Source", "Published context"),
        ((kpi["label"], formula, kpi["unit"], kpi["period"], kpi["source"], kpi["context"])
         for kpi, formula in zip(kpis, formulas, strict=True)),
        {3: PERCENT},
    )
    for offset, fmt in {0: RATIO, 4: CURRENCY, 7: PRECISE}.items():
        sheet.cell(first + offset, 3).number_format = fmt
    for row in range(first, last + 1):
        sheet.cell(row, 3).font = Font(name=BODY, bold=True, size=10, color=DARK)
    start = last + 2
    _, last = table(
        sheet, start, "Derived indicators",
        ("Indicator", "Value", "Unit", "Inputs"),
        [
            ("PRH income cliff gap", f"={link(labour, f'C{wage_rows[2025]}')}-{cap_ref}", "HKD/month",
             "2025 earnings median, ages 15–24, less the 2026/27 limit"),
            ("Youth-to-overall unemployment multiplier", f"={link(labour, f'G{unemp_rows[2025]}')}", "Multiple",
             "2025 ages 20–24 divided by overall ages 15+"),
            ("Demographia peak-to-current change", f'=IFERROR({current_multiple}/MAX({all_multiples})-1,"n.a.")', "Relative change",
             "2025 multiple divided by the 2019–2025 peak, less one"),
            ("Total fertility rate 10-year change",
             relative_change(link(labour, f"C{demo_end}"), link(labour, f"C{demo_first}")), "Relative change",
             "2025 divided by 2015, less one"),
        ],
        {3: PERCENT},
    )
    sheet.cell(start + 3, 3).number_format = CURRENCY
    sheet.cell(start + 4, 3).number_format = RATIO
    mark_above_limit(sheet, f"C{start+3}", f"C{start+3}>0")
    band(sheet, last + 2, "Executive summary", 7)
    for row, paragraph in enumerate((
        "Direct lying-flat responses span three distinct cohorts and behaviors. The housing and grassroots surveys also report majorities rejecting the stated form of withdrawal.",
        "Median youth earnings exceed the one-person PRH income limit. Private rents and prices have moved differently relative to 2019, and the general PRH wait excludes non-elderly singles in QPS.",
        "Burnout, quiet quitting and upward-mobility pessimism capture different experiences. Read these alongside contributors' sense of usefulness and the survey caveats.",
    ), last + 4):
        note(sheet, row, paragraph, 7)
        sheet.cell(row, 2).fill = fill(MUTED)
        sheet.cell(row, 2).font = Font(name=BODY, size=10, color=DARK)
    sheet.print_area = f"B1:G{last+6}"


def build(data):
    book = Workbook()
    book.remove(book.active)
    book.properties.title = data["meta"]["project_title"]
    book.properties.subject = "Hong Kong youth, housing, labour and social mobility"
    book.calculation = CalcProperties(calcMode="autoNoTable", fullCalcOnLoad=True,
                                      iterate=True, iterateCount=100, iterateDelta=.001)
    dashboard = worksheet(book, "1_Executive_Dashboard", "Lying Flat in Hong Kong",
                          "Evidence dashboard for Hong Kong youth, housing and work, 2015–2026",
                          (44, 17, 20, 34, 36, 54))
    housing = worksheet(book, "2_Housing_PRH_SDU", "Housing affordability and public rental housing",
                        "Market trends, one-person PRH limits, waiting times and subdivided units",
                        (44, 23, 25, 22, 24, 24, 22, 22))
    labour = worksheet(book, "3_Wages_Labour_Demographics", "Earnings, work and demographics",
                       "Selected observations from 2015–2025 and the 2026/27 PRH threshold",
                       (49, 22, 24, 27, 34, 23))
    surveys = worksheet(book, "4_Youth_Surveys_14", "Hong Kong youth and workplace surveys",
                        "Study definitions, sampling and source links for S01–S14",
                        (14, 32, 29, 36, 15, 30, 34, 34, 15, 49, 45), freeze="D8")
    policies = worksheet(book, "5_East_Asia_and_Policies", "Regional comparison and Hong Kong policy",
                         "Five comparison regions and six HKSAR policy measures",
                         (32, 28, 37, 44, 44, 44))
    sources = worksheet(book, "6_Sources_and_Caveats", "References, glossary and limitations",
                        "Citations A01–A10 and the definitions and caveats used in the research",
                        (32, 81, 51, 41))
    market_rows, cap_rows, chart_row = housing_sheet(housing, data)
    cap_ref = link(housing, f"D{cap_rows['2026/27']}")
    wages, unemp, demo, comparison_first, labour_chart_row = labour_sheet(labour, data, cap_ref)
    survey_sheet(surveys, data)
    policy_sheet(policies, data)
    source_sheet(sources, data)
    surveys.print_area = ["B1:L21", "B23:I39"]
    policies.print_area = "B1:G22"
    sources.print_area = ["B1:E17", "B19:E40"]
    dashboard_sheet(dashboard, housing, labour, data, market_rows, cap_ref, wages, unemp, demo)
    finish_charts(housing, labour, market_rows, chart_row, demo, labour_chart_row, comparison_first)
    return book


if __name__ == "__main__":
    source = json.loads((ROOT / "data/master_data.json").read_text(encoding="utf-8"))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    build(source).save(OUTPUT)
    print(OUTPUT)
