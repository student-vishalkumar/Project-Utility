import csv
from io import StringIO, BytesIO
import re
import os
from datetime import datetime
from collections import defaultdict
import math


# def percentile(values, p):
#     values = sorted(values)
#     # print(values)
#     if not values:
#         return 0
#     k = (len(values) - 1) * (p / 100)
#     # print("verify", len(values), k, count)
#     f = int(k)
#     c = min(f + 1, len(values) - 1)
#     if f == c:
#         return values[f]
#     return values[f] + (values[c] - values[f]) * (k - f)

def percentile(values, p): # percentile_nearest_rank
    if not values:
        return 0
    values = sorted(values)
    index = math.ceil((p / 100) * len(values)) - 1
    return values[index]

def sla_Breached(input_file, BREACH_FILTER, SLA_VALUE):

    SLA = int(SLA_VALUE)
    print(f"SLA value: {SLA}")
    with open(input_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    current_base = os.path.splitext(os.path.basename(input_file))[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"{current_base}_SlaBreached_{timestamp}.csv"

    txn_exec_times = defaultdict(list)
    txn_api_times = defaultdict(lambda: defaultdict(list))

    i = 0
    while i < len(rows):
        row = rows[i]
        response_msg = row.get("responseMessage", "")

        # ---- Detect transaction row ----
        if "Number of samples in transaction" in response_msg:
            txn_name = row.get("label", "").strip()

            # store transaction elapsed
            txn_elapsed = row.get("elapsed", "")
        
            txn_exec_times[txn_name].append(int(txn_elapsed))

            # extract sample count
            match = re.search(
                r"Number of samples in transaction\s*:\s*(\d+)",
                response_msg
            )

            if not match:
                i += 1
                continue

            sample_count = int(match.group(1))
            txn_thread = row.get("threadName")
            i += 1
            collected = 0

            # ---- Collect EXACTLY N child samples ----
            while collected < sample_count:
                next_row = rows[i]

                # safety: stop if another transaction appears
                if "Number of samples in transaction" in next_row.get("responseMessage", ""):
                    break

                if next_row.get("threadName") != txn_thread:
                    break
                api_name = next_row.get("label", "").strip()
                api_elapsed = next_row.get("elapsed", "")

                txn_api_times[txn_name][api_name].append(int(api_elapsed))
                collected += 1   # 🔴 critical

                i += 1
        else:

            i += 1
    
    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Transaction",
        "APIs",
        "API_Occurrence_Inside_Transaction",
        "Avg Response Time (ms)",
        "P90  Response Time (ms)",
        "P95  Response Time (ms)",
        "API Contribution%",
        "Transaction/API Execution Count"
    ])

    for txn, exec_times in txn_exec_times.items():
        if not exec_times:
            continue

        txn_avg = sum(exec_times) / len(exec_times)
        
        txn_count = len(exec_times)
        txn_p90 = percentile(exec_times, 90)
        txn_p95 = percentile(exec_times, 95)
        breach = False
            
        if(BREACH_FILTER != "NO"):
            if(BREACH_FILTER == "AVG"):
                breach = txn_avg > SLA
            if(BREACH_FILTER == "P90"):
                breach = txn_p90 > SLA
            if(BREACH_FILTER == "P95"):
                breach = txn_p95 > SLA

            # avg_breach = txn_avg > SLA
            # p90_breach = txn_p90 > SLA
            # p95_breach = txn_p95 > SLA

        if BREACH_FILTER != "NO":
            if not breach:
                continue

        writer.writerow([txn, "", "", round(txn_avg, 2), round(txn_p90, 2), round(txn_p95, 2),"", txn_count])
        for api, api_times in txn_api_times[txn].items():
            api_avg = sum(api_times) / txn_count
            api_count = len(api_times)
            api_count_estimated = round(api_count / txn_count)
            # api_90 = percentile(api_times, 90) 
            # api_95 = percentile(api_times, 95) 
            contribution = (api_avg / txn_avg) * 100 if txn_avg else 0

            writer.writerow([
                "",
                api,
                api_count_estimated,
                round(api_avg, 2),
                "",
                "",
                round(contribution, 2),
                api_count,
            ])

    # 🔥 Convert to BytesIO for Flask
    mem_file = BytesIO()
    mem_file.write(output.getvalue().encode("utf-8"))
    mem_file.seek(0)

    # Filename
    current_base = os.path.splitext(os.path.basename(input_file))[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{current_base}_SlaBreached_{timestamp}.csv"

    print("✅ CSV generated in memory")

    return mem_file, filename






















# api_times = txn_api_times["Player3_S4_33_Click_On_Play_Next_Scenario_S3"]["https://epicenter-load4.forio.com/v2/run/harvard/change-management/0000019a98f626844b3bc7add145240e1269/variables/"]

# api_p90 = percentile(api_times, 90, len(api_times));  

# print(api_p90);



# with open("txn_apis1.txt", "w") as f:
#     for txn_name, api_dict in txn_api_times.items():
#         f.write(f"Transaction: {txn_name}\n")

#         for api_name in api_dict.keys():
#             f.write(f"   API: {api_name}\n")

#         f.write("\n")   # blank line between transactions



# ---------------- WRITE OUTPUT ----------------


    

    

        

         

        


        # transaction summary row
        

        # API rows








