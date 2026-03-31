# %% [markdown]
# # Hospital Patient Readmission Analysis
# **Dataset:** Diabetes 130-US Hospitals (1999–2008)
# **Goal:** Identify factors that drive 30-day patient readmissions
# **Tools:** Pandas, Matplotlib, Seaborn, SQLite
#
# ---

# %% [markdown]
# ## 1. Setup & Data Loading

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import sqlite3
import warnings
warnings.filterwarnings('ignore')

# Plot styling
sns.set_theme(style='whitegrid', palette='muted')
plt.rcParams.update({
    'figure.dpi': 120,
    'font.size': 11,
    'axes.titlesize': 13,
    'axes.titleweight': 'bold',
    'axes.spines.top': False,
    'axes.spines.right': False,
})

COLORS = {
    'primary':  '#1D9E75',
    'danger':   '#D85A30',
    'neutral':  '#888780',
    'blue':     '#378ADD',
    'purple':   '#7F77DD',
}

# %%
# Load dataset
# Download from: https://www.kaggle.com/datasets/brandao/diabetes
df = pd.read_csv('diabetic_data.csv', na_values=['?'])

print(f"Shape: {df.shape}")
df.head()

# %% [markdown]
# ## 2. Data Cleaning & Preprocessing

# %%
# Drop columns with too many missing values
drop_cols = ['weight', 'payer_code', 'medical_specialty']
df.drop(columns=drop_cols, inplace=True)

# Drop duplicate patients (keep first encounter per patient)
df.drop_duplicates(subset='patient_nbr', keep='first', inplace=True)
print(f"After deduplication: {df.shape}")

# Clean gender
df = df[df['gender'].isin(['Male', 'Female'])]

# Remove expired / hospice discharge (not useful for readmission prediction)
df = df[~df['discharge_disposition_id'].isin([11, 13, 14, 19, 20, 21])]

# Encode readmission: 1 = readmitted within 30 days, 0 = otherwise
df['readmitted_30d'] = (df['readmitted'] == '<30').astype(int)

print(f"\nReadmission rate: {df['readmitted_30d'].mean():.2%}")
print(df['readmitted'].value_counts())

# %% [markdown]
# ## 3. Missing Value Analysis

# %%
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.barh(missing.index, missing.values, color=COLORS['neutral'], edgecolor='white')
ax.bar_label(bars, padding=4, fontsize=10)
ax.set_xlabel('Missing count')
ax.set_title('Missing values by column')
plt.tight_layout()
plt.savefig('01_missing_values.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 4. Overall Readmission Distribution

# %%
readmit_counts = df['readmitted'].value_counts()
labels = {'<30': 'Readmitted < 30 days', '>30': 'Readmitted > 30 days', 'NO': 'Not readmitted'}

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Bar chart
colors = [COLORS['danger'], COLORS['neutral'], COLORS['primary']]
axes[0].bar([labels.get(k, k) for k in readmit_counts.index],
            readmit_counts.values, color=colors, edgecolor='white', linewidth=0.8)
axes[0].set_ylabel('Patient count')
axes[0].set_title('Readmission outcome distribution')
for i, v in enumerate(readmit_counts.values):
    axes[0].text(i, v + 200, f'{v:,}', ha='center', fontsize=10)

# Pie chart
axes[1].pie(readmit_counts.values,
            labels=[labels.get(k, k) for k in readmit_counts.index],
            colors=colors, autopct='%1.1f%%', startangle=140,
            wedgeprops={'edgecolor': 'white', 'linewidth': 1.5})
axes[1].set_title('Readmission share (%)')

plt.suptitle('Patient Readmission Overview', fontsize=14, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig('02_readmission_distribution.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 5. Readmission Rate by Age Group

# %%
age_order = ['[0-10)', '[10-20)', '[20-30)', '[30-40)', '[40-50)',
             '[50-60)', '[60-70)', '[70-80)', '[80-90)', '[90-100)']

age_stats = (df.groupby('age')['readmitted_30d']
               .agg(['mean', 'count'])
               .reindex(age_order)
               .reset_index())
age_stats['mean_pct'] = age_stats['mean'] * 100

fig, ax1 = plt.subplots(figsize=(10, 5))
ax2 = ax1.twinx()

bars = ax1.bar(age_stats['age'], age_stats['mean_pct'],
               color=COLORS['danger'], alpha=0.75, label='Readmission rate (%)')
ax2.plot(age_stats['age'], age_stats['count'],
         color=COLORS['blue'], marker='o', linewidth=2, label='Patient count')

ax1.set_ylabel('30-day readmission rate (%)', color=COLORS['danger'])
ax2.set_ylabel('Number of patients', color=COLORS['blue'])
ax1.set_xlabel('Age group')
ax1.set_title('Readmission Rate & Patient Volume by Age Group')
plt.xticks(rotation=30)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

plt.tight_layout()
plt.savefig('03_readmission_by_age.png', bbox_inches='tight')
plt.show()

print("\nKey finding:")
print(age_stats[['age', 'mean_pct', 'count']].to_string(index=False))

# %% [markdown]
# ## 6. Readmission Rate by Number of Prior Inpatient Visits

# %%
prior = (df.groupby('number_inpatient')['readmitted_30d']
           .agg(['mean', 'count'])
           .reset_index())
prior = prior[prior['count'] > 50]  # filter sparse buckets
prior['mean_pct'] = prior['mean'] * 100

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(prior['number_inpatient'], prior['mean_pct'],
        marker='s', color=COLORS['purple'], linewidth=2.5, markersize=7)
ax.fill_between(prior['number_inpatient'], prior['mean_pct'],
                alpha=0.15, color=COLORS['purple'])
ax.set_xlabel('Number of prior inpatient visits')
ax.set_ylabel('30-day readmission rate (%)')
ax.set_title('Prior Inpatient Visits vs 30-Day Readmission Rate')
plt.tight_layout()
plt.savefig('04_prior_visits_readmission.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 7. Top 15 Primary Diagnoses by Readmission Count

# %%
diag_stats = (df.groupby('diag_1')
                .agg(total=('readmitted_30d', 'count'),
                     readmitted=('readmitted_30d', 'sum'))
                .assign(rate=lambda x: x['readmitted'] / x['total'] * 100)
                .sort_values('readmitted', ascending=False)
                .head(15)
                .reset_index())

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(diag_stats['diag_1'][::-1], diag_stats['readmitted'][::-1],
               color=COLORS['danger'], alpha=0.8, edgecolor='white')
ax.set_xlabel('Number of 30-day readmissions')
ax.set_ylabel('Primary diagnosis code (ICD-9)')
ax.set_title('Top 15 Primary Diagnoses by 30-Day Readmission Count')

for bar, rate in zip(bars, diag_stats['rate'][::-1]):
    ax.text(bar.get_width() + 10, bar.get_y() + bar.get_height() / 2,
            f'{rate:.1f}%', va='center', fontsize=9, color=COLORS['neutral'])
ax.text(1, 1.02, 'Rate %', transform=ax.transAxes, fontsize=9,
        color=COLORS['neutral'], ha='right')

plt.tight_layout()
plt.savefig('05_top_diagnoses.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 8. Correlation Heatmap of Numerical Features

# %%
num_cols = ['time_in_hospital', 'num_lab_procedures', 'num_procedures',
            'num_medications', 'number_outpatient', 'number_emergency',
            'number_inpatient', 'number_diagnoses', 'readmitted_30d']

corr = df[num_cols].corr()

fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt='.2f', cmap='RdYlGn',
            center=0, vmin=-1, vmax=1, linewidths=0.5,
            cbar_kws={'shrink': 0.8}, ax=ax)
ax.set_title('Correlation Heatmap — Numerical Features vs Readmission')
plt.xticks(rotation=35, ha='right')
plt.tight_layout()
plt.savefig('06_correlation_heatmap.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 9. Hospital Stay Duration vs Readmission

# %%
stay_buckets = pd.cut(df['time_in_hospital'],
                      bins=[0, 2, 5, 8, 14],
                      labels=['1-2 days', '3-5 days', '6-8 days', '9+ days'])
stay_stats = (df.assign(stay_bucket=stay_buckets)
                .groupby('stay_bucket', observed=True)['readmitted_30d']
                .mean() * 100).reset_index()

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(stay_stats['stay_bucket'], stay_stats['readmitted_30d'],
       color=[COLORS['primary'], COLORS['blue'], COLORS['neutral'], COLORS['danger']],
       edgecolor='white', linewidth=0.8)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.set_xlabel('Hospital stay duration')
ax.set_ylabel('30-day readmission rate')
ax.set_title('Readmission Rate by Length of Hospital Stay')
for i, v in enumerate(stay_stats['readmitted_30d']):
    ax.text(i, v + 0.2, f'{v:.1f}%', ha='center', fontsize=10)
plt.tight_layout()
plt.savefig('07_stay_duration.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 10. Medication Change & Diabetes Medication Effect

# %%
med_pivot = (df.groupby(['diabetesMed', 'change'])['readmitted_30d']
               .mean() * 100).unstack()

fig, ax = plt.subplots(figsize=(7, 5))
med_pivot.plot(kind='bar', ax=ax, color=[COLORS['neutral'], COLORS['danger']],
               edgecolor='white', width=0.6)
ax.yaxis.set_major_formatter(mtick.PercentFormatter())
ax.set_xlabel('On diabetes medication')
ax.set_ylabel('30-day readmission rate')
ax.set_title('Readmission Rate: Diabetes Medication & Dosage Change')
ax.legend(title='Medication changed', labels=['No', 'Yes'])
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig('08_medication_effect.png', bbox_inches='tight')
plt.show()

# %% [markdown]
# ## 11. Key Findings Summary

# %%
print("=" * 60)
print("KEY FINDINGS")
print("=" * 60)

overall_rate = df['readmitted_30d'].mean()
print(f"\n1. Overall 30-day readmission rate: {overall_rate:.2%}")

age_max = age_stats.loc[age_stats['mean_pct'].idxmax()]
print(f"\n2. Highest readmission age group: {age_max['age']} "
      f"({age_max['mean_pct']:.1f}%)")

prior_high = prior[prior['number_inpatient'] >= 3]['mean_pct'].mean()
print(f"\n3. Patients with 3+ prior admissions avg readmit rate: {prior_high:.1f}%")

top_diag = diag_stats.iloc[0]
print(f"\n4. Most readmission-causing primary diagnosis: "
      f"ICD-9 {top_diag['diag_1']} ({int(top_diag['readmitted'])} cases)")

corr_with_readmit = corr['readmitted_30d'].drop('readmitted_30d').abs().sort_values(ascending=False)
print(f"\n5. Strongest numerical correlate with readmission: "
      f"{corr_with_readmit.index[0]} (r={corr_with_readmit.iloc[0]:.3f})")

print("\n" + "=" * 60)
print("All charts saved as PNG files.")
print("=" * 60)
