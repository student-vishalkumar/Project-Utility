import csv
from io import StringIO, BytesIO
from datetime import datetime
from collections import defaultdict


def statusCodeGrouped(input_file):
    failure_counts = defaultdict(int)

    with open(input_file, newline='', encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            label = row.get("label", "")
            status = row.get("responseCode", "")
            success = row.get("success", "").upper()
            if (
            success == "FALSE"
            # and label.startswith("http")
            # and status.isdigit()
            # and status[0] in ("4", "5")
            ):
                key = (status, label)
                failure_counts[key] += 1

        
    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["statusCode", "api", "count"])
    for (status, api), count in sorted(
        failure_counts.items(), key=lambda x: x[1], reverse=True
    ):
        writer.writerow([status, api, count])

    mem_file = BytesIO()
    mem_file.write(output.getvalue().encode("utf-8"))
    mem_file.seek(0)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Grouped_{timestamp}.csv"

    return mem_file, filename
# statusCode, api -> count


    
        

        # Filter only failed API samples (exclude transactions)
        
            # key = (status, url)
            

# Write output



    
        


