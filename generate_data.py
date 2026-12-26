"""Generate a synthetic attendance register for the HR dashboard.

Invented employees and departments. Run:  python generate_data.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(991144)

FIRST = ["Ahmed", "Mostafa", "Nour", "Salma", "Karim", "Hoda", "Youssef", "Mariam", "Tarek", "Rania",
         "Omar", "Dina", "Hassan", "Aya", "Sherif", "Menna", "Amr", "Yasmin", "Khaled", "Farida",
         "Mahmoud", "Reem", "Ali", "Nada", "Hany", "Sara", "Islam", "Heba", "Ashraf", "Rana"]
LAST = ["Fathy", "Nabil", "El-Sayed", "Ibrahim", "Kamal", "Rashad", "Salem", "Farouk", "Zaki", "Helmy",
        "Mansour", "Adel", "Sherif", "Gamal", "Tawfik"]

DEPARTMENTS = {
    "Operations": 12,
    "Warehouse": 10,
    "Sales": 9,
    "Finance": 6,
    "IT": 4,
    "HR": 4,
}
DEPT_ABSENCE = {"Operations": 0.05, "Warehouse": 0.08, "Sales": 0.06,
                "Finance": 0.03, "IT": 0.025, "HR": 0.035}
DEPT_LATE = {"Operations": 0.10, "Warehouse": 0.14, "Sales": 0.09,
             "Finance": 0.05, "IT": 0.04, "HR": 0.06}

employees = []
n = 0
used = set()
for dept, count in DEPARTMENTS.items():
    for _ in range(count):
        n += 1
        while True:
            name = f"{random.choice(FIRST)} {random.choice(LAST)}"
            if name not in used:
                used.add(name)
                break
        employees.append({"employee_id": f"EMP-{n:03d}", "employee_name": name, "department": dept})

# working days in 2025, Sunday to Thursday (Egyptian week), minus a rough holiday list
HOLIDAYS = {date(2025, 1, 7), date(2025, 1, 25), date(2025, 3, 20), date(2025, 3, 31),
            date(2025, 4, 21), date(2025, 5, 1), date(2025, 6, 6), date(2025, 6, 26),
            date(2025, 7, 6), date(2025, 9, 4), date(2025, 10, 6), date(2025, 12, 25)}
WORKDAYS = []
d = date(2025, 1, 1)
while d.year == 2025:
    if d.weekday() in (5, 6) and d not in HOLIDAYS:  # Sat=5, Sun=6 in Python; treat Sat/Sun as off
        pass
    if d.weekday() not in (4, 5) and d not in HOLIDAYS:  # Fri=4, Sat=5 off
        WORKDAYS.append(d)
    d += timedelta(days=1)

rows = []
for emp in employees:
    absence = DEPT_ABSENCE[emp["department"]]
    late = DEPT_LATE[emp["department"]]
    # a couple of employees are chronic absentees / latecomers, as in real registers
    personal = random.choice([0.6, 1.0, 1.0, 1.0, 1.6])
    for day in WORKDAYS:
        month_bias = 1.0 + (0.35 if day.month in (7, 8) else 0) + (0.2 if day.month == 1 else 0)
        r = random.random()
        if r < absence * personal * month_bias:
            status, late_minutes = "Absent", 0
        elif r < (absence * personal * month_bias) + late * personal:
            status, late_minutes = "Late", random.choices([5, 10, 15, 20, 25, 35, 45],
                                                          [0.22, 0.24, 0.20, 0.14, 0.10, 0.06, 0.04])[0]
        else:
            status, late_minutes = "Present", 0
        rows.append({
            "employee_id": emp["employee_id"],
            "employee_name": emp["employee_name"],
            "department": emp["department"],
            "date": day.isoformat(),
            "weekday": day.strftime("%a"),
            "status": status,
            "late_minutes": late_minutes,
        })

with open("attendance.csv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

present = sum(1 for r in rows if r["status"] == "Present")
late = sum(1 for r in rows if r["status"] == "Late")
absent = sum(1 for r in rows if r["status"] == "Absent")
print(f"wrote {len(rows)} records for {len(employees)} employees over {len(WORKDAYS)} working days")
print(f"present {present} late {late} absent {absent} -> attendance rate {(present+late)/len(rows)*100:.1f}%")
