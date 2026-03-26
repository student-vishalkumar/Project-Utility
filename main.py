import csv
import sys
from Functionality.sla_breached1 import sla_Breached
from Functionality.statusCodeGrouped1 import statusCodeGrouped
from Functionality.APICausedTransactionFailed1 import apiCausedTransactionFail
from Functionality.baselineCurrentJTLComarison import runFullComparison

input_file = "11March26_EnduranceTest.csv"
# if len(sys.argv) < 6:
#     print("Usage: python main.py <Current_JTL_FileName> <Baseline_JTL_FileName> <SLA_FilterName> <SLA_Value>")
#     sys.exit()

# input_file = sys.argv[1]
# baseline_file = sys.argv[2]
# BREACH_FILTER = sys.argv[3]
# SLA_Value = int(sys.argv[4])
# Regression_Threshold_pct = int(sys.argv[5])
# input_file = input("Enter current jtl file name with extension:")

# statusCodeGrouped(input_file)
# input_file = input("Enter current jtl file name with extension:")
# baseline_file = input("Enter baseline jtl file name with extension:")
# BREACH_FILTER = input("Enter which breach filter you want to use: Filter options: NO, AVG, P90, P95")
# BREACH_FILTER = "AVG"
# SLA = 1000
print("Data Extraction_Started...")
statusCodeGrouped(input_file)
# apiCausedTransactionFail(input_file)
# runFullComparison(baseline_file, input_file, Regression_Threshold_pct)
# sla_Breached(input_file, BREACH_FILTER, SLA_Value)
print("Data Extraction_Completed...")

# python main.py LoadTest_1000vUsers_30122025.jtl output_2912_1.csv AVG 1000 10
# python main.py output_2912_1.csv LoadTest_1000vUsers_30122025.jtl AVG 1000 