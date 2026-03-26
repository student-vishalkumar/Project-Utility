import csv
from io import BytesIO
import re
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

# REGRESSION_THRESHOLD = 10  # percent


# ==================================================
# Percentile Function
# ==================================================
def percentile(data, percent):
    if not data:
        return 0
    data = sorted(data)
    k = (len(data) - 1) * percent / 100
    f = int(k)
    c = min(f + 1, len(data) - 1)
    if f == c:
        return data[int(k)]
    d0 = data[f] * (c - k)
    d1 = data[c] * (k - f)
    return d0 + d1


# ==================================================
# LOAD JTL (Transaction row + APIs below it)
# ==================================================

def load_jtl(file_path):
    api_data = {}
    txn_data = {}

    with open(file_path, newline='', encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            label = row.get("label", "").strip()
            # response_msg = row.get("responseMessage", "")
            success = row.get("success", "").lower() == "true"
            elapsed = int(row.get("elapsed", 0))
            url = row.get("URL", "").strip().lower()

            # ==============================
            # Detect Transaction Row
            # ==============================
            if url == "null":

                if label not in txn_data:
                    txn_data[label] = {"times": [], "errors": 0}

                txn_data[label]["times"].append(elapsed)

                if not success:
                    txn_data[label]["errors"] += 1

                continue
            # ==============================
            # Detect API Row
            # ==============================
            else:
                # Ignore blank or malformed rows
                if not label:
                    continue

                if label not in api_data:
                    api_data[label] = {"times": [], "errors": 0}

                api_data[label]["times"].append(elapsed)

                if not success:
                    api_data[label]["errors"] += 1

    return api_data, txn_data





# ==================================================
# AGGREGATE
# ==================================================
def aggregate(data, include_p90=False):
    result = {}

    for key, value in data.items():
        times = value["times"]
        if not times:
            continue

        avg = sum(times) / len(times)
        max_rt = max(times)
        error_count = value["errors"]
        total = len(times)
        error_rate = (error_count / total) * 100 if total > 0 else 0

        entry = {
            "count": total,
            "avg": round(avg, 2),
            "max": max_rt,
            "errors": error_count,
            "error_rate": round(error_rate, 2)
        }

        if include_p90:
            entry["p90"] = round(percentile(times, 90), 2)

        result[key] = entry

    return result


# ==================================================
# COMPARE
# ==================================================
def compare(base, curr,  Regression_Threshold, include_p90=False):
    comparison = {}
    all_keys = set(base.keys()).union(set(curr.keys()))

    regressed = improved = stable = 0

    for key in all_keys:
        base_data = base.get(key, {})
        curr_data = curr.get(key, {})

        def pct_change(b, c):
            if b == 0:
                return 0
            return round(((c - b) / b) * 100, 2)

        avg_change = pct_change(base_data.get("avg", 0), curr_data.get("avg", 0))

        status = "REGRESSION" if avg_change >  Regression_Threshold else \
                 "IMPROVED" if avg_change <  -Regression_Threshold else \
                 "STABLE"

        if status == "REGRESSION":
            regressed += 1
        elif status == "IMPROVED":
            improved += 1
        else:
            stable += 1

        entry = {
            "baseline": base_data,
            "current": curr_data,
            "avg_change": avg_change,
            "status": status
        }

        if include_p90:
            entry["p90_change"] = pct_change(
                base_data.get("p90", 0),
                curr_data.get("p90", 0)
            )

        comparison[key] = entry

    summary = {
        "Total Compared": len(all_keys),
        "Regressed": regressed,
        "Improved": improved,
        "Stable": stable
    }

    return summary, comparison


# ==================================================
# EXCEL HELPERS
# ==================================================
def auto_adjust(ws):
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)

        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))

        ws.column_dimensions[col_letter].width = max_length + 2


# ==================================================
# SUMMARY SHEET
# ==================================================
def write_summary_sheet(wb, api_summary, txn_summary):
    ws = wb.create_sheet("Summary")

    ws.append(["Metric", "API", "Transaction"])

    for metric in ["Total Compared", "Regressed", "Improved", "Stable"]:
        ws.append([
            metric,
            api_summary.get(metric, 0),
            txn_summary.get(metric, 0)
        ])

    for cell in ws[1]:
        cell.font = Font(bold=True)

    auto_adjust(ws)


# ==================================================
# API SHEET (NO P90)
# ==================================================
def write_api_sheet(wb, data):
    ws = wb.create_sheet("API Comparison")

    headers = [
    "API",
    "Baseline Count", "Current Count",
    "Baseline Avg", "Current Avg", "Avg % Change",
    "Baseline Max", "Current Max",
    "Baseline Failed Count", "Current Error Count",
    "Baseline Error %", "Current Error %",
    "Status"
    ]


    ws.append(headers)

    for name, values in data.items():
        ws.append([
            name,
            values["baseline"].get("count", 0),  # execution count
            values["current"].get("count", 0), 
            values["baseline"].get("avg", 0),
            values["current"].get("avg", 0),
            values["avg_change"],
            values["baseline"].get("max", 0),
            values["current"].get("max", 0),
            values["baseline"].get("errors", 0),
            values["current"].get("errors", 0),
            values["baseline"].get("error_rate", 0),
            values["current"].get("error_rate", 0),
            values["status"]
        ])


    for cell in ws[1]:
        cell.font = Font(bold=True)

    auto_adjust(ws)


# ==================================================
# TRANSACTION SHEET (WITH P90)
# ==================================================
def write_txn_sheet(wb, data):
    ws = wb.create_sheet("Transaction Comparison")

    headers = [
    "Transaction",
    "Baseline Count", "Current_Count",
    "Baseline Avg", "Current Avg", "Avg % Change",
    "Baseline P90", "Current P90", "P90 % Change",
    "Baseline Failed count", "Current Failed count",
    "Baseline Error %", "Current Error %",
    "Status"
    ]

    ws.append(headers)

    for name, values in data.items():
        ws.append([
            name,
            values["baseline"].get("count", 0),
            values["current"].get("count", 0),
            values["baseline"].get("avg", 0),
            values["current"].get("avg", 0),
            values["avg_change"],
            values["baseline"].get("p90", 0),
            values["current"].get("p90", 0),
            values.get("p90_change", 0),
            values["baseline"].get("errors", 0),
            values["current"].get("errors", 0),
            values["baseline"].get("error_rate", 0),
            values["current"].get("error_rate", 0),
            values["status"]
        ])


    for cell in ws[1]:
        cell.font = Font(bold=True)

    auto_adjust(ws)


# ==================================================
# MAIN
# ==================================================
# if __name__ == "__main__":

#     baseline_file = "output_2912_1.csv"
#     current_file = "LoadTest_1000vUsers_30122025.jtl"

def runFullComparison(baseline_file, current_file, Regression_Threshold = 15):
        current_base = os.path.splitext(os.path.basename(current_file))[0]
        base_api_raw, base_txn_raw = load_jtl(baseline_file)
        curr_api_raw, curr_txn_raw = load_jtl(current_file)

        base_api = aggregate(base_api_raw, include_p90=False)
        curr_api = aggregate(curr_api_raw, include_p90=False)

        base_txn = aggregate(base_txn_raw, include_p90=True)
        curr_txn = aggregate(curr_txn_raw, include_p90=True)

        api_summary, api_comparison = compare(base_api, curr_api,  Regression_Threshold, include_p90=False)
        txn_summary, txn_comparison = compare(base_txn, curr_txn,  Regression_Threshold, include_p90=True)

        wb = Workbook()
        wb.remove(wb.active)

        write_summary_sheet(wb, api_summary, txn_summary)
        write_api_sheet(wb, api_comparison)
        write_txn_sheet(wb, txn_comparison)

        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)

       # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{current_base}_comparison_{timestamp}.xlsx"

        return buffer, filename


    # print("Keys in baseline but not in current:")
    # for k in base_txn.keys():
    #     if k not in curr_txn:
    #         print("Missing in current:", repr(k), len(k))

    # print("Keys in current but not in baseline:")
    # for k in curr_txn.keys():
    #     if k not in base_txn:
    #         print("Missing in baseline:", repr(k), len(k))

    # for k in base_api:
    #     if k not in curr_api:
    #         print("Missing in current:", repr(k), len(k))

    # for k in curr_api:
    #     if k not in base_api:
    #         print("Missing in baseline:", repr(k), len(k))