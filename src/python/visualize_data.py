# Fair Rate - Data Visualization
# Creates basic charts and summary statistics

import pandas as pd
import matplotlib.pyplot as plt

def load_data():
    """Load generated datasets"""
    policies = pd.read_csv('data/policies_data.csv')
    claims = pd.read_csv('data/claims_data.csv')
    exposures = pd.read_csv('data/exposures_data.csv')
    return policies, claims, exposures

def create_charts(policies, claims, exposures):
    
    # Chart 1: Frequency by Territory
    territory_data = exposures.merge(policies[['policy_id', 'territory']], on='policy_id')
    territory_claims = claims.merge(policies[['policy_id', 'territory']], on='policy_id')
    
    freq_by_territory = {}
    for territory in ['Urban', 'Suburban', 'Rural']:
        exposures_count = len(territory_data[territory_data['territory'] == territory])
        claims_count = len(territory_claims[territory_claims['territory'] == territory])
        freq_by_territory[territory] = claims_count / exposures_count if exposures_count > 0 else 0
    
    plt.figure(figsize=(10, 6))
    plt.bar(freq_by_territory.keys(), freq_by_territory.values(), color=['#3b82f6', '#8b5cf6', '#10b981'])
    plt.title('Claim Frequency by Territory', fontsize=14, fontweight='bold')
    plt.xlabel('Territory')
    plt.ylabel('Claims per Exposure')
    plt.tight_layout()
    plt.savefig('output/frequency_by_territory.png', dpi=300)
    plt.close()
    print("✓ Saved: frequency_by_territory.png")
    
    # Chart 2: Claim Severity Distribution
    plt.figure(figsize=(10, 6))
    plt.hist(claims['claim_amount'], bins=50, color='#3b82f6', alpha=0.7, edgecolor='black')
    plt.axvline(claims['claim_amount'].mean(), color='red', linestyle='--', linewidth=2, 
                label=f'Mean: ${claims["claim_amount"].mean():,.0f}')
    plt.title('Claim Severity Distribution', fontsize=14, fontweight='bold')
    plt.xlabel('Claim Amount ($)')
    plt.ylabel('Frequency')
    plt.legend()
    plt.tight_layout()
    plt.savefig('output/severity_distribution.png', dpi=300)
    plt.close()
    print("✓ Saved: severity_distribution.png")
    
    # Chart 3: Age Distribution
    plt.figure(figsize=(10, 6))
    plt.hist(policies['age'], bins=30, color='#8b5cf6', alpha=0.7, edgecolor='black')
    plt.title('Driver Age Distribution', fontsize=14, fontweight='bold')
    plt.xlabel('Age')
    plt.ylabel('Number of Policies')
    plt.tight_layout()
    plt.savefig('output/age_distribution.png', dpi=300)
    plt.close()
    print("✓ Saved: age_distribution.png")
    
    # Chart 4: Claims Over Time
    claims_by_year = claims.groupby('claim_year').size()
    
    plt.figure(figsize=(10, 6))
    plt.plot(claims_by_year.index, claims_by_year.values, marker='o', color='#3b82f6', linewidth=2, markersize=8)
    plt.title('Claims Over Time', fontsize=14, fontweight='bold')
    plt.xlabel('Year')
    plt.ylabel('Number of Claims')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('output/claims_over_time.png', dpi=300)
    plt.close()
    print("✓ Saved: claims_over_time.png")

def create_summary_report(policies, claims, exposures):
    """Generate simple text summary"""
    
    total_claims = len(claims)
    total_exposures = len(exposures)
    frequency = total_claims / total_exposures
    avg_severity = claims['claim_amount'].mean()
    pure_premium = frequency * avg_severity
    
    report = f"""
{'='*60}
FAIR RATE - SUMMARY REPORT
{'='*60}

DATASET OVERVIEW
{'-'*60}
Total Policies:          {len(policies):,}
Total Claims:            {total_claims:,}
Total Exposures:         {total_exposures:,}

LOSS METRICS
{'-'*60}
Claim Frequency:         {frequency:.4f} ({frequency*100:.2f}%)
Average Severity:        ${avg_severity:,.2f}
Pure Premium:            ${pure_premium:,.2f}

SEVERITY STATISTICS
{'-'*60}
Minimum Claim:           ${claims['claim_amount'].min():,.2f}
Median Claim:            ${claims['claim_amount'].median():,.2f}
Maximum Claim:           ${claims['claim_amount'].max():,.2f}

{'='*60}
"""
    
    # Save and print report
    with open('output/summary_report.txt', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(report)
    print("✓ Saved: summary_report.txt")

def main():
    print("\nLoading data...\n")
    policies, claims, exposures = load_data()
    
    print("Creating charts...\n")
    create_charts(policies, claims, exposures)
    
    print("\nGenerating summary report...\n")
    create_summary_report(policies, claims, exposures)
    
    print("\n✓ Complete! Check the 'output/' folder.\n")

if __name__ == "__main__":
    main()