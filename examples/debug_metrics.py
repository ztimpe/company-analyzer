"""Debug why some metrics are None."""

from dotenv import load_dotenv
load_dotenv()

from company_analyzer import CompanyAnalyzer

analyzer = CompanyAnalyzer("AAPL")
metrics = analyzer.get_key_metrics(period='annual')

print("=== Checking what's None ===")
latest = metrics[0]

for col in metrics.columns:
    value = latest[col][0]
    if value is None:
        print(f"{col}: None")
    else:
        print(f"{col}: {value}")
