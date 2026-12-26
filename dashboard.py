"""Build the HR attendance dashboard image from attendance.csv.

Run:  python dashboard.py      ->  dashboard.png (1600x900)
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.ticker as mtick

BG = "#0D1117"
PANEL = "#161B22"
BORDER = "#30363D"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
BLUE = "#58A6FF"
GREEN = "#3FB950"
AMBER = "#D29922"
RED = "#F85149"
PURPLE = "#A371F7"
GRID = "#21262D"

df = pd.read_csv("attendance.csv", parse_dates=["date"])
df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()

total = len(df)
present = (df["status"] == "Present").sum()
late = (df["status"] == "Late").sum()
absent = (df["status"] == "Absent").sum()
employees = df["employee_id"].nunique()
attendance_rate = (present + late) / total * 100
late_share = late / total * 100
absence_rate = absent / total * 100
avg_late = df.loc[df["status"] == "Late", "late_minutes"].mean()

monthly = df.groupby("month").apply(
    lambda g: pd.Series({
        "attendance": (g["status"] != "Absent").mean() * 100,
        "late": (g["status"] == "Late").mean() * 100,
    }), include_groups=False).reset_index()

by_dept = (df.groupby("department")
             .apply(lambda g: pd.Series({
                 "absence_rate": (g["status"] == "Absent").mean() * 100,
                 "late_rate": (g["status"] == "Late").mean() * 100,
                 "headcount": g["employee_id"].nunique(),
             }), include_groups=False)
             .sort_values("absence_rate"))

by_day = df.groupby("weekday").apply(
    lambda g: pd.Series({"late_rate": (g["status"] == "Late").mean() * 100}),
    include_groups=False).reindex(["Sun", "Mon", "Tue", "Wed", "Thu"])

fig = plt.figure(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor(BG)

fig.text(0.045, 0.945, "Attendance 2025", fontsize=27, fontweight="bold", color=TEXT)
fig.text(0.045, 0.905,
         f"Sample data  ·  {employees} invented employees, {len(df):,} attendance records, working days Sun-Thu 2025",
         fontsize=11, color=MUTED)
fig.text(0.955, 0.945, "HR operations", fontsize=13, color=MUTED, ha="right")

kpis = [
    ("Attendance rate", f"{attendance_rate:,.1f}%", GREEN, f"present or late, {total:,} records"),
    ("Absence rate", f"{absence_rate:,.1f}%", RED, f"{absent:,} absent days"),
    ("Late arrivals", f"{late:,}", AMBER, f"{late_share:,.1f}% of records, {avg_late:,.0f} min on average"),
    ("Employees", f"{employees}", BLUE, f"across {df['department'].nunique()} departments"),
]

tile_y, tile_h, tile_w, gap = 0.665, 0.145, 0.2155, 0.0145
for i, (label, value, colour, sub) in enumerate(kpis):
    x = 0.045 + i * (tile_w + gap)
    fig.patches.append(FancyBboxPatch((x, tile_y), tile_w, tile_h,
                                      boxstyle="round,pad=0.004,rounding_size=0.012",
                                      linewidth=1, edgecolor=BORDER, facecolor=PANEL,
                                      transform=fig.transFigure, zorder=1))
    fig.text(x + 0.016, tile_y + tile_h - 0.038, label, fontsize=10.5, color=MUTED, zorder=2)
    fig.text(x + 0.016, tile_y + 0.048, value, fontsize=23, fontweight="bold", color=colour, zorder=2)
    fig.text(x + 0.016, tile_y + 0.016, sub, fontsize=9.5, color=MUTED, zorder=2)

def panel(ax, title):
    ax.set_facecolor(PANEL)
    for spine in ax.spines.values():
        spine.set_color(BORDER)
    ax.tick_params(colors=MUTED, labelsize=9.5, length=0)
    ax.set_title(title, color=TEXT, fontsize=13, loc="left", pad=12)
    ax.grid(axis="y", color=GRID, linewidth=0.9)
    ax.set_axisbelow(True)

# monthly attendance
ax1 = fig.add_axes([0.045, 0.075, 0.485, 0.505])
panel(ax1, "Monthly attendance and lateness")
ax1.plot(monthly["month"], monthly["attendance"], color=GREEN, linewidth=2.4, marker="o",
         markersize=4, markerfacecolor=GREEN, markeredgecolor=BG)
ax1.plot(monthly["month"], monthly["late"], color=AMBER, linewidth=2.0, marker="o",
         markersize=3.5, markerfacecolor=AMBER, markeredgecolor=BG)
ax1.fill_between(monthly["month"], monthly["attendance"], color=GREEN, alpha=0.10)
ax1.set_ylim(0, 100)
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax1.set_xticks(monthly["month"])
ax1.set_xticklabels([d.strftime("%b") for d in monthly["month"]])
ax1.annotate("attendance", xy=(monthly["month"].iloc[3], monthly["attendance"].iloc[3]),
             xytext=(8, 10), textcoords="offset points", color=GREEN, fontsize=10, fontweight="bold")
ax1.annotate("late", xy=(monthly["month"].iloc[3], monthly["late"].iloc[3]),
             xytext=(8, -16), textcoords="offset points", color=AMBER, fontsize=10, fontweight="bold")

# absence by department
ax2 = fig.add_axes([0.625, 0.075, 0.165, 0.505])
panel(ax2, "Absence by department")
bars = ax2.barh(by_dept.index, by_dept["absence_rate"], color=RED, height=0.6)
bars[-1].set_color(RED)
ax2.set_xticks([])
ax2.grid(False)
ax2.set_xlim(0, by_dept["absence_rate"].max() * 1.32)
for y, (dept, row) in enumerate(by_dept.iterrows()):
    ax2.text(row["absence_rate"] + by_dept["absence_rate"].max() * 0.03, y,
             f"{row['absence_rate']:.1f}%", va="center", color=TEXT, fontsize=9.5)
ax2.tick_params(axis="y", labelsize=10)

# late arrivals by weekday
ax3 = fig.add_axes([0.825, 0.075, 0.135, 0.505])
panel(ax3, "Late by weekday")
ax3.bar(by_day.index, by_day["late_rate"], color=AMBER, width=0.6)
ax3.set_ylim(0, by_day["late_rate"].max() * 1.30)
ax3.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}%"))
for x, value in enumerate(by_day["late_rate"]):
    ax3.text(x, value + by_day["late_rate"].max() * 0.04, f"{value:.0f}%", ha="center",
             color=TEXT, fontsize=9)

fig.text(0.045, 0.025,
         "Built with Python (pandas, matplotlib) from attendance.csv  ·  all figures are synthetic",
         fontsize=9.5, color=MUTED)

fig.savefig("dashboard.png", facecolor=BG, dpi=100)
print(f"attendance {attendance_rate:.2f}% | absence {absence_rate:.2f}% | late {late} ({late_share:.1f}%) | avg late {avg_late:.1f} min")
print("by dept:", ", ".join(f"{d} {r['absence_rate']:.1f}%" for d, r in by_dept.iterrows()))
print("monthly attendance:", ", ".join(f"{d:%b} {v:.1f}%" for d, v in zip(monthly['month'], monthly['attendance'])))
print("late by weekday:", ", ".join(f"{d} {v:.1f}%" for d, v in by_day['late_rate'].items()))
