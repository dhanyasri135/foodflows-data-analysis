import pandas as pd
from pathlib import Path

script_dir = Path(__file__).parent

# Load the Excel files
county_df = pd.read_excel(script_dir / 'county_foodflows_analysis.xlsx')
state_df = pd.read_excel(script_dir / 'state_foodflows_analysis.xlsx')

print("=" * 60)
print("County DataFrame Info:")
print("=" * 60)
print(county_df.head(10))
print(f"\nShape: {county_df.shape}")
print(f"\nColumns: {county_df.columns.tolist()}")
print(f"\nData types:\n{county_df.dtypes}")
print(f"\nYear values: {county_df['Year'].unique()}")

print("\n" + "=" * 60)
print("State DataFrame Info:")
print("=" * 60)
print(state_df.head(10))
print(f"\nShape: {state_df.shape}")
print(f"\nColumns: {state_df.columns.tolist()}")
print(f"\nData types:\n{state_df.dtypes}")
print(f"\nYear values: {state_df['Year'].unique()}")

# Check for specific year
print("\n" + "=" * 60)
print("Filtering by year '2017':")
print(state_df[state_df['Year'] == '2017'])

print("\n" + "=" * 60)
print("Filtering by year 2017 (int):")
print(state_df[state_df['Year'] == 2017])
