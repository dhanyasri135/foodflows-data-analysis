# FoodFlows Data - Washington DC Metropolitan Area

## Overview

This dataset contains food flow data for counties in the Washington DC metropolitan area, documenting the movement of food products from source counties (identified by FIPS codes) to destination counties. The data is sourced from [foodflows.org](https://foodflows.org) and covers two time periods: **2012** and **2017**.

## Dataset Structure

### File Naming Convention
Files follow the pattern: `foodflows-county-[Location][State]-[Year]-All Food Categories.csv`

- **Location**: County name or DC
- **State**: MD (Maryland), VA (Virginia), WV (West Virginia), or DC (District of Columbia)
- **Year**: 2012 (labeled as "original") or 2017

### Data Coverage

The dataset includes **42 CSV files** covering **21 counties/jurisdictions** across **2 time periods**:

#### Maryland Counties (8)
- Anne Arundel County
- Calvert County
- Charles County
- Frederick County
- Howard County
- Montgomery County
- Prince George's County
- St. Mary's County
- Washington County

#### Virginia Counties (11)
- Carroll County
- Clarke County
- Culpeper County
- Fairfax County
- Fauquier County
- King George County
- Loudoun County
- Prince William County
- Rappahannock County
- Stafford County

#### West Virginia Counties (1)
- Jefferson County

#### District of Columbia (1)
- Washington, DC

### Data Schema

Each CSV file contains the following columns:

| Column Name | Description |
|-------------|-------------|
| `source_fips` | FIPS code of the source county (where food originates) |
| `dest_fips` | FIPS code of the destination county (where food is delivered) |
| `sctg_1` | Food category 1 - Live animals and fish |
| `sctg_2` | Food category 2 - Cereal grains |
| `sctg_3` | Food category 3 - Agricultural products (except animal feed, cereal grains, and forage products) |
| `sctg_4` | Food category 4 - Animal feed, eggs, honey, and other products of animal origin |
| `sctg_5` | Food category 5 - Meat, fish, seafood, and their preparations |
| `sctg_6` | Food category 6 - Milled grain products and preparations, and bakery products |
| `sctg_7` | Food category 7 - Other prepared foodstuffs, fats, and oils |
| `total` | Total food flow value (sum of all categories) |

**Note**: Values appear to be in dollars (USD) representing the monetary value of food flows between counties.

## Data Format

- **File Format**: CSV (Comma-Separated Values)
- **Encoding**: UTF-8
- **Header Row**: Yes (first row contains column names)
- **Numeric Format**: Decimal numbers with varying precision
- **Missing Values**: Represented as 0

## Use Cases

This dataset can be used for:

1. **Food System Analysis**: Understanding regional food supply chains and dependencies
2. **Food Security Research**: Identifying food sourcing patterns and vulnerabilities
3. **Economic Impact Studies**: Analyzing the economic value of food flows
4. **Urban Planning**: Informing food policy and infrastructure decisions
5. **Temporal Analysis**: Comparing food flow changes between 2012 and 2017
6. **Regional Comparisons**: Examining differences across the DC metropolitan area

## Data Source

Data obtained from [FoodFlows.org](https://foodflows.org), which provides estimates of county-level food flows in the United States based on the Freight Analysis Framework (FAF) and other data sources.

## Notes

- The 2012 files are labeled as "(original)" in their filenames
- Each destination county has food flows from multiple source counties across the United States
- Not all food categories (sctg_1 through sctg_7) have values for every source-destination pair
- FIPS codes are 5-digit codes that uniquely identify U.S. counties

## Data Quality Considerations

- Values represent estimates based on modeling and may not reflect exact food flows
- Zero values may indicate either no flow or flows below the reporting threshold
- Data aggregates all food within each SCTG category and does not provide product-level detail

---

*Last Updated: October 2025*
