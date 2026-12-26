"""Build attendance_analysis.xlsx - the Excel version of the HR attendance dashboard.

Sheets: Read me | Summary (formulas + charts) | Attendance (raw register)

Run:  python build_workbook.py
"""
import csv
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import LineChart, BarChart, Reference

NAVY = "1F3864"

with open("attendance.csv", newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
N = len(rows)
END = N + 1

wb = Workbook()
ws = wb.active
ws.title = "Summary"
ws.sheet_view.showGridLines = False
ws["A1"] = "Attendance 2025 - summary"
ws["A1"].font = Font(bold=True, size=16, color=NAVY)
ws["A2"] = "Sample data: invented employees. Every figure below is a formula over the Attendance sheet."
ws["A2"].font = Font(size=9, color="595959")

ws["A4"] = "Measure"
ws["B4"] = "Value"
for c in ("A4", "B4"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)

kpis = [
    ("Records", f'=COUNTA(Attendance!$A$2:$A${END})', '#,##0'),
    ("Attendance rate", f'=IFERROR(COUNTIF(Attendance!$F$2:$F${END},"<>Absent")/COUNTA(Attendance!$A$2:$A${END}),0)', '0.0%'),
    ("Absence rate", f'=IFERROR(COUNTIF(Attendance!$F$2:$F${END},"Absent")/COUNTA(Attendance!$A$2:$A${END}),0)', '0.0%'),
    ("Late arrivals", f'=COUNTIF(Attendance!$F$2:$F${END},"Late")', '#,##0'),
    ("Average late minutes", f'=IFERROR(AVERAGEIF(Attendance!$F$2:$F${END},"Late",Attendance!$G$2:$G${END}),0)', '#,##0.0'),
    ("Employees", f'=SUMPRODUCT(1/COUNTIF(Attendance!$A$2:$A${END},Attendance!$A$2:$A${END}))', '#,##0'),
]
for i, (label, formula, fmt) in enumerate(kpis):
    r = 5 + i
    ws.cell(row=r, column=1, value=label)
    cell = ws.cell(row=r, column=2, value=formula)
    cell.number_format = fmt
    cell.font = Font(bold=True, size=11, color=NAVY)

# department table
ws["D4"] = "Department"
ws["E4"] = "Absence rate"
ws["F4"] = "Late rate"
ws["G4"] = "Records"
for c in ("D4", "E4", "F4", "G4"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)
depts = ["Warehouse", "Sales", "Operations", "HR", "Finance", "IT"]
for i, dept in enumerate(depts):
    r = 5 + i
    ws.cell(row=r, column=4, value=dept)
    ws.cell(row=r, column=5, value=f'=IFERROR(COUNTIFS(Attendance!$C$2:$C${END},$D{r},Attendance!$F$2:$F${END},"Absent")/$G{r},0)').number_format = '0.0%'
    ws.cell(row=r, column=6, value=f'=IFERROR(COUNTIFS(Attendance!$C$2:$C${END},$D{r},Attendance!$F$2:$F${END},"Late")/$G{r},0)').number_format = '0.0%'
    ws.cell(row=r, column=7, value=f'=COUNTIF(Attendance!$C$2:$C${END},$D{r})').number_format = '#,##0'

# monthly table
ws["D12"] = "Month"
ws["E12"] = "Attendance rate"
ws["F12"] = "Late rate"
for c in ("D12", "E12", "F12"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)
for m in range(1, 13):
    r = 12 + m
    ws.cell(row=r, column=4, value=date(2025, m, 1)).number_format = 'mmm'
    rng = f'Attendance!$D$2:$D${END}'
    ws.cell(row=r, column=5, value=(
        f'=IFERROR(COUNTIFS({rng},">="&DATE(2025,{m},1),{rng},"<="&EOMONTH(DATE(2025,{m},1),0),'
        f'Attendance!$F$2:$F${END},"<>Absent")/COUNTIFS({rng},">="&DATE(2025,{m},1),{rng},"<="&EOMONTH(DATE(2025,{m},1),0)),0)')).number_format = '0.0%'
    ws.cell(row=r, column=6, value=(
        f'=IFERROR(COUNTIFS({rng},">="&DATE(2025,{m},1),{rng},"<="&EOMONTH(DATE(2025,{m},1),0),'
        f'Attendance!$F$2:$F${END},"Late")/COUNTIFS({rng},">="&DATE(2025,{m},1),{rng},"<="&EOMONTH(DATE(2025,{m},1),0)),0)')).number_format = '0.0%'

for col, w in zip("ABCDEFG", [22, 16, 3, 16, 16, 12, 12]):
    ws.column_dimensions[col].width = w

c1 = LineChart()
c1.title = "Attendance rate by month"
c1.height, c1.width = 7.5, 15
c1.y_axis.numFmt = '0%'
c1.add_data(Reference(ws, min_col=5, min_row=12, max_row=24), titles_from_data=True)
c1.set_categories(Reference(ws, min_col=4, min_row=13, max_row=24))
ws.add_chart(c1, "D27")

c2 = BarChart()
c2.type = "bar"
c2.title = "Absence rate by department"
c2.legend = None
c2.height, c2.width = 7.5, 11
c2.add_data(Reference(ws, min_col=5, min_row=4, max_row=10), titles_from_data=True)
c2.set_categories(Reference(ws, min_col=4, min_row=5, max_row=10))
ws.add_chart(c2, "D42")

# attendance register
data = wb.create_sheet("Attendance")
headers = ["Employee ID", "Employee", "Department", "Date", "Weekday", "Status", "Late minutes"]
data.append(headers)
for c in range(1, len(headers) + 1):
    cell = data.cell(row=1, column=c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=NAVY)
for r in rows:
    data.append([r["employee_id"], r["employee_name"], r["department"], date.fromisoformat(r["date"]),
                 r["weekday"], r["status"], int(r["late_minutes"])])
for i, w in enumerate([12, 20, 14, 11, 10, 10, 13], start=1):
    data.column_dimensions[get_column_letter(i)].width = w
for r in range(2, END + 1):
    data.cell(row=r, column=4).number_format = 'yyyy-mm-dd'
data.freeze_panes = "A2"
t = Table(displayName="tblAttendance", ref=f"A1:G{END}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
data.add_table(t)

rm = wb.create_sheet("Read me")
rm["A1"] = "Attendance workbook"
rm["A1"].font = Font(bold=True, size=15, color=NAVY)
lines = [
    ("What this is", "The Excel version of the attendance dashboard: same register, same questions, formulas and native charts."),
    ("Sheets", "Summary holds the rates, the department and monthly tables and two charts. Attendance holds the raw register as an Excel table."),
    ("How to refresh", "Replace the rows in Attendance and Summary recalculates. Rates count late as present: an employee who arrives late is at work."),
    ("Data", f"{N:,} attendance records for 45 invented employees over the 2025 working week (Sunday to Thursday). Nothing real."),
]
row = 3
for label, text in lines:
    rm.cell(row=row, column=1, value=label).font = Font(bold=True, size=10)
    c = rm.cell(row=row, column=2, value=text)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    row += 1
rm.column_dimensions["A"].width = 18
rm.column_dimensions["B"].width = 100

wb.calculation.fullCalcOnLoad = True
wb.save("attendance_analysis.xlsx")
print("saved attendance_analysis.xlsx with", N, "records")
