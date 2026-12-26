# HR attendance dashboard

![Attendance 2025](dashboard.png)

**The question:** are people at work, who is not, and where should HR look first?

A one-page view of a year of attendance for an invented company: the attendance rate, absence, late
arrivals, absence by department and how lateness moves across the week.

## Headline numbers (sample data)

| Measure | Value |
| --- | --- |
| Employees | 45 |
| Attendance records | 11,295 (working week Sunday to Thursday, 2025) |
| Attendance rate | 93.8% |
| Absence rate | 6.2% (701 absent days) |
| Late arrivals | 1,118 records, 9.9% of all records, 16 minutes on average |
| Worst department | Warehouse, 9.1% absence |
| Best department | IT, 2.4% absence |
| Lateness by weekday | 8.7% Monday to 10.5% Tuesday, flat across the week |

Absence is concentrated: Warehouse (9.1%), Sales (7.1%) and Operations (6.6%) sit well above Finance
(3.5%) and IT (2.4%), and the gap is wide enough to act on. Lateness barely moves across the working
week, which points at the start of the day rather than at any particular weekday.

## What is in this repository

| File | What it is |
| --- | --- |
| `dashboard.png` | The dashboard, 1600x900, dark theme |
| `dashboard.py` | Python that reads the data and renders the image (pandas + matplotlib) |
| `generate_data.py` | The script that produced the sample dataset, seeded so it is reproducible |
| `attendance.csv` | The dataset, 11,295 attendance records |
| `build_workbook.py` | Builds the Excel version of the same analysis |
| `attendance_analysis.xlsx` | Excel workbook: formulas, department and monthly tables, two native charts |

## The data

`attendance.csv` - one row per employee per working day, 11,295 rows:

`employee_id`, `employee_name`, `department`, `date`, `weekday`, `status`, `late_minutes`

`status` is `Present`, `Late` or `Absent`. An employee who arrives late counts as at work, which is
why the attendance rate is present plus late over all records.

**All of it is invented.** The employees, departments and days are synthetic sample data generated for
this dashboard. No real person or company appears in the file.

## Run it

```bash
pip install pandas matplotlib
python generate_data.py     # writes attendance.csv
python dashboard.py         # writes dashboard.png
```

The Excel workbook is rebuilt with:

```bash
pip install openpyxl
python build_workbook.py    # writes attendance_analysis.xlsx
```

## Excel version

`attendance_analysis.xlsx` answers the same questions in Excel: the `Attendance` sheet holds the
register as an Excel table, and the `Summary` sheet computes the rates with `COUNTIF`, `COUNTIFS`,
`AVERAGEIF` and `EOMONTH`, with a line chart of the monthly attendance rate and a bar chart of absence
by department. Replace the rows in `Attendance` and the summary recalculates. The workbook figures
match the dashboard exactly.
