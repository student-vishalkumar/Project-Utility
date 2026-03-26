from flask import Flask, render_template, request, send_file
from Functionality.statusCodeGrouped1 import statusCodeGrouped
from Functionality.APICausedTransactionFailed1 import apiCausedTransactionFail
from Functionality.baselineCurrentJTLComarison import runFullComparison 
from Functionality.sla_breached1 import sla_Breached
from Functionality.xmlTocsv import convert_xml_to_csv
# from Functionality.xmlToCsv import xmlToCsv # your function

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    return render_template("index.html")

@app.route("/xml-to-csv", methods=["POST"])
def xml_to_csv():
    if request.method == "POST":
        filename = request.form["filename"]
        try:
            file_path =convert_xml_to_csv(filename)  # Call your function and get the output file path
            if file_path:
                return f"File converted successfully {file_path} and please goto home page futher options"
        except Exception as e:
            return f"An error occurred: {str(e)}"

@app.route("/features", methods=["POST"])
def features():

    option = request.form.get("option")

    # Common field
    current_file = request.form.get("currentfile")

    # Option A
    if option == "A":
        mem_file, filename = statusCodeGrouped(current_file)

    # Option B (needs baseline file)
    elif option == "B":
        baseline_file = request.form.get("baselinefile")
        buffer, filename = runFullComparison(current_file, baseline_file)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=filename,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    # Option C
    elif option == "C":
        mem_file, filename = apiCausedTransactionFail(current_file)

    # Option D (needs SLA)
    elif option == "D":
        sla_value = request.form.get("SLA")
        filter_option = request.form.get("resOption")
        mem_file, filename = sla_Breached(current_file, filter_option, sla_value)

    else:
        return "Invalid option selected"

    # Send output file
    return send_file(
        mem_file,
        as_attachment=True,
        download_name=filename,
        mimetype="text/csv"
    )     

if __name__ == "__main__":
    app.run(debug=True)