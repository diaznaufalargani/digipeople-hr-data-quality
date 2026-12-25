"""Reconstruct the DigiPeople classroom cleanup and compare it with the reference."""
import argparse
import csv
import statistics as stats
import sys
from collections import Counter
from pathlib import Path

CATEGORIES = ("Gender", "Origin", "EducationField", "JobRole", "MaritalStatus")
NUMERIC = ("DistanceFromHome", "TeamWork", "JobInvolvement", "JobLevel",
           "TechnicalSkill", "NumCompaniesWorked", "PerformanceRating",
           "RelationshipSatisfaction", "TotalWorkingYears", "TrainingTimesLastYear",
           "YearsAtCompany", "YearsInCurrentRole", "YearsSinceLastPromotion",
           "YearsWithCurrManager")
MAPS = {"Gender": {"M": "Male", "F": "Female"},
        "EducationField": {"T": "Technology", "B": "Business", "D": "Data"}}
# Known error markers in this teaching exercise, not general HR rules.
MARKERS = {111, 555, 666, 999, 1234, 3000, "c"}


def read_book(path):
    from openpyxl import load_workbook
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheets = []
        for sheet in workbook.worksheets[:2]:
            rows = sheet.iter_rows(min_row=2, max_col=27, values_only=True)
            fields = next(rows)
            if len(set(fields)) != 27 or not {"No", "EmployeeNumber", *CATEGORIES, *NUMERIC} <= set(fields):
                raise ValueError("Unexpected workbook columns")
            sheets.append([dict(zip(fields, row)) for row in rows if isinstance(row[0], int)])
        return sheets
    finally:
        workbook.close()


def index(rows):
    by_id = {row["EmployeeNumber"]: row for row in rows}
    if not rows or None in by_id or len(rows) != len(by_id):
        raise ValueError("Expected unique, nonempty employee IDs")
    return by_id


def clean(rows):
    index(rows)
    result = [r.copy() for r in rows]
    changes = {}
    for field in CATEGORIES + NUMERIC:
        if field not in rows[0]:
            continue
        counts = Counter()
        for row in result:
            v = row[field]
            if v is None or v == "":
                counts["missing"] += 1
                row[field] = None
            elif field in NUMERIC and v in MARKERS:
                counts["anomaly"] += 1
                row[field] = None
            elif field in CATEGORIES:
                label = v.strip()
                if field == "Origin" and (len(label) == 1 or label.lower() in {"home", "office"}):
                    label = None
                row[field] = MAPS.get(field, {}).get(label, label)
                if v != row[field]:
                    counts["label"] += 1
        valid = [r[field] for r in result if r[field] is not None]
        if not valid:
            raise ValueError("No valid values for " + field)
        fill = stats.mode(valid) if field in CATEGORIES else stats.median(valid)
        for row in result:
            if row[field] is None:
                row[field] = fill
        changes[field] = counts
    return result, changes


def compare(actual, expected):
    left, right = index(actual), index(expected)
    if left.keys() != right.keys():
        raise ValueError("Reference IDs differ")
    if left != right:
        raise ValueError("Reference contains different cell values")


def demo():
    values = [("F ", "East", 3), ("M", "West", 3000), ("Female", "East", 2),
              (None, "office", 4), ("Female", None, None)]
    return [dict(EmployeeNumber=i, Gender=g, Origin=o, TeamWork=t)
            for i, (g, o, t) in enumerate(values, 1)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", nargs="?", type=Path)
    args = parser.parse_args()
    if args.workbook:
        original, reference = read_book(args.workbook)
    else:
        original = demo()
        print("Synthetic demonstration", file=sys.stderr)
    cleaned, report = clean(original)
    if args.workbook:
        compare(cleaned, reference)
        print("Reference matched.", file=sys.stderr)
    totals = sum(report.values(), Counter())
    print(f"{len(original)} rows, {sum(totals.values())} changed cells", file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["field", "missing", "label", "anomaly", "total"])
    for field, counts in [*report.items(), ("Total", totals)]:
        out.writerow([field, counts["missing"], counts["label"], counts["anomaly"], sum(counts.values())])

