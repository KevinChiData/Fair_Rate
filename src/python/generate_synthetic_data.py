# Fair Rate - Synthetic Auto Insurance Data Generator
# Generates realistic auto insurance datasets

import pandas as pd
import numpy as np

# Configuration
NUM_POLICIES = 10000
YEARS = 3
AVG_CLAIM_FREQ = 0.08
AVG_CLAIM_SEVERITY = 5000

# Risk factors
TERRITORY_FACTORS = {'Urban': 1.3, 'Suburban': 1.0, 'Rural': 0.8}
VEHICLE_FACTORS = {'Sedan': 1.0, 'SUV': 1.1, 'Truck': 1.15, 'Sports': 1.5, 'Luxury': 1.3}

def age_factor(age):
    """Risk factor based on age"""
    if age < 25: return 1.8
    if age < 35: return 1.2
    if age < 50: return 1.0
    if age < 65: return 0.9
    return 1.1

def credit_factor(score):
    """Risk factor based on credit score"""
    if score < 600: return 1.4
    if score < 700: return 1.1
    return 0.9

def generate_data():
    """Generate all synthetic data"""
    np.random.seed(42)
    
    policies = []
    claims = []
    exposures = []
    claim_id = 1
    
    # Generate policies and claims
    for i in range(1, NUM_POLICIES + 1):
        # Create policy
        age = np.random.randint(18, 78)
        territory = np.random.choice(['Urban', 'Suburban', 'Rural'])
        vehicle_type = np.random.choice(['Sedan', 'SUV', 'Truck', 'Sports', 'Luxury'])
        credit_score = np.random.randint(450, 800)
        prior_claims = 1 if np.random.random() < 0.15 else 0
        
        policy = {
            'policy_id': f'POL{i:06d}',
            'age': age,
            'territory': territory,
            'coverage_type': np.random.choice(['Liability Only', 'Standard', 'Comprehensive']),
            'vehicle_type': vehicle_type,
            'credit_score': credit_score,
            'years_licensed': min(age - 16, np.random.randint(1, 31)),
            'prior_claims': prior_claims,
            'effective_date': '2021-01-01'
        }
        policies.append(policy)
        
        # Calculate risk factor
        risk_factor = (
            TERRITORY_FACTORS[territory] * 
            age_factor(age) * 
            VEHICLE_FACTORS[vehicle_type] *
            credit_factor(credit_score) *
            (1.3 if prior_claims else 1.0)
        )
        
        # Generate claims for each year
        for year in range(YEARS):
            # Add exposure
            exposures.append({
                'policy_id': policy['policy_id'],
                'year': 2021 + year,
                'earned_exposure': 1.0,
                'risk_factor': round(risk_factor, 3)
            })
            
            # Generate claim if it occurs
            if np.random.random() < (AVG_CLAIM_FREQ * risk_factor):
                severity = np.random.gamma(2.5, (AVG_CLAIM_SEVERITY * risk_factor * 0.8 + AVG_CLAIM_SEVERITY * 0.4) / 2.5)
                
                claims.append({
                    'claim_id': f'CLM{claim_id:08d}',
                    'policy_id': policy['policy_id'],
                    'claim_year': 2021 + year,
                    'claim_date': f"{2021 + year}-{np.random.randint(1, 13):02d}-{np.random.randint(1, 29):02d}",
                    'claim_amount': int(severity),
                    'claim_type': np.random.choice(['Collision', 'Comprehensive'], p=[0.7, 0.3])
                })
                claim_id += 1
    
    return pd.DataFrame(policies), pd.DataFrame(claims), pd.DataFrame(exposures)

def save_data(policies, claims, exposures):
    policies.to_csv('data/policies_data.csv', index=False)
    claims.to_csv('data/claims_data.csv', index=False)
    exposures.to_csv('data/exposures_data.csv', index=False)
    
    print('✓ Data saved to data/ folder')

def print_stats(policies, claims, exposures):
    frequency = len(claims) / len(exposures)
    avg_severity = claims['claim_amount'].mean()
    
    print(f"""
{"=" * 50}
SYNTHETIC DATA STATISTICS
{"=" * 50}

Policies:          {len(policies):,}
Claims:            {len(claims):,}
Exposures:         {len(exposures):,}
Frequency:         {frequency * 100:.2f}%
Average Security:  ${avg_severity:,.2f})
Pure Premium:      ${frequency * avg_severity:,.2f}
{"=" * 50} \n""")

def main():
    print(f"\nGenerating {NUM_POLICIES:,} policies over {YEARS} years...\n")
    
    policies, claims, exposures = generate_data()
    print_stats(policies, claims, exposures)
    save_data(policies, claims, exposures)
    
    print("✓ Complete!\n")
    
    return policies, claims, exposures

if __name__ == "__main__":
    policies, claims, exposures = main()