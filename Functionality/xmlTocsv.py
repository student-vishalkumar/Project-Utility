import re
import csv
from datetime import datetime
import os

def convert_xml_to_csv(input_xml):

    base_name = os.path.splitext(os.path.basename(input_xml))[0] 
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_csv = f"{base_name}_{timestamp}.csv"

    ATTR_REGEX = re.compile(r'(\w+)="([^"]*)"')
    START_SAMPLE_REGEX = re.compile(r'<(sample|httpSample)\b')
    END_SAMPLE_REGEX = re.compile(r'</(sample|httpSample)>')
    URL_REGEX = re.compile(r'<java\.net\.URL>(.*?)</java\.net\.URL>')

    # --- CSV Columns ---
    CSV_HEADERS = [
        "timeStamp", "elapsed", "label", "responseCode", "responseMessage",
        "threadName", "dataType", "success", "failureMessage",
        "bytes", "sentBytes", "grpThreads", "allThreads",
        "URL", "Latency", "IdleTime", "Connect"
    ]

    # --- Mapping XML attributes to CSV columns ---
    XML_TO_CSV = {
        "ts": "timeStamp",
        "t": "elapsed",
        "lb": "label",
        "rc": "responseCode",
        "rm": "responseMessage",
        "tn": "threadName",
        "dt": "dataType",
        "s": "success",
        "fm": "failureMessage",
        "by": "bytes",
        "sby": "sentBytes",
        "ng": "grpThreads",
        "na": "allThreads",
        "lt": "Latency",
        "it": "IdleTime",
        "ct": "Connect"
    }

    with open(input_xml, "r", encoding="utf-8") as xml_file, \
         open(output_csv, "w", newline="", encoding="utf-8") as csv_file:

        writer = csv.DictWriter(csv_file, fieldnames=CSV_HEADERS)
        writer.writeheader()

        current_row = None
        inside_sample = False

        for line in xml_file:
            line = line.strip()

            # --- Start of sample/httpSample ---
            if START_SAMPLE_REGEX.search(line):
                inside_sample = True
                attrs = dict(ATTR_REGEX.findall(line))

                current_row = {col: "" for col in CSV_HEADERS}

                # Map attributes
                for xml_key, csv_key in XML_TO_CSV.items():
                    current_row[csv_key] = attrs.get(xml_key, "")

                # URL from attribute
                current_row["URL"] = attrs.get("url", "")
                continue

            # --- Extract nested URL ---
            if inside_sample and current_row:
                url_match = URL_REGEX.search(line)
                if url_match:
                    current_row["URL"] = url_match.group(1)

            # --- End of sample/httpSample ---
            if END_SAMPLE_REGEX.search(line) and inside_sample and current_row:
                writer.writerow(current_row)
                current_row = None
                inside_sample = False

    return output_csv