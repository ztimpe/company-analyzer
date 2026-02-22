"""Test script for CompanyAnalyzer - demonstrates basic usage."""

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()  # This loads EDGAR_IDENTITY from .env

from company_analyzer import CompanyAnalyzer

# Create an analyzer for Apple
print("Creating analyzer for AAPL...")
analyzer = CompanyAnalyzer("AAPL")

# Get company info
print("\n--- Company Information ---")
info = analyzer.company_info
print(f"Company: {info['name']}")
print(f"Sector: {info['sector'] or 'N/A'}")
print(f"Industry: {info['industry'] or 'N/A'}")

# Handle description being None
description = info.get('description')
if description:
    print(f"Description: {description[:100]}...")  # First 100 characters
else:
    print(f"Description: N/A")

print("\n✓ CompanyAnalyzer is working!")
print("\nThe data has been cached in ~/.company-analyzer/companies.db")
print("Next time you run this, it will be much faster!")
