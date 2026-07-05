
import pandas as pd
import numpy as np
import re
import warnings
from collections import Counter
warnings.filterwarnings('ignore')

PATH = r'd:\data analysis project\complaints.csv\complaints.csv'
CHUNKSIZE = 150_000

print("=" * 70)
print("PHASE 2: COMPANY, CHANNEL, SERVICE QUALITY + NLP ANALYSIS")
print("=" * 70)

COLS = ['Product', 'Issue', 'Company', 'State', 'Submitted via',
        'Company response to consumer', 'Timely response?',
        'Consumer disputed?', 'Consumer complaint narrative',
        'Date received', 'Complaint ID']

DTYPES = {
    'Product': 'category', 'Issue': 'category', 'Company': 'category',
    'State': 'category', 'Submitted via': 'category',
    'Company response to consumer': 'category',
    'Timely response?': 'category', 'Consumer disputed?': 'category',
    'Consumer consent provided?': 'category',
}

print("Loading data in chunks...")
chunks = []
total = 0
for i, chunk in enumerate(pd.read_csv(PATH, usecols=COLS, dtype=DTYPES,
                                       chunksize=CHUNKSIZE, low_memory=True)):
    chunk['Date received'] = pd.to_datetime(chunk['Date received'], errors='coerce')
    chunks.append(chunk)
    total += len(chunk)
    if (i+1) % 5 == 0:
        print(f"  {total:,} rows loaded...")

df = pd.concat(chunks, ignore_index=True)
del chunks
import gc; gc.collect()
print(f"Loaded: {len(df):,} rows")
df['Year'] = df['Date received'].dt.year.astype('Int16')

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
# SECTION 3F: SUBMISSION CHANNEL
# ============================================================
print("\n" + "=" * 70)
print("SECTION 3F: SUBMISSION CHANNEL ANALYSIS")
print("=" * 70)

print(f"\nComplaints by Submission Channel:")
channels = df['Submitted via'].value_counts()
for ch, cnt in channels.items():
    print(f"   {ch}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

# ============================================================
# SECTION 4: SERVICE QUALITY ANALYSIS — fast vectorized approach
# ============================================================
print("\n" + "=" * 70)
print("SECTION 4: SERVICE QUALITY ANALYSIS")
print("=" * 70)

total = len(df)
timely_yes = (df['Timely response?'] == 'Yes').sum()
timely_no  = (df['Timely response?'] == 'No').sum()
timely_rate = timely_yes / df['Timely response?'].notna().sum() * 100
print(f"\n1. Timely Response:")
print(f"   Yes: {timely_yes:,} | No: {timely_no:,}")
print(f"   OVERALL TIMELY RESPONSE RATE: {timely_rate:.2f}%")

disp_yes  = (df['Consumer disputed?'] == 'Yes').sum()
disp_no   = (df['Consumer disputed?'] == 'No').sum()
disp_denom = df['Consumer disputed?'].notna().sum()
dispute_rate = disp_yes / disp_denom * 100 if disp_denom else 0
print(f"\n2. Consumer Dispute Rate:")
print(f"   Yes: {disp_yes:,} | No: {disp_no:,}")
print(f"   OVERALL DISPUTE RATE: {dispute_rate:.2f}%")

print(f"\n3. Company Response Distribution:")
resp_dist = df['Company response to consumer'].value_counts()
for r, cnt in resp_dist.items():
    print(f"   {r}: {cnt:,} ({cnt/total*100:.1f}%)")

# Fast company perf using boolean masks + groupby sum
print(f"\n4. Company-wise Performance (Top 20 by volume):")
df['_timely'] = (df['Timely response?'] == 'Yes').astype('int8')
df['_disputed'] = (df['Consumer disputed?'] == 'Yes').astype('int8')
df['_monetary'] = (df['Company response to consumer'] == 'Closed with monetary relief').astype('int8')

top20 = df['Company'].value_counts().head(20).index
df20 = df[df['Company'].isin(top20)]
comp_perf = df20.groupby('Company', observed=True)[['_timely','_disputed','_monetary']].agg(['sum','count'])
comp_perf.columns = ['timely_sum','timely_cnt','disp_sum','disp_cnt','mon_sum','mon_cnt']
comp_perf['volume'] = df20.groupby('Company', observed=True).size()
comp_perf['timely_rate'] = (comp_perf['timely_sum'] / comp_perf['volume'] * 100).round(1)
comp_perf['dispute_rate'] = (comp_perf['disp_sum'] / comp_perf['volume'] * 100).round(1)
comp_perf['monetary_rate'] = (comp_perf['mon_sum'] / comp_perf['volume'] * 100).round(1)
comp_perf = comp_perf.sort_values('volume', ascending=False)

print(f"\n   {'Company':<45} {'Volume':>8} {'Timely%':>8} {'Dispute%':>9} {'Monetary%':>10}")
print(f"   {'-'*45} {'-'*8} {'-'*8} {'-'*9} {'-'*10}")
for comp, row in comp_perf.iterrows():
    print(f"   {str(comp)[:44]:<45} {int(row['volume']):>8,} {row['timely_rate']:>7.1f}% {row['dispute_rate']:>8.1f}% {row['monetary_rate']:>9.1f}%")

best5 = comp_perf.nlargest(5, 'timely_rate')
print(f"\n5. Best Performing Companies (Highest Timely Response):")
for comp, row in best5.iterrows():
    print(f"   ✅ {str(comp)[:50]}: Timely={row['timely_rate']}%, Dispute={row['dispute_rate']}%")

worst5 = comp_perf.nsmallest(5, 'timely_rate')
print(f"\n   Worst Performing Companies (Lowest Timely Response):")
for comp, row in worst5.iterrows():
    print(f"   ❌ {str(comp)[:50]}: Timely={row['timely_rate']}%, Dispute={row['dispute_rate']}%")

# ============================================================
# SECTIONS 5 & 6: NLP
# ============================================================
print("\n" + "=" * 70)
print("SECTIONS 5 & 6: NLP ANALYSIS")
print("=" * 70)

narratives = df['Consumer complaint narrative'].dropna()
print(f"\nRecords with narratives: {len(narratives):,} ({len(narratives)/len(df)*100:.1f}%)")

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

print("Building keyword frequency table...")
word_freq = Counter()
narr_list = narratives.tolist()
BATCH = 50_000
for i in range(0, len(narr_list), BATCH):
    batch = narr_list[i:i+BATCH]
    for text in batch:
        t = str(text).lower()
        t = re.sub(r'xxxx+', ' ', t)
        t = re.sub(r'[^a-z\s]', ' ', t)
        words = [w for w in t.split() if len(w) > 3 and w not in stop_words]
        word_freq.update(words)
    print(f"  Processed {min(i+BATCH, len(narr_list)):,} / {len(narr_list):,} narratives...")

print(f"\nTOP 40 KEYWORDS:")
print(f"{'Rank':<5} {'Keyword':<30} {'Frequency':>12}")
print("-" * 50)
for i, (word, freq) in enumerate(word_freq.most_common(40), 1):
    print(f"{i:<5} {word:<30} {freq:>12,}")

# Pain points — vectorized with str.contains on sample
print(f"\nPAIN POINT CATEGORIES:")
pain_patterns = {
    'Fraud & Identity Theft':      r'fraud|identity|theft|stolen|unauthorized|scam|fraudulent',
    'Credit Reporting Errors':     r'credit report|bureau|inaccurate|incorrect|fcra|equifax|transunion|experian',
    'Debt Collection Harassment':  r'collection|collector|harass|validate debt|cease|fdcpa',
    'Loan & Mortgage Issues':      r'loan|mortgage|foreclosure|modification|forbearance|servicer',
    'Billing & Fee Disputes':      r'billing|overdraft|interest|penalty|fees|statement',
    'Account Management Issues':   r'account closed|account frozen|blocked|access denied|restriction',
    'Customer Service Failure':    r'ignored|no response|unresolved|supervisor|callback|hold',
    'Data Privacy Concerns':       r'privacy|data breach|consent|disclosed|third party|personal info',
    'Student Loan Issues':         r'student loan|repayment|deferment|forgiveness|navient|income driven',
    'Credit Card Problems':        r'credit card|chargeback|reward|refund|dispute transaction',
}

narr_series = pd.Series(narr_list).str.lower().fillna('')
print(f"\n{'Category':<35} {'Count':>10} {'% Narratives':>13}")
print("-" * 60)
for cat, pattern in pain_patterns.items():
    cnt = narr_series.str.contains(pattern, regex=True, na=False).sum()
    pct = cnt / len(narr_list) * 100
    print(f"{cat:<35} {cnt:>10,} {pct:>12.1f}%")

print(f"\nTOP 10 COMPLAINT THEMES:")
themes = {
    'Identity Theft & Fraud':       r'fraud|identity theft|stolen|scam|unauthorized',
    'Credit Report Disputes':       r'dispute|inaccurate|incorrect|remove|bureau',
    'Debt Collection Practices':    r'collection|collector|harass|validate|cease|desist',
    'Mortgage & Foreclosure':       r'mortgage|foreclosure|modification|forbearance|escrow',
    'Account Freeze & Closure':     r'account closed|frozen|blocked|access|restriction',
    'Payment & Billing Errors':     r'payment|billing|overdraft|penalty|interest|statement',
    'Privacy & Data Security':      r'privacy|data|consent|disclosed|personal info',
    'Student Loan Servicing':       r'student loan|repayment|forgiveness|deferment',
    'Credit Card Disputes':         r'credit card|chargeback|reward|merchant|refund',
    'FCRA & FDCPA Violations':      r'fcra|fdcpa|violation|rights|section|statute',
}

print(f"\n{'Theme':<35} {'Count':>10} {'% Narratives':>13}")
print("-" * 60)
for theme, pattern in themes.items():
    cnt = narr_series.str.contains(pattern, regex=True, na=False).sum()
    pct = cnt / len(narr_list) * 100
    print(f"{theme:<35} {cnt:>10,} {pct:>12.1f}%")

print("\n=== ALL SECTIONS COMPLETE ===")
