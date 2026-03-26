import csv
import re
import os
from datetime import datetime
from collections import defaultdict
from io import StringIO, BytesIO

input_file = "output2912.csv"

# transaction -> api -> failure count

def apiCausedTransactionFail(input_file):
    txn_api_failures = defaultdict(lambda: defaultdict(int))

    current_base = os.path.splitext(os.path.basename(input_file))[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"{current_base}_APICausedTxnFailed_{timestamp}.csv"

    with open(input_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        
    i = 0

    while i < len(rows):
        row = rows[i]
        response_msg = row.get("responseMessage", "")
        txn_name = row.get("label", "").strip()
        txn_success = row.get("success", "").strip()
        matchAt_txn = re.search(r"Number of samples in transaction\s*:\s*(\d+)", response_msg)
        
        if not matchAt_txn:
            i += 1
            continue
        
        sample_count_At_txn = int(matchAt_txn.group(1))
        

        # print(matchAt_txn.group(1))
        # sample_count_At_txn = int(matchAt_txn.group(1))
        
        if "Number of samples in transaction" in response_msg and txn_success != "FALSE":
            match = re.search(r"Number of samples in transaction\s*:\s*(\d+)", response_msg)
            if not match:
                i += 1
                continue
            
            sample_count = int(match.group(1))
            # ---- Read next N rows (APIs) ----
            for j in range(1, sample_count + 1):
                if i + j >= len(rows):
                    break
                
                api_row = rows[i + j]
                api = api_row.get("label", "").strip()
                status = api_row.get("responseCode", "").strip()
                success = api_row.get("success", "").upper()
                
                if (
                success == "FALSE"
                or (status.isdigit() and status[0] in ("4", "5"))
                ):
                    txn_api_failures[txn_name][api] += 1

            i += sample_count + 1
        else:
            i += sample_count_At_txn + 1
            
    # ---- Write CSV in grouped format ----
    output = StringIO()
    writer = csv.writer(output)
    
    writer.writerow(["Failed Transaction", "Failed API", "API Failure Count"])

    for txn_name, api_map in txn_api_failures.items():
        first = True
        for api, count in api_map.items():
            if first:
                writer.writerow([txn_name, api, count])
                first = False
            else:
                writer.writerow(["", api, count])

    mem_file = BytesIO()
    mem_file.write(output.getvalue().encode("utf-8"))
    mem_file.seek(0)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Grouped_{timestamp}.csv"
    print(f"CSV generated: {filename}")
    return mem_file, filename
