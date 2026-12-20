import csv
from io import StringIO


def current_export():
    return "lot,units\nA,12\nB,7\n"


def proposed_export():
    return "lot,aisle,units\nA,3,12\nB,4,7\n"


def dashboard_total(data):
    return sum(int(row["units"]) for row in csv.DictReader(StringIO(data)))


def reorder_total(data):
    rows = csv.reader(StringIO(data))
    next(rows)
    return sum(int(row[1]) for row in rows)
