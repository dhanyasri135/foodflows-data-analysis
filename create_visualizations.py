"""
FoodFlows Visualization
Creates comprehensive visualizations of food flows data including:
- State-level imports/exports comparison
- Self-reliance trends over time
- County-level analysis
- Food category breakdown
- Geographic flow patterns
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
import glob
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def load_analysis_results(data_dir):
    """Load the Excel analysis files."""
    county_file = data_dir / 'county_foodflows_analysis.xlsx'
    state_file = data_dir / 'state_foodflows_analysis.xlsx'
    
    county_df = pd.read_excel(county_file)
    state_df = pd.read_excel(state_file)
    
    return county_df, state_df

def plot_state_comparison(state_df, output_dir):
    """Create state-level comparison visualizations."""
    
    # 1. State Imports vs Exports by Year
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    for idx, year in enumerate([2012, 2017]):
        year_data = state_df[state_df['Year'] == year].copy()
        
        # Imports vs Exports
        ax = axes[0, idx]
        x = np.arange(len(year_data))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, year_data['Imports']/1e9, width, label='Imports', color='#e74c3c')
        bars2 = ax.bar(x + width/2, year_data['Exports']/1e9, width, label='Exports', color='#3498db')
        
        ax.set_xlabel('State', fontsize=12, fontweight='bold')
        ax.set_ylabel('Value (Billion $)', fontsize=12, fontweight='bold')
        ax.set_title(f'{year} - State Food Imports vs Exports', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(year_data['State'], rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.2f}B', ha='center', va='bottom', fontsize=8)
        for bar in bars2:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:.2f}B', ha='center', va='bottom', fontsize=8)
    
    # 2. Self-Reliance by State
    for idx, year in enumerate([2012, 2017]):
        year_data = state_df[state_df['Year'] == year].copy()
        
        ax = axes[1, idx]
        bars = ax.bar(year_data['State'], year_data['Self_Reliance (%)'], 
                      color=['#2ecc71', '#f39c12', '#9b59b6', '#1abc9c'][:len(year_data)])
        
        ax.set_xlabel('State', fontsize=12, fontweight='bold')
        ax.set_ylabel('Self-Reliance (%)', fontsize=12, fontweight='bold')
        ax.set_title(f'{year} - State Food Self-Reliance', fontsize=14, fontweight='bold')
        ax.set_xticklabels(year_data['State'], rotation=45, ha='right')
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'state_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Created: state_comparison.png")
    plt.close()

def plot_temporal_trends(state_df, output_dir):
    """Plot trends from 2012 to 2017."""
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Get states that have data for both years
    states_both_years = state_df.groupby('State').size()
    states_both_years = states_both_years[states_both_years == 2].index.tolist()
    
    # 1. Imports Change
    ax = axes[0, 0]
    for state in states_both_years:
        state_data = state_df[state_df['State'] == state].sort_values('Year')
        ax.plot(state_data['Year'], state_data['Imports']/1e9, marker='o', linewidth=2, label=state)
    
    ax.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax.set_ylabel('Imports (Billion $)', fontsize=12, fontweight='bold')
    ax.set_title('Food Imports Trend (2012-2017)', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 2. Exports Change
    ax = axes[0, 1]
    for state in states_both_years:
        state_data = state_df[state_df['State'] == state].sort_values('Year')
        ax.plot(state_data['Year'], state_data['Exports']/1e9, marker='o', linewidth=2, label=state)
    
    ax.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax.set_ylabel('Exports (Billion $)', fontsize=12, fontweight='bold')
    ax.set_title('Food Exports Trend (2012-2017)', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 3. Self-Reliance Change
    ax = axes[1, 0]
    for state in states_both_years:
        state_data = state_df[state_df['State'] == state].sort_values('Year')
        ax.plot(state_data['Year'], state_data['Self_Reliance (%)'], marker='o', linewidth=2, label=state)
    
    ax.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax.set_ylabel('Self-Reliance (%)', fontsize=12, fontweight='bold')
    ax.set_title('Food Self-Reliance Trend (2012-2017)', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 4. Consumption Change
    ax = axes[1, 1]
    for state in states_both_years:
        state_data = state_df[state_df['State'] == state].sort_values('Year')
        ax.plot(state_data['Year'], state_data['Consumption']/1e9, marker='o', linewidth=2, label=state)
    
    ax.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax.set_ylabel('Consumption (Billion $)', fontsize=12, fontweight='bold')
    ax.set_title('Food Consumption Trend (2012-2017)', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'temporal_trends.png', dpi=300, bbox_inches='tight')
    print("✓ Created: temporal_trends.png")
    plt.close()

def plot_county_analysis(county_df, output_dir):
    """Create county-level visualizations."""
    
    # Top 10 counties by consumption for each year
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    
    for idx, year in enumerate([2012, 2017]):
        year_data = county_df[county_df['Year'] == year].copy()
        
        # Top 10 by consumption
        top10_consumption = year_data.nlargest(10, 'Consumption')
        
        ax = axes[0, idx]
        bars = ax.barh(range(len(top10_consumption)), top10_consumption['Consumption']/1e9)
        ax.set_yticks(range(len(top10_consumption)))
        ax.set_yticklabels(top10_consumption['County'])
        ax.set_xlabel('Consumption (Billion $)', fontsize=12, fontweight='bold')
        ax.set_title(f'{year} - Top 10 Counties by Food Consumption', fontsize=14, fontweight='bold')
        ax.invert_yaxis()
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, top10_consumption['Consumption']/1e9)):
            ax.text(val, i, f'  ${val:.2f}B', va='center', fontsize=9)
        
        # Top 10 by self-reliance
        top10_self_reliance = year_data.nlargest(10, 'Self_Reliance (%)')
        
        ax = axes[1, idx]
        colors = plt.cm.RdYlGn(top10_self_reliance['Self_Reliance (%)'] / 100)
        bars = ax.barh(range(len(top10_self_reliance)), top10_self_reliance['Self_Reliance (%)'], color=colors)
        ax.set_yticks(range(len(top10_self_reliance)))
        ax.set_yticklabels(top10_self_reliance['County'])
        ax.set_xlabel('Self-Reliance (%)', fontsize=12, fontweight='bold')
        ax.set_title(f'{year} - Top 10 Counties by Food Self-Reliance', fontsize=14, fontweight='bold')
        ax.invert_yaxis()
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, top10_self_reliance['Self_Reliance (%)'])):
            ax.text(val, i, f'  {val:.1f}%', va='center', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'county_top10.png', dpi=300, bbox_inches='tight')
    print("✓ Created: county_top10.png")
    plt.close()

def plot_food_categories(data_dir, output_dir):
    """Analyze and visualize food category breakdown."""
    
    # Read one file from each state for 2017
    csv_files = glob.glob(str(data_dir / 'foodflows.org' / '*2017*.csv'))
    
    # Select representative counties
    sample_files = []
    for state in ['MD', 'VA', 'WV']:
        for f in csv_files:
            if state in f and 'DC-2017' not in f:
                sample_files.append(f)
                break
    
    if not sample_files:
        print("  Skipping food category analysis - no suitable files found")
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    category_names = {
        'sctg_1': 'Live animals & fish',
        'sctg_2': 'Cereal grains',
        'sctg_3': 'Agricultural products',
        'sctg_4': 'Animal feed & products',
        'sctg_5': 'Meat & seafood',
        'sctg_6': 'Milled grains & bakery',
        'sctg_7': 'Prepared foods & oils'
    }
    
    # Aggregate all imports by category
    all_categories = {cat: 0 for cat in category_names.keys()}
    
    for csv_file in sample_files[:4]:  # Limit to 4 files for clarity
        try:
            df = pd.read_csv(csv_file)
            for cat in category_names.keys():
                all_categories[cat] += df[cat].sum()
        except Exception as e:
            continue
    
    # Pie chart of category distribution
    ax = axes[0, 0]
    values = [all_categories[cat]/1e9 for cat in category_names.keys()]
    labels = [category_names[cat] for cat in category_names.keys()]
    
    # Only show non-zero categories
    non_zero = [(l, v) for l, v in zip(labels, values) if v > 0.01]
    if non_zero:
        labels_nz, values_nz = zip(*non_zero)
        wedges, texts, autotexts = ax.pie(values_nz, labels=labels_nz, autopct='%1.1f%%',
                                           startangle=90, textprops={'fontsize': 9})
        ax.set_title('Food Category Distribution (Sample Counties)', fontsize=14, fontweight='bold')
    
    # Bar chart of categories
    ax = axes[0, 1]
    bars = ax.bar(range(len(category_names)), values, color=plt.cm.Set3(range(len(category_names))))
    ax.set_xticks(range(len(category_names)))
    ax.set_xticklabels([category_names[cat] for cat in category_names.keys()], 
                        rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Value (Billion $)', fontsize=12, fontweight='bold')
    ax.set_title('Food Flows by Category (Sample Counties)', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for bar, val in zip(bars, values):
        if val > 0.01:
            ax.text(bar.get_x() + bar.get_width()/2., val,
                   f'${val:.2f}B', ha='center', va='bottom', fontsize=8)
    
    # Remove empty subplots
    axes[1, 0].axis('off')
    axes[1, 1].axis('off')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'food_categories.png', dpi=300, bbox_inches='tight')
    print("✓ Created: food_categories.png")
    plt.close()

def plot_trade_balance(state_df, county_df, output_dir):
    """Plot trade balance (exports - imports)."""
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # State-level trade balance for 2017
    year_data = state_df[state_df['Year'] == 2017].copy()
    year_data['Trade_Balance'] = (year_data['Exports'] - year_data['Imports']) / 1e9
    
    ax = axes[0]
    colors = ['#2ecc71' if x > 0 else '#e74c3c' for x in year_data['Trade_Balance']]
    bars = ax.bar(year_data['State'], year_data['Trade_Balance'], color=colors)
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax.set_xlabel('State', fontsize=12, fontweight='bold')
    ax.set_ylabel('Trade Balance (Billion $)', fontsize=12, fontweight='bold')
    ax.set_title('2017 State Food Trade Balance\n(Exports - Imports)', fontsize=14, fontweight='bold')
    ax.set_xticklabels(year_data['State'], rotation=45, ha='right')
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for bar, val in zip(bars, year_data['Trade_Balance']):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'${val:.2f}B', ha='center', 
               va='bottom' if val > 0 else 'top', fontsize=9, fontweight='bold')
    
    # County-level - show top surplus and deficit counties
    year_data = county_df[county_df['Year'] == 2017].copy()
    year_data['Trade_Balance'] = (year_data['Exports'] - year_data['Imports']) / 1e9
    
    # Top 5 surplus and deficit
    top5_surplus = year_data.nlargest(5, 'Trade_Balance')
    top5_deficit = year_data.nsmallest(5, 'Trade_Balance')
    combined = pd.concat([top5_deficit, top5_surplus]).sort_values('Trade_Balance')
    
    ax = axes[1]
    colors = ['#e74c3c' if x < 0 else '#2ecc71' for x in combined['Trade_Balance']]
    bars = ax.barh(range(len(combined)), combined['Trade_Balance'], color=colors)
    ax.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
    ax.set_yticks(range(len(combined)))
    ax.set_yticklabels(combined['County'], fontsize=9)
    ax.set_xlabel('Trade Balance (Billion $)', fontsize=12, fontweight='bold')
    ax.set_title('2017 County Food Trade Balance\n(Top 5 Surplus & Deficit)', fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels
    for i, (bar, val) in enumerate(zip(bars, combined['Trade_Balance'])):
        ax.text(val, i, f'  ${val:.2f}B' if val > 0 else f'${val:.2f}B  ', 
               va='center', ha='left' if val > 0 else 'right', fontsize=8)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'trade_balance.png', dpi=300, bbox_inches='tight')
    print("✓ Created: trade_balance.png")
    plt.close()

def plot_consumption_breakdown(state_df, output_dir):
    """Plot consumption breakdown: imports vs self-loop."""
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    for idx, year in enumerate([2012, 2017]):
        year_data = state_df[state_df['Year'] == year].copy()
        
        ax = axes[idx]
        x = np.arange(len(year_data))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, year_data['Imports']/1e9, width, 
                      label='Imports (External)', color='#e74c3c')
        bars2 = ax.bar(x + width/2, year_data['Self_Loop']/1e9, width, 
                      label='Self-Loop (Internal)', color='#2ecc71')
        
        ax.set_xlabel('State', fontsize=12, fontweight='bold')
        ax.set_ylabel('Value (Billion $)', fontsize=12, fontweight='bold')
        ax.set_title(f'{year} - Consumption Breakdown by Source', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(year_data['State'], rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'consumption_breakdown.png', dpi=300, bbox_inches='tight')
    print("✓ Created: consumption_breakdown.png")
    plt.close()

def main():
    # Setup paths
    script_dir = Path(__file__).parent
    output_dir = script_dir / 'visualizations'
    output_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("FoodFlows Data Visualization")
    print("=" * 60)
    print(f"Output directory: {output_dir}\n")
    
    # Load analysis results
    print("Loading analysis results...")
    county_df, state_df = load_analysis_results(script_dir)
    print(f"✓ Loaded {len(county_df)} county records")
    print(f"✓ Loaded {len(state_df)} state records\n")
    
    # Generate visualizations
    print("Generating visualizations...")
    print()
    
    plot_state_comparison(state_df, output_dir)
    plot_temporal_trends(state_df, output_dir)
    plot_county_analysis(county_df, output_dir)
    plot_food_categories(script_dir, output_dir)
    plot_trade_balance(state_df, county_df, output_dir)
    plot_consumption_breakdown(state_df, output_dir)
    
    print()
    print("=" * 60)
    print("✓ All visualizations created successfully!")
    print(f"✓ Files saved to: {output_dir}")
    print("=" * 60)
    print("\nGenerated files:")
    print("  1. state_comparison.png - State imports/exports and self-reliance")
    print("  2. temporal_trends.png - Changes from 2012 to 2017")
    print("  3. county_top10.png - Top 10 counties by consumption and self-reliance")
    print("  4. food_categories.png - Food category distribution")
    print("  5. trade_balance.png - Trade surplus/deficit analysis")
    print("  6. consumption_breakdown.png - Internal vs external food sources")

if __name__ == '__main__':
    main()
