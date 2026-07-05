
import pandas as pd
import numpy as np
import re
import warnings
from collections import Counter
warnings.filterwarnings('ignore')

PATH = r'd:\data analysis project\complaints.csv\complaints.csv'

print("=" * 70)
print("SECTION 5 & 6: NLP & CUSTOMER PAIN POINT ANALYSIS")
print("=" * 70)

print("\nLoading dataset for NLP analysis...")
df = pd.read_csv(PATH, low_memory=False)
df.columns = df.columns.str.strip()

# Filter rows with narratives
narratives = df['Consumer complaint narrative'].dropna()
print(f"Records with narratives: {len(narratives):,} ({len(narratives)/len(df)*100:.1f}% of total)")

# ============================================================
# Text Cleaning & Keyword Extraction
# ============================================================
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'xxxx+', ' ', text)  # remove redacted info
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

print("\nCleaning narratives...")
cleaned = narratives.apply(clean_text)

# Expanded stopwords
stop_words = set([
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'is', 'was', 'are', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
    'should', 'may', 'might', 'shall', 'can', 'this', 'that', 'these',
    'those', 'i', 'me', 'my', 'we', 'our', 'you', 'your', 'they', 'their',
    'it', 'its', 'he', 'she', 'him', 'her', 'not', 'no', 'from', 'as',
    'into', 'about', 'which', 'when', 'what', 'who', 'how', 'if', 'then',
    'so', 'than', 'more', 'also', 'any', 'all', 'one', 'out', 'up', 'they',
    'there', 'their', 'been', 'after', 'before', 'just', 'said', 'per',
    'am', 'us', 've', 'll', 'don', 're', 'didn', 'hasn', 'isn', 'wasn',
    'has', 'have', 'each', 'some', 'other', 'such', 'over', 'under',
    'same', 'only', 'again', 'further', 'very', 'even', 'still', 'back',
    'since', 'through', 'during', 'within', 'between', 'both', 'few',
    'while', 'without', 'sent', 'get', 'got', 'two', 'three', 'four',
    'five', 'said', 'told', 'called', 'know', 'make', 'made', 'states',
    'state', 'company', 'consumer', 'complaint', 'please', 'because',
    'however', 'never', 'now', 'new', 'would', 'like', 'well', 'many',
    'see', 'go', 'put', 'set', 'let', 'yes', 'date', 'contact', 'file',
    'filed', 'provide', 'provided', 'take', 'received', 'letter', 'time',
    'days', 'months', 'years', 'day', 'month', 'year', 'number', 'name'
])

print("Tokenizing and counting keywords...")
word_freq = Counter()
# Process in batches
batch_size = 10000
for i in range(0, len(cleaned), batch_size):
    batch = cleaned.iloc[i:i+batch_size]
    for text in batch:
        words = text.split()
        words = [w for w in words if len(w) > 3 and w not in stop_words]
        word_freq.update(words)

print(f"\nTOP 40 KEYWORDS (from {len(narratives):,} narratives):")
print(f"{'Rank':<5} {'Keyword':<30} {'Frequency':>12}")
print("-" * 50)
for i, (word, freq) in enumerate(word_freq.most_common(40), 1):
    print(f"{i:<5} {word:<30} {freq:>12,}")

# ============================================================
# Pain Point Categorization
# ============================================================
print("\n" + "=" * 70)
print("PAIN POINT CATEGORIZATION")
print("=" * 70)

pain_point_keywords = {
    'Fraud & Identity Theft': ['fraud', 'identity', 'theft', 'stolen', 'unauthorized', 'scam', 'fraudulent', 'impersonation'],
    'Credit Reporting Errors': ['credit', 'report', 'reporting', 'bureau', 'inaccurate', 'incorrect', 'dispute', 'transunion', 'equifax', 'experian', 'fcra'],
    'Debt Collection Harassment': ['collection', 'collector', 'debt', 'harassment', 'harassing', 'threatening', 'phone calls', 'calls', 'fdcpa'],
    'Loan & Mortgage Issues': ['loan', 'mortgage', 'payment', 'modification', 'foreclosure', 'forbearance', 'refinance', 'lender'],
    'Billing & Fees': ['billing', 'fees', 'charge', 'charged', 'overdraft', 'interest', 'penalty', 'statement', 'balance'],
    'Account Management': ['account', 'closed', 'frozen', 'blocked', 'access', 'restriction', 'opening', 'closing'],
    'Customer Service Failure': ['response', 'resolution', 'ignored', 'resolve', 'service', 'representative', 'supervisor', 'callback'],
    'Data Privacy': ['privacy', 'information', 'data', 'personal', 'consent', 'sharing', 'disclosed'],
    'Student Loans': ['student', 'loan', 'servicer', 'repayment', 'deferment', 'forgiveness', 'navient', 'sallie'],
    'Credit Card Issues': ['credit card', 'card', 'statement', 'reward', 'chargeback', 'dispute', 'transaction']
}

print(f"\nPain Point Category Frequencies (from {len(narratives):,} narratives):")
print(f"{'Category':<35} {'Mentions':>10} {'% of Narr':>10}")
print("-" * 57)
pain_counts = {}
for category, keywords in pain_point_keywords.items():
    pattern = '|'.join(keywords)
    count = cleaned.str.contains(pattern, na=False).sum()
    pain_counts[category] = count
    pct = count / len(narratives) * 100
    print(f"{category:<35} {count:>10,} {pct:>9.1f}%")

# ============================================================
# SECTION 6: TOPIC MODELING (LDA-lite via keyword clusters)
# ============================================================
print("\n" + "=" * 70)
print("SECTION 6: COMPLAINT THEMES / TOPIC MODELING")
print("=" * 70)

themes = {
    'Theme 1 - Identity Theft & Fraud': ['fraud', 'identity', 'theft', 'stolen', 'unauthorized', 'scam'],
    'Theme 2 - Credit Report Disputes': ['dispute', 'inaccurate', 'incorrect', 'remove', 'bureau', 'reporting'],
    'Theme 3 - Debt Collection Practices': ['collection', 'collector', 'harass', 'validate', 'cease', 'desist'],
    'Theme 4 - Mortgage & Foreclosure': ['mortgage', 'foreclosure', 'modification', 'forbearance', 'escrow', 'servicer'],
    'Theme 5 - Account Access & Closure': ['closed', 'frozen', 'access', 'blocked', 'restriction', 'reopened'],
    'Theme 6 - Payment & Billing Errors': ['payment', 'billing', 'overdraft', 'penalty', 'interest', 'statement'],
    'Theme 7 - Privacy & Data Concerns': ['privacy', 'data', 'consent', 'disclosed', 'third party', 'personal info'],
    'Theme 8 - Student Loan Servicing': ['student', 'servicer', 'repayment', 'forgiveness', 'deferment', 'income driven'],
    'Theme 9 - Credit Card Disputes': ['credit card', 'chargeback', 'reward', 'merchant', 'refund', 'transaction'],
    'Theme 10 - FCRA & FDCPA Violations': ['fcra', 'fdcpa', 'violation', 'rights', 'law', 'section', 'statute']
}

print(f"\nTop 10 Complaint Themes:")
print(f"{'Theme':<42} {'Count':>8} {'% Narr':>8}")
print("-" * 60)
for theme, keywords in themes.items():
    pattern = '|'.join(keywords)
    count = cleaned.str.contains(pattern, na=False).sum()
    pct = count / len(narratives) * 100
    print(f"{theme:<42} {count:>8,} {pct:>7.1f}%")

print("\n--- Sections 5 & 6 Complete ---")
