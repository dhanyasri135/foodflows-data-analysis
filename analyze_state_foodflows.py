"""
FoodFlows State Analysis
Aggregates county-level data to generate state-level food flow metrics including imports, 
exports, consumption, and self-reliance.
"""

import pandas as pd
import os
import glob
from pathlib import Path

def extract_county_info(filename):
    """Extract county name, state, and year from filename."""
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

def get_state_full_name(state_code):
    """Convert state code to full name."""
    state_names = {
        'MD': 'Maryland',
        'VA': 'Virginia',
        'WV': 'West Virginia',
        'DC': 'District of Columbia'
    }
    return state_names.get(state_code, state_code)

def get_state_fips_prefix(state_code):
    """Get the FIPS prefix for a state."""
    state_fips = {
        'MD': '24',
        'VA': '51',
        'WV': '54',
        'DC': '11'
    }
    return state_fips.get(state_code, None)

def analyze_state_foodflows(data_dir):
    """
    Analyze food flows aggregated at the state level.
    
    Parameters:
    - data_dir: Directory containing the CSV files
    
    Returns:
    - DataFrame with state-level analysis
    """
    
    # Get all CSV files
    csv_files = glob.glob(os.path.join(data_dir, '*.csv'))
    
    # First, collect all county FIPS codes by state and year
    state_counties = {}  # {(state, year): [fips_codes]}
    
    print("Identifying counties for each state...")
    for csv_file in csv_files:
        county_name, state, year = extract_county_info(csv_file)
        try:
            df = pd.read_csv(csv_file, nrows=1)
            
            if not df.empty:
                dest_fips = df['dest_fips'].iloc[0]
                key = (state, year)
                if key not in state_counties:
                    state_counties[key] = set()
                state_counties[key].add(dest_fips)
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            print(f"  Skipping malformed/empty file: {os.path.basename(csv_file)}")
            continue
    
    results = []
    
    # Analyze each state-year combination
    for (state, year), county_fips_set in state_counties.items():
        print(f"Analyzing {state} for year {year}...")
        
        # Read all files for this state and year
        state_data = []
        for csv_file in csv_files:
            _, file_state, file_year = extract_county_info(csv_file)
            if file_state == state and file_year == year:
                try:
                    df = pd.read_csv(csv_file)
                    state_data.append(df)
                except (pd.errors.EmptyDataError, pd.errors.ParserError):
                    continue
        
        if not state_data:
            continue
        
        # Combine all county data for this state
        all_flows = pd.concat(state_data, ignore_index=True)
        
        # Calculate state-level metrics
        # Imports: Flows from outside the state TO counties in the state
        imports = all_flows[
            (~all_flows['source_fips'].isin(county_fips_set)) & 
            (all_flows['dest_fips'].isin(county_fips_set))
        ]['total'].sum()
        
        # Exports: Flows from counties in the state TO outside the state
        # We need to check all files to see where this state's counties are sources
        exports = 0
        for csv_file in csv_files:
            _, file_state, file_year = extract_county_info(csv_file)
            if file_year == year:  # Check all states for this year
                try:
                    df = pd.read_csv(csv_file)
                    dest_fips = df['dest_fips'].iloc[0] if not df.empty else None
                    
                    # If destination is outside our state, count flows from our state
                    if dest_fips not in county_fips_set:
                        exports += df[df['source_fips'].isin(county_fips_set)]['total'].sum()
                except (pd.errors.EmptyDataError, pd.errors.ParserError):
                    continue
        
        # Self-loop (Intra-state flows): Flows within the state
        # This includes both county self-loops and inter-county flows within state
        self_loop = all_flows[
            (all_flows['source_fips'].isin(county_fips_set)) & 
            (all_flows['dest_fips'].isin(county_fips_set))
        ]['total'].sum()
        
        # Consumption = Imports + Self-loop
        consumption = imports + self_loop
        
        # Self-reliance = Self-loop / Consumption
        self_reliance = (self_loop / consumption * 100) if consumption > 0 else 0
        
        results.append({
            'State': get_state_full_name(state),
            'State_Code': state,
            'Year': year,
            'Imports': imports,
            'Exports': exports,
            'Self_Loop': self_loop,
            'Consumption': consumption,
            'Self_Reliance_Percent': self_reliance,
            'Num_Counties': len(county_fips_set)
        })
    
    # Create DataFrame
    results_df = pd.DataFrame(results)
    
    # Sort by state and year
    results_df = results_df.sort_values(['State', 'Year'])
    
    return results_df

def main():
    # Get the directory where this script is located
    script_dir = Path(__file__).parent
    
    # Data is in the foodflows.org subdirectory
    data_dir = script_dir / 'foodflows.org'
    
    print("Analyzing state-level food flows...")
    print(f"Data directory: {data_dir}")
    print()
    
    # Analyze the data
    results = analyze_state_foodflows(data_dir)
    
    # Create output filename
    output_file = script_dir / 'state_foodflows_analysis.xlsx'
    
    # Prepare final DataFrame with formatted columns
    output_df = pd.DataFrame({
        'State': results['State'],
        'Year': results['Year'],
        'Imports': results['Imports'].round(2),
        'Exports': results['Exports'].round(2),
        'Self_Loop': results['Self_Loop'].round(2),
        'Consumption': results['Consumption'].round(2),
        'Self_Reliance (%)': results['Self_Reliance_Percent'].round(2),
        'Counties_Included': results['Num_Counties']
    })
    
    # Write to Excel with formatting
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        output_df.to_excel(writer, sheet_name='State Analysis', index=False)
        
        # Get the worksheet
        worksheet = writer.sheets['State Analysis']
        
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
    print(f"  - Total states analyzed: {len(results['State'].unique())}")
    print(f"  - Years covered: {', '.join(sorted(results['Year'].unique()))}")
    print(f"\nStates included:")
    for state in sorted(results['State'].unique()):
        state_data = results[results['State'] == state]
        num_counties = state_data['Num_Counties'].iloc[0]
        print(f"  - {state}: {num_counties} counties")
    
    print(f"\nColumns in output:")
    print(f"  - State: State name")
    print(f"  - Year: Data year (2012 or 2017)")
    print(f"  - Imports: Total food imports to the state from outside")
    print(f"  - Exports: Total food exports from the state to outside")
    print(f"  - Self_Loop: Intra-state food flows (including local production)")
    print(f"  - Consumption: Total food consumed (Imports + Self_Loop)")
    print(f"  - Self_Reliance (%): Percentage of consumption from intra-state sources")
    print(f"  - Counties_Included: Number of counties in the dataset for this state")

if __name__ == '__main__':
    main()
