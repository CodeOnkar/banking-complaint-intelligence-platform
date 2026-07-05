
import pandas as pd
import numpy as np
import re
import warnings
from collections import Counter
warnings.filterwarnings('ignore')

PATH = r'd:\data analysis project\complaints.csv\complaints.csv'
CHUNKSIZE = 100_000

# ============================================================
# EFFICIENT CHUNKED LOADING
# ============================================================
print("=" * 70)
print("LOADING DATASET IN CHUNKS...")
print("=" * 70)

COLS = ['Date received', 'Product', 'Sub-product', 'Issue', 'Sub-issue',
        'Consumer complaint narrative', 'Company public response', 'Company',
        'State', 'ZIP code', 'Tags', 'Consumer consent provided?',
        'Submitted via', 'Date sent to company', 'Company response to consumer',
        'Timely response?', 'Consumer disputed?', 'Complaint ID']

DTYPES = {
    'Product': 'category',
    'Sub-product': 'category',
    'Issue': 'category',
    'Sub-issue': 'category',
    'Company public response': 'category',
    'Company': 'category',
    'State': 'category',
    'Consumer consent provided?': 'category',
    'Submitted via': 'category',
    'Company response to consumer': 'category',
    'Timely response?': 'category',
    'Consumer disputed?': 'category',
    'Tags': 'category',
    'Complaint ID': 'int32',
}

chunks = []
total_rows = 0
for i, chunk in enumerate(pd.read_csv(PATH, usecols=COLS, dtype=DTYPES, chunksize=CHUNKSIZE, low_memory=True)):
    chunk['Date received'] = pd.to_datetime(chunk['Date received'], errors='coerce')
    chunks.append(chunk)
    total_rows += len(chunk)
    if (i+1) % 5 == 0:
        print(f"  Loaded {total_rows:,} rows...")

df = pd.concat(chunks, ignore_index=True)
del chunks
import gc; gc.collect()

print(f"\nDataset fully loaded: {df.shape[0]:,} rows x {df.shape[1]} columns")

# ============================================================
# SECTION 1: DATASET OVERVIEW
# ============================================================
print("\n" + "=" * 70)
print("SECTION 1: DATASET OVERVIEW")
print("=" * 70)

print(f"\n1. Total Rows: {df.shape[0]:,}")
print(f"2. Total Columns: {df.shape[1]}")

print(f"\n3. Columns with Data Types:")
for col in df.columns:
    print(f"   - {col}: {df[col].dtype}")

print(f"\n4. Missing Values:")
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)
for col in df.columns:
    print(f"   - {col}: {missing[col]:,} missing ({missing_pct[col]}%)")

print(f"\n5. Duplicate Records:")
dups = df.duplicated().sum()
print(f"   - Duplicate rows: {dups:,}")
dup_ids = df.duplicated(subset=['Complaint ID']).sum()
print(f"   - Duplicate Complaint IDs: {dup_ids:,}")

print(f"\n6. Data Quality Assessment:")
total = len(df)
print(f"   - Total records: {total:,}")
complete = df.dropna().shape[0]
print(f"   - Complete rows (no missing): {complete:,} ({complete/total*100:.1f}%)")
narr = df['Consumer complaint narrative'].notna().sum()
print(f"   - Narrative availability: {narr:,} ({narr/total*100:.1f}%)")
state_avail = df['State'].notna().sum()
print(f"   - State available: {state_avail:,} ({state_avail/total*100:.1f}%)")
zip_avail = df['ZIP code'].notna().sum()
print(f"   - ZIP code available: {zip_avail:,} ({zip_avail/total*100:.1f}%)")
tags_avail = df['Tags'].notna().sum()
print(f"   - Tags available: {tags_avail:,} ({tags_avail/total*100:.1f}%)")
disp_avail = df['Consumer disputed?'].notna().sum()
print(f"   - Consumer disputed available: {disp_avail:,} ({disp_avail/total*100:.1f}%)")

# ============================================================
# SECTION 3A: COMPLAINT VOLUME
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3A: COMPLAINT VOLUME ANALYSIS")
print("=" * 70)

df['Year'] = df['Date received'].dt.year.astype('Int16')
df['Month'] = df['Date received'].dt.month.astype('Int8')

print(f"\nTotal Complaints: {len(df):,}")
print(f"Date Range: {df['Date received'].min()} to {df['Date received'].max()}")

print(f"\nComplaints by Year:")
yr = df.groupby('Year', observed=True).size().reset_index(name='Count')
for _, row in yr.iterrows():
    print(f"   {int(row['Year'])}: {int(row['Count']):,}")

print(f"\nComplaints by Month (All Years Combined):")
mo = df.groupby('Month', observed=True).size().reset_index(name='Count')
month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
for _, row in mo.iterrows():
    print(f"   {month_names[int(row['Month'])]}: {int(row['Count']):,}")

print(f"\nYear-over-Year Growth:")
yr_sorted = yr.dropna().sort_values('Year')
for i in range(1, len(yr_sorted)):
    prev = yr_sorted.iloc[i-1]['Count']
    curr = yr_sorted.iloc[i]['Count']
    growth = ((curr - prev) / prev * 100)
    print(f"   {int(yr_sorted.iloc[i]['Year'])}: {growth:+.1f}% YoY")

# ============================================================
# SECTION 3B: PRODUCT ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3B: PRODUCT ANALYSIS")
print("=" * 70)

print(f"\nTop 15 Products:")
prod = df['Product'].value_counts().head(15)
for p, c in prod.items():
    print(f"   {str(p)[:65]}: {c:,} ({c/len(df)*100:.1f}%)")

print(f"\nTop 15 Sub-Products:")
subprod = df['Sub-product'].value_counts().head(15)
for p, c in subprod.items():
    print(f"   {str(p)[:65]}: {c:,} ({c/len(df)*100:.1f}%)")

print(f"\nProduct Trend (Top 5 Products by Year):")
df_recent = df[df['Year'].notna() & (df['Year'] >= 2018)]
prod_yr = df_recent.groupby(['Year', 'Product'], observed=True).size().unstack(fill_value=0)
top5_prod = df['Product'].value_counts().head(5).index
for prod_name in top5_prod:
    if prod_name in prod_yr.columns:
        row = prod_yr[prod_name]
        trend_str = ", ".join([f"{int(y)}:{int(c):,}" for y, c in zip(row.index, row.values)])
        print(f"   {str(prod_name)[:50]}: {trend_str}")

# ============================================================
# SECTION 3C: ISSUE ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3C: ISSUE ANALYSIS")
print("=" * 70)

print(f"\nTop 20 Issues:")
issues = df['Issue'].value_counts().head(20)
for i, (issue, cnt) in enumerate(issues.items(), 1):
    print(f"   {i:2}. {str(issue)[:65]}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

print(f"\nTop 15 Sub-Issues:")
sub_issues = df['Sub-issue'].value_counts().head(15)
for i, (si, cnt) in enumerate(sub_issues.items(), 1):
    print(f"   {i:2}. {str(si)[:65]}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

# ============================================================
# SECTION 3D: GEOGRAPHIC ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3D: GEOGRAPHIC ANALYSIS")
print("=" * 70)

print(f"\nTop 25 States by Complaint Volume:")
states = df['State'].value_counts().head(25)
for i, (state, cnt) in enumerate(states.items(), 1):
    print(f"   {i:2}. {state}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

print(f"\nTotal Unique States/Territories: {df['State'].nunique()}")

regions = {
    'Northeast': ['CT','ME','MA','NH','RI','VT','NJ','NY','PA'],
    'Southeast': ['DE','FL','GA','MD','NC','SC','VA','WV','AL','KY','MS','TN','AR','LA','OK','TX'],
    'Midwest': ['IL','IN','MI','OH','WI','IA','KS','MN','MO','NE','ND','SD'],
    'West': ['AZ','CO','ID','MT','NV','NM','UT','WY','AK','CA','HI','OR','WA']
}
print(f"\nRegional Complaint Distribution:")
for region, state_list in regions.items():
    count = df[df['State'].isin(state_list)].shape[0]
    print(f"   {region}: {count:,} ({count/len(df)*100:.1f}%)")

# ============================================================
# SECTION 3E: COMPANY ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3E: COMPANY ANALYSIS")
print("=" * 70)

print(f"\nTotal Unique Companies: {df['Company'].nunique():,}")
print(f"\nTop 25 Companies by Complaint Volume:")
companies = df['Company'].value_counts().head(25)
for i, (comp, cnt) in enumerate(companies.items(), 1):
    print(f"   {i:2}. {str(comp)[:55]}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

# ============================================================
# SECTION 3F: SUBMISSION CHANNEL ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3F: SUBMISSION CHANNEL ANALYSIS")
print("=" * 70)

print(f"\nComplaints by Submission Channel:")
channels = df['Submitted via'].value_counts()
for ch, cnt in channels.items():
    print(f"   {ch}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

# ============================================================
# SECTION 4: SERVICE QUALITY ANALYSIS
# ============================================================
print("\n" + "=" * 70)
print("SECTION 4: SERVICE QUALITY ANALYSIS")
print("=" * 70)

print(f"\n1. Timely Response Rate:")
timely = df['Timely response?'].value_counts()
for resp, cnt in timely.items():
    print(f"   {resp}: {cnt:,} ({cnt/len(df)*100:.1f}%)")
timely_rate = (df['Timely response?'] == 'Yes').sum() / df['Timely response?'].notna().sum() * 100
print(f"   OVERALL TIMELY RESPONSE RATE: {timely_rate:.2f}%")

print(f"\n2. Consumer Dispute Rate:")
disputed = df['Consumer disputed?'].value_counts()
for d, cnt in disputed.items():
    print(f"   {d}: {cnt:,}")
dispute_rate = (df['Consumer disputed?'] == 'Yes').sum() / df['Consumer disputed?'].notna().sum() * 100
print(f"   OVERALL DISPUTE RATE: {dispute_rate:.2f}%")

print(f"\n3. Company Response Distribution:")
resp_dist = df['Company response to consumer'].value_counts()
for r, cnt in resp_dist.items():
    print(f"   {r}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

print(f"\n4. Company-wise Performance (Top 20 by volume):")
top20_companies = df['Company'].value_counts().head(20).index
comp_perf = df[df['Company'].isin(top20_companies)].groupby('Company', observed=True).agg(
    total=('Complaint ID', 'count'),
    timely_yes=('Timely response?', lambda x: (x == 'Yes').sum()),
    disputes=('Consumer disputed?', lambda x: (x == 'Yes').sum()),
    monetary=('Company response to consumer', lambda x: (x == 'Closed with monetary relief').sum()),
).reset_index()
comp_perf['timely_rate'] = (comp_perf['timely_yes'] / comp_perf['total'] * 100).round(2)
comp_perf['dispute_rate'] = (comp_perf['disputes'] / comp_perf['total'] * 100).round(2)
comp_perf['monetary_rate'] = (comp_perf['monetary'] / comp_perf['total'] * 100).round(2)
comp_perf_sorted = comp_perf.sort_values('total', ascending=False)
print(f"\n   {'Company':<45} {'Volume':>8} {'Timely%':>8} {'Dispute%':>9} {'Monetary%':>10}")
print(f"   {'-'*45} {'-'*8} {'-'*8} {'-'*9} {'-'*10}")
for _, row in comp_perf_sorted.iterrows():
    print(f"   {str(row['Company'])[:44]:<45} {int(row['total']):>8,} {row['timely_rate']:>7.1f}% {row['dispute_rate']:>8.1f}% {row['monetary_rate']:>9.1f}%")

print(f"\n5. Resolution Effectiveness:")
resolution = df['Company response to consumer'].value_counts()
for resp_type, cnt in resolution.items():
    print(f"   {resp_type}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

best5 = comp_perf.nlargest(5, 'timely_rate')
print(f"\nBest Performing Companies (Timely Response):")
for _, row in best5.iterrows():
    print(f"   {str(row['Company'])[:50]}: Timely={row['timely_rate']}%, Dispute={row['dispute_rate']}%")

worst5 = comp_perf.nsmallest(5, 'timely_rate')
print(f"\nWorst Performing Companies (Timely Response):")
for _, row in worst5.iterrows():
    print(f"   {str(row['Company'])[:50]}: Timely={row['timely_rate']}%, Dispute={row['dispute_rate']}%")

# ============================================================
# SECTION 5: CUSTOMER PAIN POINTS (NLP)
# ============================================================
print("\n" + "=" * 70)
print("SECTION 5 & 6: NLP & PAIN POINT ANALYSIS")
print("=" * 70)

narratives = df['Consumer complaint narrative'].dropna()
print(f"\nRecords with narratives: {len(narratives):,} ({len(narratives)/len(df)*100:.1f}% of total)")

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'xxxx+', ' ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

print("Cleaning and tokenizing...")
stop_words = set([
    'the','a','an','and','or','but','in','on','at','to','for','of','with',
    'by','is','was','are','were','be','been','being','have','has','had',
    'do','does','did','will','would','could','should','may','might','shall',
    'can','this','that','these','those','i','me','my','we','our','you',
    'your','they','their','it','its','he','she','him','her','not','no',
    'from','as','into','about','which','when','what','who','how','if','then',
    'so','than','more','also','any','all','one','out','up','there','after',
    'before','just','said','per','am','us','don','didn','hasn','isn','wasn',
    'each','some','other','such','over','under','same','only','again',
    'further','very','even','still','back','since','through','during','within',
    'between','both','few','while','without','sent','get','got','two','three',
    'four','five','told','called','know','make','made','states','state',
    'company','consumer','complaint','please','because','however','never',
    'now','new','like','well','many','see','go','put','set','let','yes',
    'date','contact','file','filed','provide','provided','take','received',
    'letter','time','days','months','years','day','month','year','number','name'
])

word_freq = Counter()
batch_size = 50_000
narr_list = narratives.tolist()
for i in range(0, len(narr_list), batch_size):
    batch = narr_list[i:i+batch_size]
    for text in batch:
        cleaned = clean_text(text)
        words = [w for w in cleaned.split() if len(w) > 3 and w not in stop_words]
        word_freq.update(words)
    if (i + batch_size) % 500_000 == 0:
        print(f"  Processed {min(i+batch_size, len(narr_list)):,} narratives...")

print(f"\nTOP 40 KEYWORDS (from {len(narratives):,} narratives):")
print(f"{'Rank':<5} {'Keyword':<30} {'Frequency':>12}")
print("-" * 50)
for i, (word, freq) in enumerate(word_freq.most_common(40), 1):
    print(f"{i:<5} {word:<30} {freq:>12,}")

# Pain Point Categories
pain_point_keywords = {
    'Fraud & Identity Theft': ['fraud', 'identity', 'theft', 'stolen', 'unauthorized', 'scam', 'fraudulent'],
    'Credit Reporting Errors': ['credit', 'report', 'bureau', 'inaccurate', 'incorrect', 'dispute', 'fcra', 'equifax', 'transunion', 'experian'],
    'Debt Collection Harassment': ['collection', 'collector', 'debt', 'harassment', 'harassing', 'threatening', 'fdcpa', 'validate', 'cease'],
    'Loan & Mortgage Issues': ['loan', 'mortgage', 'foreclosure', 'modification', 'forbearance', 'servicer', 'refinance'],
    'Billing & Fee Disputes': ['billing', 'fees', 'charge', 'overdraft', 'interest', 'penalty', 'statement'],
    'Account Management': ['account', 'closed', 'frozen', 'blocked', 'access', 'restriction', 'opening'],
    'Customer Service Failure': ['response', 'resolution', 'ignored', 'resolve', 'service', 'supervisor', 'callback', 'hold'],
    'Data Privacy Concerns': ['privacy', 'personal', 'consent', 'sharing', 'disclosed', 'data'],
    'Student Loan Issues': ['student', 'repayment', 'deferment', 'forgiveness', 'navient', 'sallie'],
    'Credit Card Problems': ['credit card', 'chargeback', 'reward', 'merchant', 'refund', 'transaction']
}

print(f"\nPain Point Category Frequencies:")
print(f"{'Category':<35} {'Mentions':>10} {'% of Narr':>10}")
print("-" * 57)
cleaned_list = [clean_text(t) for t in narr_list]
for category, keywords in pain_point_keywords.items():
    pattern = re.compile('|'.join(keywords), re.IGNORECASE)
    count = sum(1 for t in cleaned_list if pattern.search(t))
    pct = count / len(narr_list) * 100
    print(f"{category:<35} {count:>10,} {pct:>9.1f}%")

themes = {
    'Theme 1 - Identity Theft & Fraud': ['fraud', 'identity', 'theft', 'stolen', 'unauthorized', 'scam'],
    'Theme 2 - Credit Report Disputes': ['dispute', 'inaccurate', 'incorrect', 'bureau', 'reporting', 'remove'],
    'Theme 3 - Debt Collection Practices': ['collection', 'collector', 'harass', 'validate', 'cease', 'desist'],
    'Theme 4 - Mortgage & Foreclosure': ['mortgage', 'foreclosure', 'modification', 'forbearance', 'escrow', 'servicer'],
    'Theme 5 - Account Freeze & Closure': ['closed', 'frozen', 'access', 'blocked', 'restriction', 'reopened'],
    'Theme 6 - Payment & Billing Errors': ['payment', 'billing', 'overdraft', 'penalty', 'interest', 'statement'],
    'Theme 7 - Privacy & Data Security': ['privacy', 'data', 'consent', 'disclosed', 'personal info', 'third party'],
    'Theme 8 - Student Loan Servicing': ['student', 'repayment', 'forgiveness', 'deferment', 'income driven'],
    'Theme 9 - Credit Card Disputes': ['credit card', 'chargeback', 'reward', 'merchant', 'refund', 'transaction'],
    'Theme 10 - FCRA & FDCPA Violations': ['fcra', 'fdcpa', 'violation', 'rights', 'section', 'statute']
}

print(f"\nTop 10 Complaint Themes:")
print(f"{'Theme':<42} {'Count':>8} {'% Narr':>8}")
print("-" * 62)
for theme, keywords in themes.items():
    pattern = re.compile('|'.join(keywords), re.IGNORECASE)
    count = sum(1 for t in cleaned_list if pattern.search(t))
    pct = count / len(narr_list) * 100
    print(f"{theme:<42} {count:>8,} {pct:>7.1f}%")

print("\n=== ALL SECTIONS COMPLETE ===")
