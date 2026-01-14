"""
Fair Rate - Interactive Insurance Data Dashboard
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Page configuration
st.set_page_config(
    page_title="Fair Rate Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1e40af;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #64748b;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 0.5rem;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Load data with caching
@st.cache_data
def load_data():
    """Load all datasets"""
    try:
        policies = pd.read_csv('data/policies_data.csv')
        claims = pd.read_csv('data/claims_data.csv')
        exposures = pd.read_csv('data/exposures_data.csv')
        return policies, claims, exposures
    except FileNotFoundError:
        st.error("⚠️ Data files not found! Please run `generate_synthetic_data.py` first.")
        st.stop()

# Load data
policies, claims, exposures = load_data()

# Merge claims with policies for analysis
policy_claims = claims.groupby('policy_id').agg({
    'claim_id': 'count',
    'claim_amount': 'sum'
}).reset_index()
policy_claims.columns = ['policy_id', 'claim_count', 'total_claims_amount']

merged_data = policies.merge(policy_claims, on='policy_id', how='left')
merged_data['claim_count'] = merged_data['claim_count'].fillna(0)
merged_data['total_claims_amount'] = merged_data['total_claims_amount'].fillna(0)
merged_data['has_claim'] = (merged_data['claim_count'] > 0).astype(int)

# Header
st.markdown('<p class="main-header">📊 Fair Rate Insurance Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Actuarial Pricing Engine - Data Explorer</p>', unsafe_allow_html=True)

# Sidebar filters
st.sidebar.header("🔍 Filters")

# Territory filter
territories = st.sidebar.multiselect(
    "Territory",
    options=policies['territory'].unique(),
    default=policies['territory'].unique()
)

# Age range filter
age_range = st.sidebar.slider(
    "Driver Age Range",
    min_value=int(policies['age'].min()),
    max_value=int(policies['age'].max()),
    value=(int(policies['age'].min()), int(policies['age'].max()))
)

# Vehicle type filter
vehicle_types = st.sidebar.multiselect(
    "Vehicle Type",
    options=policies['vehicle_type'].unique(),
    default=policies['vehicle_type'].unique()
)

# Coverage type filter
coverage_types = st.sidebar.multiselect(
    "Coverage Type",
    options=policies['coverage_type'].unique(),
    default=policies['coverage_type'].unique()
)

# Apply filters
filtered_data = merged_data[
    (merged_data['territory'].isin(territories)) &
    (merged_data['age'] >= age_range[0]) &
    (merged_data['age'] <= age_range[1]) &
    (merged_data['vehicle_type'].isin(vehicle_types)) &
    (merged_data['coverage_type'].isin(coverage_types))
]

filtered_claims = claims[claims['policy_id'].isin(filtered_data['policy_id'])]
filtered_exposures = exposures[exposures['policy_id'].isin(filtered_data['policy_id'])]

# Calculate key metrics
total_policies = len(filtered_data)
total_claims = len(filtered_claims)
total_exposures = len(filtered_exposures)
claim_frequency = total_claims / total_exposures if total_exposures > 0 else 0
avg_severity = filtered_claims['claim_amount'].mean() if len(filtered_claims) > 0 else 0
pure_premium = claim_frequency * avg_severity

# Key Metrics Row
st.markdown("### 📈 Key Metrics")
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric("Policies", f"{total_policies:,}")
with col2:
    st.metric("Claims", f"{total_claims:,}")
with col3:
    st.metric("Exposures", f"{total_exposures:,}")
with col4:
    st.metric("Frequency", f"{claim_frequency*100:.2f}%")
with col5:
    st.metric("Avg Severity", f"${avg_severity:,.0f}")
with col6:
    st.metric("Pure Premium", f"${pure_premium:,.0f}")

st.divider()

# Create tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview", 
    "🎯 Frequency Analysis", 
    "💰 Severity Analysis", 
    "📋 Data Tables",
    "📥 Export"
])

# TAB 1: Overview
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Territory Distribution")
        territory_counts = filtered_data['territory'].value_counts()
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = ['#3b82f6', '#8b5cf6', '#10b981']
        territory_counts.plot(kind='bar', ax=ax, color=colors)
        ax.set_xlabel('Territory')
        ax.set_ylabel('Number of Policies')
        ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    
    with col2:
        st.markdown("#### Coverage Type Distribution")
        coverage_counts = filtered_data['coverage_type'].value_counts()
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = ['#3b82f6', '#8b5cf6', '#10b981']
        ax.pie(coverage_counts, labels=coverage_counts.index, autopct='%1.1f%%', 
               colors=colors, startangle=90)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("#### Age Distribution")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.hist(filtered_data['age'], bins=30, color='#8b5cf6', alpha=0.7, edgecolor='black')
        ax.set_xlabel('Age')
        ax.set_ylabel('Frequency')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    
    with col4:
        st.markdown("#### Vehicle Type Distribution")
        vehicle_counts = filtered_data['vehicle_type'].value_counts()
        fig, ax = plt.subplots(figsize=(8, 6))
        vehicle_counts.plot(kind='barh', ax=ax, color='#10b981')
        ax.set_xlabel('Number of Policies')
        ax.set_ylabel('Vehicle Type')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

# TAB 2: Frequency Analysis
with tab2:
    st.markdown("### Claim Frequency Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Frequency by Territory")
        territory_exposure = filtered_exposures.merge(
            filtered_data[['policy_id', 'territory']], 
            on='policy_id'
        )
        territory_claims = filtered_claims.merge(
            filtered_data[['policy_id', 'territory']], 
            on='policy_id'
        )
        
        freq_data = []
        for terr in filtered_data['territory'].unique():
            terr_exp = territory_exposure[territory_exposure['territory'] == terr]['earned_exposure'].sum()
            terr_claims = len(territory_claims[territory_claims['territory'] == terr])
            freq = terr_claims / terr_exp if terr_exp > 0 else 0
            freq_data.append({'Territory': terr, 'Frequency': freq})
        
        freq_df = pd.DataFrame(freq_data)
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.bar(freq_df['Territory'], freq_df['Frequency'], color=['#3b82f6', '#8b5cf6', '#10b981'])
        ax.set_xlabel('Territory')
        ax.set_ylabel('Claims per Exposure')
        ax.set_title('Claim Frequency by Territory')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
        
        st.dataframe(freq_df.style.format({'Frequency': '{:.4f}'}), use_container_width=True)
    
    with col2:
        st.markdown("#### Frequency by Vehicle Type")
        vehicle_freq = filtered_data.groupby('vehicle_type')['has_claim'].mean().sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=(8, 6))
        vehicle_freq.plot(kind='bar', ax=ax, color='#10b981')
        ax.set_xlabel('Vehicle Type')
        ax.set_ylabel('Claim Frequency')
        ax.set_title('Claim Frequency by Vehicle Type')
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
        
        st.dataframe(
            vehicle_freq.reset_index().rename(columns={'has_claim': 'Frequency'})\
                .style.format({'Frequency': '{:.4f}'}),
            use_container_width=True
        )
    
    st.markdown("#### Frequency by Age Group")
    filtered_data['age_group'] = pd.cut(
        filtered_data['age'], 
        bins=[0, 25, 35, 50, 65, 100],
        labels=['18-24', '25-34', '35-49', '50-64', '65+']
    )
    age_freq = filtered_data.groupby('age_group')['has_claim'].mean()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    age_freq.plot(kind='bar', ax=ax, color='#8b5cf6')
    ax.set_xlabel('Age Group')
    ax.set_ylabel('Claim Frequency')
    ax.set_title('Claim Frequency by Age Group')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

# TAB 3: Severity Analysis
with tab3:
    st.markdown("### Claim Severity Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Severity Distribution")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.hist(filtered_claims['claim_amount'], bins=50, color='#3b82f6', alpha=0.7, edgecolor='black')
        ax.axvline(filtered_claims['claim_amount'].mean(), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: ${filtered_claims["claim_amount"].mean():,.0f}')
        ax.set_xlabel('Claim Amount ($)')
        ax.set_ylabel('Frequency')
        ax.set_title('Distribution of Claim Amounts')
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()
    
    with col2:
        st.markdown("#### Severity Statistics")
        severity_stats = {
            'Metric': ['Minimum', '25th Percentile', 'Median', '75th Percentile', 'Maximum', 'Mean', 'Std Dev'],
            'Value': [
                f"${filtered_claims['claim_amount'].min():,.2f}",
                f"${filtered_claims['claim_amount'].quantile(0.25):,.2f}",
                f"${filtered_claims['claim_amount'].median():,.2f}",
                f"${filtered_claims['claim_amount'].quantile(0.75):,.2f}",
                f"${filtered_claims['claim_amount'].max():,.2f}",
                f"${filtered_claims['claim_amount'].mean():,.2f}",
                f"${filtered_claims['claim_amount'].std():,.2f}"
            ]
        }
        st.dataframe(pd.DataFrame(severity_stats), use_container_width=True, hide_index=True)
    
    st.markdown("#### Average Severity by Vehicle Type")
    severity_by_vehicle = filtered_claims.merge(
        filtered_data[['policy_id', 'vehicle_type']], 
        on='policy_id'
    ).groupby('vehicle_type')['claim_amount'].mean().sort_values(ascending=False)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    severity_by_vehicle.plot(kind='bar', ax=ax, color='#10b981')
    ax.set_xlabel('Vehicle Type')
    ax.set_ylabel('Average Claim Amount ($)')
    ax.set_title('Average Severity by Vehicle Type')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()
    
    st.markdown("#### Claims Over Time")
    claims_by_year = filtered_claims.groupby('claim_year').agg({
        'claim_id': 'count',
        'claim_amount': 'sum'
    }).reset_index()
    claims_by_year.columns = ['Year', 'Claim Count', 'Total Amount']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    ax1.plot(claims_by_year['Year'], claims_by_year['Claim Count'], 
             marker='o', color='#3b82f6', linewidth=2, markersize=8)
    ax1.set_xlabel('Year')
    ax1.set_ylabel('Number of Claims')
    ax1.set_title('Claim Count by Year')
    ax1.grid(True, alpha=0.3)
    
    ax2.bar(claims_by_year['Year'], claims_by_year['Total Amount'], color='#8b5cf6')
    ax2.set_xlabel('Year')
    ax2.set_ylabel('Total Claims Amount ($)')
    ax2.set_title('Total Claims Amount by Year')
    
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

# TAB 4: Data Tables
with tab4:
    st.markdown("### Data Explorer")
    
    table_choice = st.selectbox(
        "Select Table to View",
        ["Policies", "Claims", "Exposures", "Merged Analysis"]
    )
    
    if table_choice == "Policies":
        st.dataframe(filtered_data, use_container_width=True, height=400)
        st.caption(f"Showing {len(filtered_data):,} policies")
    
    elif table_choice == "Claims":
        st.dataframe(filtered_claims, use_container_width=True, height=400)
        st.caption(f"Showing {len(filtered_claims):,} claims")
    
    elif table_choice == "Exposures":
        st.dataframe(filtered_exposures, use_container_width=True, height=400)
        st.caption(f"Showing {len(filtered_exposures):,} exposure records")
    
    elif table_choice == "Merged Analysis":
        analysis_df = filtered_data[['policy_id', 'age', 'territory', 'vehicle_type', 
                                      'coverage_type', 'credit_score', 'claim_count', 
                                      'total_claims_amount', 'has_claim']]
        st.dataframe(analysis_df, use_container_width=True, height=400)
        st.caption(f"Showing {len(analysis_df):,} policies with claim information")

# TAB 5: Export
with tab5:
    st.markdown("### 📥 Export Data")
    
    st.markdown("#### Download Filtered Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.download_button(
            label="📄 Download Filtered Policies",
            data=filtered_data.to_csv(index=False),
            file_name="filtered_policies.csv",
            mime="text/csv"
        )
    
    with col2:
        st.download_button(
            label="📄 Download Filtered Claims",
            data=filtered_claims.to_csv(index=False),
            file_name="filtered_claims.csv",
            mime="text/csv"
        )
    
    with col3:
        st.download_button(
            label="📄 Download Filtered Exposures",
            data=filtered_exposures.to_csv(index=False),
            file_name="filtered_exposures.csv",
            mime="text/csv"
        )
    
    st.divider()
    
    st.markdown("#### Summary Report")
    
    summary_report = f"""
FAIR RATE - SUMMARY REPORT (FILTERED DATA)
{'='*60}

DATASET OVERVIEW
{'-'*60}
Total Policies:          {total_policies:,}
Total Claims:            {total_claims:,}
Total Exposures:         {total_exposures:,}

LOSS METRICS
{'-'*60}
Claim Frequency:         {claim_frequency:.4f} ({claim_frequency*100:.2f}%)
Average Severity:        ${avg_severity:,.2f}
Pure Premium:            ${pure_premium:,.2f}

APPLIED FILTERS
{'-'*60}
Territories:             {', '.join(territories)}
Age Range:               {age_range[0]} - {age_range[1]}
Vehicle Types:           {', '.join(vehicle_types)}
Coverage Types:          {', '.join(coverage_types)}

{'='*60}
"""
    
    st.text_area("Report Preview", summary_report, height=300)
    
    st.download_button(
        label="📄 Download Summary Report",
        data=summary_report,
        file_name="summary_report.txt",
        mime="text/plain"
    )

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #64748b; padding: 1rem;'>
        Fair Rate Actuarial Pricing Engine | Built with Streamlit
    </div>
""", unsafe_allow_html=True)