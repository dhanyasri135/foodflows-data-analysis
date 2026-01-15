"""
FoodFlows County Analysis
Generates an Excel file with county-level food flow metrics including imports, exports, 
consumption, and self-reliance.
"""

import pandas as pd
import os
import glob
from pathlib import Path

def extract_county_info(filename):
    """Extract county name, state, and year from filename."""
    # Example: foodflows-county-AnneArundelMD-2012 (original)-All Food Categories.csv
    basename = os.path.basename(filename)
    parts = basename.replace('foodflows-county-', '').replace('-All Food Categories.csv', '')
    
    # Handle the "(original)" suffix in 2012 files
    parts = parts.replace(' (original)', '')
    
    # Split by last hyphen to get year
    parts_split = parts.rsplit('-', 1)
    location_state = parts_split[0]
    year = parts_split[1]
    
    # Extract state (last 2-3 characters)
    if location_state.endswith('MD'):
        state = 'MD'
        county = location_state[:-2]
    elif location_state.endswith('VA'):
        state = 'VA'
        county = location_state[:-2]
    elif location_state.endswith('WV'):
        state = 'WV'
        county = location_state[:-2]
    elif location_state == 'DC':
        state = 'DC'
        county = 'District of Columbia'
    else:
        state = 'Unknown'
        county = location_state
    
    return county, state, year

def get_county_fips(filename):
    """Get the destination FIPS code from the first data row."""
    try:
        df = pd.read_csv(filename, nrows=1)
        if not df.empty:
            return df['dest_fips'].iloc[0]
    except:
        pass
    return None

def analyze_county_foodflows(data_dir):
    """
    Analyze food flows for each county.
    
    Parameters:
    - data_dir: Directory containing the CSV files
    
    Returns:
    - DataFrame with county analysis
    """
    
    # Get all CSV files
    csv_files = glob.glob(os.path.join(data_dir, '*.csv'))
    
    results = []
    
    for csv_file in csv_files:
        county_name, state, year = extract_county_info(csv_file)
        
        # Read the data
        try:
            df = pd.read_csv(csv_file)
            if df.empty:
                print(f"  Skipping empty file: {os.path.basename(csv_file)}")
                continue
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            print(f"  Skipping malformed/empty file: {os.path.basename(csv_file)}")
            continue
        
        # Get the destination FIPS (this county)
        dest_fips = df['dest_fips'].iloc[0] if not df.empty else None
        
        # Calculate metrics
        # Imports: Sum of all flows where source != destination
        imports = df[df['source_fips'] != df['dest_fips']]['total'].sum()
        
        # Self-loop: Flow where source == destination (local production)
        self_loop = df[df['source_fips'] == df['dest_fips']]['total'].sum()
        
        # For exports, we need to check if this county appears as a source in other files
        # For now, we'll mark exports as "N/A" since we need to analyze all files together
        # This will be calculated in a second pass
        
        # Consumption = Imports + Self-loop
        consumption = imports + self_loop
        
        # Self-reliance = Self-loop / Consumption (avoid division by zero)
        self_reliance = (self_loop / consumption * 100) if consumption > 0 else 0
        
        results.append({
            'County': county_name,
            'State': state,
            'Year': year,
            'FIPS': dest_fips,
            'Imports': float(imports),
            'Self_Loop': float(self_loop),
            'Exports': 0.0,  # Will be calculated in second pass
            'Consumption': float(consumption),
            'Self_Reliance_Percent': float(self_reliance)
        })
    
    # Create DataFrame
    results_df = pd.DataFrame(results)
    
    # Second pass: Calculate exports
    # For each county, find how much it exports by looking at all files
    print("Calculating exports (this may take a moment)...")
    
    for idx, row in results_df.iterrows():
        county_fips = row['FIPS']
        year = row['Year']
        
        total_exports = 0
        
        # Look through all files for the same year
        for csv_file in csv_files:
            _, _, file_year = extract_county_info(csv_file)
            
            if file_year == year:
                try:
                    df = pd.read_csv(csv_file)
                    # Find flows where this county is the source
                    exports_from_county = df[df['source_fips'] == county_fips]['total'].sum()
                    total_exports += exports_from_county
                except (pd.errors.EmptyDataError, pd.errors.ParserError):
                    continue
        
        # Subtract self-loop from exports (it's internal, not export)
        total_exports -= row['Self_Loop']
        results_df.at[idx, 'Exports'] = total_exports
    
    # Sort by state, county, and year
    results_df = results_df.sort_values(['State', 'County', 'Year'])
    
    return results_df

def main():
    # Get the directory where this script is located
    script_dir = Path(__file__).parent
    
    # Data is in the foodflows.org subdirectory
    data_dir = script_dir / 'foodflows.org'
    
    print("Analyzing county food flows...")
    print(f"Data directory: {data_dir}")
    
    # Analyze the data
    results = analyze_county_foodflows(data_dir)
    
    # Create output filename
    output_file = script_dir / 'county_foodflows_analysis.xlsx'
    
    # Prepare final DataFrame with formatted columns
    output_df = pd.DataFrame({
        'County': results['County'] + ', ' + results['State'],
        'Year': results['Year'],
        'Imports': results['Imports'].round(2),
        'Exports': results['Exports'].round(2),
        'Self_Loop': results['Self_Loop'].round(2),
        'Consumption': results['Consumption'].round(2),
        'Self_Reliance (%)': results['Self_Reliance_Percent'].round(2)
    })
    
    # Write to Excel with formatting
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        output_df.to_excel(writer, sheet_name='County Analysis', index=False)
        
        # Get the worksheet
        worksheet = writer.sheets['County Analysis']
        
        # Adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column[0].column_letter].width = adjusted_width
    
    print(f"\n✓ Analysis complete!")
    print(f"✓ Results saved to: {output_file}")
    print(f"\nSummary:")
    print(f"  - Total counties analyzed: {len(results['County'].unique())}")
    print(f"  - Years covered: {', '.join(sorted(results['Year'].unique()))}")
    print(f"  - States: {', '.join(sorted(results['State'].unique()))}")
    print(f"\nColumns in output:")
    print(f"  - County: County name and state")
    print(f"  - Year: Data year (2012 or 2017)")
    print(f"  - Imports: Total food imports to the county (excluding self-loop)")
    print(f"  - Exports: Total food exports from the county (excluding self-loop)")
    print(f"  - Self_Loop: Local food production consumed within county")
    print(f"  - Consumption: Total food consumed (Imports + Self_Loop)")
    print(f"  - Self_Reliance (%): Percentage of consumption from local production")

if __name__ == '__main__':
    main()
