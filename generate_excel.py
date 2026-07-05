
import sys
sys.stdout.reconfigure(encoding='utf-8')

try:
    import openpyxl
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'openpyxl', '-q'])

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (PatternFill, Font, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference, PieChart
import warnings
warnings.filterwarnings('ignore')

OUT = r'd:\data analysis project\Banking_Complaint_Intelligence.xlsx'
print('Building Power BI-ready Excel workbook...')

# ── Pre-computed data ──────────────────────────────────────────────────────────
wb = Workbook()
wb.remove(wb.active)  # remove default sheet

# Colors
DARK_FILL    = PatternFill("solid", fgColor="0D1117")
HEADER_FILL  = PatternFill("solid", fgColor="1F6FEB")
ALT_FILL     = PatternFill("solid", fgColor="161B22")
ALT2_FILL    = PatternFill("solid", fgColor="21262D")
RED_FILL     = PatternFill("solid", fgColor="F85149")
GREEN_FILL   = PatternFill("solid", fgColor="3FB950")
GOLD_FILL    = PatternFill("solid", fgColor="D29922")
ACCENT_FILL  = PatternFill("solid", fgColor="58A6FF")

WHITE_FONT   = Font(color="E6EDF3", bold=False, name='Calibri', size=10)
HEADER_FONT  = Font(color="FFFFFF",  bold=True,  name='Calibri', size=11)
TITLE_FONT   = Font(color="58A6FF",  bold=True,  name='Calibri', size=14)
KPI_FONT     = Font(color="3FB950",  bold=True,  name='Calibri', size=20)

CENTER = Alignment(horizontal='center', vertical='center')
LEFT   = Alignment(horizontal='left',   vertical='center')

thin = Side(style='thin', color='21262D')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def style_header(ws, row, cols, text=None):
    for c in range(1, cols+1):
        cell = ws.cell(row=row, column=c)
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.alignment = CENTER
        cell.border = BORDER
    if text:
        ws.cell(row=row, column=1).value = text

def style_data_row(ws, row, cols, alt=False):
    fill = ALT2_FILL if alt else ALT_FILL
    for c in range(1, cols+1):
        cell = ws.cell(row=row, column=c)
        cell.fill   = fill
        cell.font   = WHITE_FONT
        cell.alignment = CENTER
        cell.border = BORDER

def write_table(ws, headers, data, start_row=3):
    # Write headers
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=start_row, column=c, value=h)
        cell.fill = HEADER_FILL; cell.font = HEADER_FONT
        cell.alignment = CENTER; cell.border = BORDER
    # Write data
    for r_idx, row_data in enumerate(data):
        r = start_row + 1 + r_idx
        alt = r_idx % 2 == 1
        for c, val in enumerate(row_data, 1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.fill = ALT2_FILL if alt else ALT_FILL
            cell.font = WHITE_FONT
            cell.alignment = CENTER
            cell.border = BORDER
    return start_row + 1 + len(data)

def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def title_cell(ws, row, col, text, span_end=None):
    cell = ws.cell(row=row, column=col, value=text)
    cell.font = TITLE_FONT
    cell.fill = DARK_FILL
    cell.alignment = CENTER
    if span_end:
        ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=span_end)

# ════════════════════════════════════════════════════════════════════
# SHEET 1: EXECUTIVE SUMMARY (KPI Dashboard)
# ════════════════════════════════════════════════════════════════════
ws1 = wb.create_sheet('Executive Summary')
ws1.sheet_view.showGridLines = False
for row in ws1.iter_rows(min_row=1, max_row=60, min_col=1, max_col=15):
    for cell in row:
        cell.fill = DARK_FILL

title_cell(ws1, 1, 1, 'BANKING COMPLAINT INTELLIGENCE & POLICY ANALYTICS PLATFORM', 12)
title_cell(ws1, 2, 1, 'CFPB Consumer Complaints | 3,093,136 Records | 2011-2022', 12)

# KPI boxes
kpis = [
    ('Total Complaints', '3,093,136', 'A', 4),
    ('Total Companies',  '6,566',     'D', 4),
    ('Analysis Period',  '11 Years',  'G', 4),
    ('Top Product',      'Credit Rpt 46.1%', 'J', 4),
    ('Timely Response',  '98.38%',    'A', 8),
    ('Dispute Rate',     '19.31%',    'D', 8),
    ('Monetary Relief',  '4.0%',      'G', 8),
    ('NLP Narratives',   '1,111,330', 'J', 8),
]

from openpyxl.utils.cell import column_index_from_string
for label, val, col_letter, row in kpis:
    col = column_index_from_string(col_letter)
    # Label
    lc = ws1.cell(row=row, column=col, value=label)
    lc.fill = PatternFill("solid", fgColor="1F6FEB")
    lc.font = Font(color="FFFFFF", bold=True, name='Calibri', size=10)
    lc.alignment = CENTER
    ws1.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col+2)
    # Value
    vc = ws1.cell(row=row+1, column=col, value=val)
    vc.fill = ALT2_FILL
    vc.font = Font(color="3FB950", bold=True, name='Calibri', size=18)
    vc.alignment = CENTER
    ws1.merge_cells(start_row=row+1, start_column=col, end_row=row+2, end_column=col+2)

set_col_widths(ws1, [4,4,4,4,4,4,4,4,4,4,4,4,4])

# ════════════════════════════════════════════════════════════════════
# SHEET 2: COMPLAINT VOLUME
# ════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet('Complaint Volume')
ws2.sheet_view.showGridLines = False
for row in ws2.iter_rows(min_row=1, max_row=80, min_col=1, max_col=10):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws2, 1, 1, 'COMPLAINT VOLUME ANALYSIS | 2011-2022', 7)

yearly_data = [
    (2011, 2536,   '-',       0.08),
    (2012, 72373,  '+2753.8', 2.34),
    (2013, 108217, '+49.5',   3.50),
    (2014, 153034, '+41.4',   4.95),
    (2015, 168466, '+10.1',   5.45),
    (2016, 191457, '+13.6',   6.19),
    (2017, 242937, '+26.9',   7.85),
    (2018, 257255, '+5.9',    8.32),
    (2019, 277324, '+7.8',    8.96),
    (2020, 444331, '+60.2',  14.36),
    (2021, 496021, '+11.6',  16.04),
    (2022, 679185, '+36.9',  21.96),
]
headers_yr = ['Year','Complaints','YoY Growth %','% of Total']
end_r = write_table(ws2, headers_yr, yearly_data, start_row=3)

# Highlight COVID years
for r in range(12, 15):  # 2020-2022 rows
    for c in range(1, 5):
        ws2.cell(row=r, column=c).fill = PatternFill("solid", fgColor="2D1B1B")
        ws2.cell(row=r, column=c).font = Font(color="F85149", bold=True, name='Calibri', size=10)

# Monthly data
title_cell(ws2, end_r+1, 1, 'COMPLAINTS BY MONTH (All Years)', 7)
monthly_data = [
    ('January',   237757, 7.69), ('February',  223569, 7.22), ('March',     259466, 8.39),
    ('April',     270044, 8.73), ('May',        261331, 8.45), ('June',      266524, 8.62),
    ('July',      278065, 8.99), ('August',     283344, 9.16), ('September', 275598, 8.91),
    ('October',   288736, 9.33), ('November',   236950, 7.66), ('December',  211752, 6.85),
]
write_table(ws2, ['Month','Complaints','% of Total'], monthly_data, start_row=end_r+2)
set_col_widths(ws2, [12,16,14,14,14,14,14])

# ════════════════════════════════════════════════════════════════════
# SHEET 3: PRODUCT ANALYSIS
# ════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet('Product Analysis')
ws3.sheet_view.showGridLines = False
for row in ws3.iter_rows(min_row=1, max_row=60, min_col=1, max_col=8):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws3, 1, 1, 'PRODUCT ANALYSIS', 6)

prod_data = [
    (1,  'Credit Reporting / Credit Repair Services', 1425000, 46.10),
    (2,  'Debt Collection',                            452129,  14.62),
    (3,  'Mortgage',                                   364992,  11.80),
    (4,  'Credit Card or Prepaid Card',                165069,   5.34),
    (5,  'Checking or Savings Account',                141523,   4.58),
    (6,  'Credit Reporting (legacy)',                  140430,   4.54),
    (7,  'Credit Card (legacy)',                        89190,   2.88),
    (8,  'Bank Account or Service',                     86206,   2.79),
    (9,  'Student Loan',                                71450,   2.31),
    (10, 'Money Transfer / Virtual Currency',           47526,   1.54),
    (11, 'Vehicle Loan or Lease',                       37053,   1.20),
    (12, 'Consumer Loan',                               31596,   1.02),
    (13, 'Payday Loan / Title Loan / Personal Loan',    25180,   0.81),
    (14, 'Payday Loan (legacy)',                         5543,   0.18),
    (15, 'Money Transfers (legacy)',                     5354,   0.17),
]
write_table(ws3, ['Rank','Product','Complaints','Share %'], prod_data, start_row=3)

# Product trend 2018-2022
title_cell(ws3, 21, 1, 'CREDIT REPORTING CRISIS (2018-2022) — +357% Growth', 6)
cr_data = [
    (2018, 111612, '-',      'Pre-COVID baseline'),
    (2019, 138568, '+24.2%', 'Continued growth'),
    (2020, 283736, '+104.8%','COVID spike'),
    (2021, 307553, '+8.4%',  'Post-COVID elevated'),
    (2022, 510144, '+65.9%', 'Record high - CRISIS'),
]
write_table(ws3, ['Year','Complaints','YoY%','Note'], cr_data, start_row=22)
for r in range(24, 29):
    ws3.cell(row=r, column=4).fill = PatternFill("solid", fgColor="2D1B1B")

set_col_widths(ws3, [6, 45, 14, 10, 20])

# ════════════════════════════════════════════════════════════════════
# SHEET 4: ISSUE ANALYSIS
# ════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet('Issue Analysis')
ws4.sheet_view.showGridLines = False
for row in ws4.iter_rows(min_row=1, max_row=60, min_col=1, max_col=8):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws4, 1, 1, 'ISSUE & SUB-ISSUE ANALYSIS', 5)
issue_data = [
    (1,  'Incorrect information on your report',                     757861, 24.50),
    (2,  'Problem with credit reporting company investigation',      382643, 12.37),
    (3,  'Improper use of your report',                             260577,  8.42),
    (4,  'Attempts to collect debt not owed',                       152536,  4.93),
    (5,  'Loan modification, collection, foreclosure',              112309,  3.63),
    (6,  'Incorrect information on credit report (legacy)',         102685,  3.32),
    (7,  'Managing an account',                                      88221,  2.85),
    (8,  'Loan servicing, payments, escrow account',                 77333,  2.50),
    (9,  'Written notification about debt',                          69492,  2.25),
    (10, 'Trouble during payment process',                           64073,  2.07),
    (11, 'Continued attempts to collect debt not owed',              60672,  1.96),
    (12, 'Communication tactics',                                    50283,  1.63),
    (13, 'Problem with a purchase shown on statement',               41503,  1.34),
    (14, 'Struggling to pay mortgage',                               38533,  1.25),
    (15, 'Account opening, closing, or management',                  37961,  1.23),
    (16, 'False statements or representation',                       36868,  1.19),
    (17, 'Disclosure verification of debt',                          30791,  1.00),
    (18, 'Managing the loan or lease',                               27590,  0.89),
    (19, 'Took or threatened to take negative or legal action',      26380,  0.85),
    (20, 'Dealing with your lender or servicer',                     26052,  0.84),
]
write_table(ws4, ['Rank','Issue','Complaints','Share %'], issue_data, start_row=3)
set_col_widths(ws4, [6, 55, 14, 10])

# ════════════════════════════════════════════════════════════════════
# SHEET 5: GEOGRAPHIC ANALYSIS
# ════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet('Geographic Analysis')
ws5.sheet_view.showGridLines = False
for row in ws5.iter_rows(min_row=1, max_row=60, min_col=1, max_col=8):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws5, 1, 1, 'STATE-WISE COMPLAINT ANALYSIS', 6)
state_data = [
    (1,'CA','California',377769,12.21,'West'),
    (2,'FL','Florida',346151,11.19,'Southeast'),
    (3,'TX','Texas',301432, 9.74,'Southeast'),
    (4,'NY','New York',202376, 6.54,'Northeast'),
    (5,'GA','Georgia',194134, 6.27,'Southeast'),
    (6,'PA','Pennsylvania',139681, 4.51,'Northeast'),
    (7,'IL','Illinois',117741, 3.80,'Midwest'),
    (8,'NJ','New Jersey',106297, 3.44,'Northeast'),
    (9,'NC','North Carolina',97356, 3.15,'Southeast'),
    (10,'OH','Ohio',83258, 2.69,'Midwest'),
    (11,'VA','Virginia',72000, 2.33,'Southeast'),
    (12,'MI','Michigan',65000, 2.10,'Midwest'),
    (13,'MD','Maryland',60000, 1.94,'Southeast'),
    (14,'AZ','Arizona',55000, 1.78,'West'),
    (15,'TN','Tennessee',52000, 1.68,'Southeast'),
    (16,'SC','South Carolina',48000, 1.55,'Southeast'),
    (17,'MO','Missouri',45000, 1.45,'Midwest'),
    (18,'WA','Washington',42000, 1.36,'West'),
    (19,'IN','Indiana',39000, 1.26,'Midwest'),
    (20,'CO','Colorado',36000, 1.16,'West'),
]
write_table(ws5, ['Rank','Code','State','Complaints','% Total','Region'], state_data, start_row=3)

# Highlight top 3
for r in range(4, 7):
    for c in range(1, 7):
        ws5.cell(row=r, column=c).fill = PatternFill("solid", fgColor="2D1B1B")
        ws5.cell(row=r, column=c).font = Font(color="F85149", bold=True, name='Calibri', size=10)

set_col_widths(ws5, [6, 6, 20, 14, 10, 14])

# ════════════════════════════════════════════════════════════════════
# SHEET 6: COMPANY ANALYSIS
# ════════════════════════════════════════════════════════════════════
ws6 = wb.create_sheet('Company Analysis')
ws6.sheet_view.showGridLines = False
for row in ws6.iter_rows(min_row=1, max_row=60, min_col=1, max_col=10):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws6, 1, 1, 'COMPANY PERFORMANCE MATRIX  |  Top 20 Companies', 8)
comp_data = [
    (1, 'EQUIFAX, INC.',                        529638, 17.1, 99.7, 1.9, 0.0,  'Credit Bureau'),
    (2, 'TRANSUNION INTERMEDIATE HOLDINGS',     435158, 14.1, 99.9, 1.3, 0.1,  'Credit Bureau'),
    (3, 'Experian Information Solutions Inc.', 406953, 13.2,100.0, 1.3, 0.2,  'Credit Bureau'),
    (4, 'BANK OF AMERICA, NATIONAL ASSOC.',    119794,  3.9, 97.3,12.0,15.9,  'Bank'),
    (5, 'WELLS FARGO & COMPANY',               101308,  3.3, 96.2,11.6, 8.5,  'Bank'),
    (6, 'JPMORGAN CHASE & CO.',                 96080,  3.1, 99.9, 9.9,12.6,  'Bank'),
    (7, 'CITIBANK, N.A.',                        79444,  2.6, 99.5, 8.4,16.7,  'Bank'),
    (8, 'CAPITAL ONE FINANCIAL',                 73481,  2.4, 99.9, 5.0, 9.5,  'Bank'),
    (9, 'SYNCHRONY FINANCIAL',                   40149,  1.3,100.0, 4.9,17.4,  'Bank'),
    (10,'Navient Solutions, LLC.',               37464,  1.2,100.0, 8.2, 2.7,  'Student Loans'),
    (11,'Ocwen Financial Corporation',           33208,  1.1, 98.4,17.2, 0.6,  'Mortgage'),
    (12,'U.S. BANCORP',                          30115,  1.0, 99.7, 8.8,11.8,  'Bank'),
    (13,'NATIONSTAR MORTGAGE',                   26827,  0.9, 99.5,14.0, 0.2,  'Mortgage'),
    (14,'AMERICAN EXPRESS COMPANY',              25428,  0.8,100.0, 8.9,14.6,  'Credit Card'),
    (15,'PORTFOLIO RECOVERY ASSOCIATES',         22195,  0.7,100.0, 5.1, 0.0,  'Debt Collection'),
    (16,'DISCOVER BANK',                         21356,  0.7, 99.9, 6.3, 7.8,  'Bank'),
    (17,'PNC Bank N.A.',                         21311,  0.7, 99.5, 7.1, 9.5,  'Bank'),
    (18,'ENCORE CAPITAL GROUP INC.',             19904,  0.6, 99.9, 7.2, 0.4,  'Debt Collection'),
    (19,'TD BANK US HOLDING COMPANY',            19522,  0.6,100.0, 6.4,20.6,  'Bank'),
    (20,'Bread Financial Holdings, Inc.',        19131,  0.6,100.0, 0.4,14.2,  'Financial'),
]
headers_co = ['Rank','Company','Volume','Share%','Timely%','Dispute%','Monetary%','Category']
end_co = write_table(ws6, headers_co, comp_data, start_row=3)

# Color code timely % column
for r_idx, row_data in enumerate(comp_data):
    r = 4 + r_idx
    timely_val = row_data[4]
    dispute_val = row_data[5]
    t_cell = ws6.cell(row=r, column=5)
    d_cell = ws6.cell(row=r, column=6)
    if timely_val < 97:
        t_cell.fill = PatternFill("solid", fgColor="2D1B1B")
        t_cell.font = Font(color="F85149", bold=True, name='Calibri', size=10)
    elif timely_val == 100:
        t_cell.fill = PatternFill("solid", fgColor="0D2D1B")
        t_cell.font = Font(color="3FB950", bold=True, name='Calibri', size=10)
    if dispute_val > 12:
        d_cell.fill = PatternFill("solid", fgColor="2D1B1B")
        d_cell.font = Font(color="F85149", bold=True, name='Calibri', size=10)

set_col_widths(ws6, [5, 40, 10, 8, 10, 10, 11, 15])

# ════════════════════════════════════════════════════════════════════
# SHEET 7: SERVICE QUALITY
# ════════════════════════════════════════════════════════════════════
ws7 = wb.create_sheet('Service Quality')
ws7.sheet_view.showGridLines = False
for row in ws7.iter_rows(min_row=1, max_row=60, min_col=1, max_col=8):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws7, 1, 1, 'SERVICE QUALITY KPIs', 5)

kpi_rows = [
    ('Timely Response Rate',     '98.38%', 'Yes: 3,042,963 | No: 50,173'),
    ('Consumer Dispute Rate',    '19.31%', 'Base: 768,443 records (pre-2017)'),
    ('Monetary Relief Rate',     '4.0%',   '122,975 consumers compensated'),
    ('Non-Monetary Relief Rate', '14.8%',  '457,251 closures'),
    ('Closed w/ Explanation',    '77.5%',  '2,398,508 — no real relief'),
    ('Resolution Rate (total)',  '97.9%',  'All closed forms combined'),
]
for i, (metric, value, note) in enumerate(kpi_rows):
    r = 3 + i
    ws7.cell(row=r, column=1, value=metric).fill = HEADER_FILL
    ws7.cell(row=r, column=1).font = Font(color="FFFFFF", bold=True, name='Calibri', size=10)
    ws7.cell(row=r, column=1).alignment = LEFT
    ws7.cell(row=r, column=2, value=value).fill = ALT2_FILL
    ws7.cell(row=r, column=2).font = Font(color="3FB950", bold=True, name='Calibri', size=14)
    ws7.cell(row=r, column=2).alignment = CENTER
    ws7.cell(row=r, column=3, value=note).fill = ALT_FILL
    ws7.cell(row=r, column=3).font = WHITE_FONT
    ws7.cell(row=r, column=3).alignment = LEFT

title_cell(ws7, 11, 1, 'RESOLUTION TYPE DISTRIBUTION', 5)
res_data = [
    ('Closed with explanation',        2398508, 77.5, 'No real consumer relief'),
    ('Closed with non-monetary relief',  457251, 14.8, 'Partial resolution'),
    ('Closed with monetary relief',      122975,  4.0, 'Consumer compensated'),
    ('In progress',                       64291,  2.1, 'Pending'),
    ('Closed without relief',             17868,  0.6, 'Consumer denied'),
    ('Closed',                            17611,  0.6, 'Unclear outcome'),
    ('Untimely response',                  9324,  0.3, 'VIOLATION'),
    ('Closed with relief (legacy)',         5304,  0.2, 'Legacy coding'),
]
write_table(ws7, ['Resolution Type','Count','Share%','Assessment'], res_data, start_row=12)
set_col_widths(ws7, [38, 14, 10, 30])

# ════════════════════════════════════════════════════════════════════
# SHEET 8: NLP INSIGHTS
# ════════════════════════════════════════════════════════════════════
ws8 = wb.create_sheet('NLP Insights')
ws8.sheet_view.showGridLines = False
for row in ws8.iter_rows(min_row=1, max_row=70, min_col=1, max_col=8):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws8, 1, 1, 'NLP ANALYSIS  |  1,111,330 Consumer Narratives (35.9% of dataset)', 6)

# Keywords
title_cell(ws8, 3, 1, 'TOP 40 KEYWORDS', 3)
kw_data = [
    (1,'reporting',648504),(2,'payment',598121),(3,'debt',538172),
    (4,'loan',504937),(5,'bank',490476),(6,'accounts',429536),
    (7,'card',427258),(8,'payments',335225),(9,'balance',318661),
    (10,'paid',290666),(11,'amount',289391),(12,'call',282910),
    (13,'mortgage',272198),(14,'money',269542),(15,'late',265386),
    (16,'dispute',260547),(17,'collection',259266),(18,'phone',250498),
    (19,'agency',230296),(20,'identity',217768),
]
write_table(ws8, ['Rank','Keyword','Frequency'], kw_data, start_row=4)

# Pain points
title_cell(ws8, 26, 1, 'PAIN POINT CATEGORIES', 6)
pain_data = [
    ('Credit Reporting Errors',       387485, 34.9, 'Most prevalent issue'),
    ('Credit Card Problems',          342785, 30.8, 'High volume disputes'),
    ('Fraud & Identity Theft',        285752, 25.7, 'Security crisis'),
    ('Loan & Mortgage Issues',        243158, 21.9, 'Servicing failures'),
    ('Debt Collection Harassment',    201610, 18.1, 'FDCPA violations'),
    ('Billing & Fee Disputes',        184260, 16.6, 'Fee exploitation'),
    ('Customer Service Failure',      147425, 13.3, 'Resolution gaps'),
    ('Data Privacy Concerns',         134543, 12.1, 'Data rights issues'),
    ('Student Loan Issues',            44460,  4.0, 'Servicer failures'),
    ('Account Management Issues',      4077,   0.4, 'Access problems'),
]
write_table(ws8, ['Category','Mentions','% Narratives','Note'], pain_data, start_row=27)

# Themes
title_cell(ws8, 39, 1, 'TOP 10 COMPLAINT THEMES', 6)
theme_data = [
    ('Credit Report Disputes',      421592, 37.9),
    ('Payment & Billing Errors',    345803, 31.1),
    ('Identity Theft & Fraud',      269309, 24.2),
    ('FCRA & FDCPA Violations',     222598, 20.0),
    ('Debt Collection Practices',   218967, 19.7),
    ('Credit Card Disputes',        157611, 14.2),
    ('Privacy & Data Security',     133416, 12.0),
    ('Mortgage & Foreclosure',      122923, 11.1),
    ('Account Freeze & Closure',     71852,  6.5),
    ('Student Loan Servicing',       48316,  4.3),
]
write_table(ws8, ['Theme','Narratives','% of 1.1M'], theme_data, start_row=40)
set_col_widths(ws8, [6, 30, 14, 5, 38, 14, 12])

# ════════════════════════════════════════════════════════════════════
# SHEET 9: POLICY RECOMMENDATIONS
# ════════════════════════════════════════════════════════════════════
ws9 = wb.create_sheet('Policy Recommendations')
ws9.sheet_view.showGridLines = False
for row in ws9.iter_rows(min_row=1, max_row=60, min_col=1, max_col=8):
    for cell in row: cell.fill = DARK_FILL

title_cell(ws9, 1, 1, 'POLICY INTELLIGENCE LAYER  |  RBI-Framed Recommendations', 7)

policy_recs = [
    (1, 'Credit Bureau Reform Act',
     '3 bureaus = 44.3% of all complaints (1,371,749)',
     'Mandate a 4th government-backed credit bureau as competitive check',
     'CRITICAL'),
    (2, 'FCRA Timeline Reduction (30 → 10 days)',
     '79,448 investigation deadline violations confirmed',
     'Automate bureau compliance; reduce dispute window to 10 business days',
     'HIGH'),
    (3, 'Emergency Financial Relief Protocol',
     '+60.2% complaint spike in 2020 overwhelmed systems',
     'Create standing crisis response framework for economic disruptions',
     'HIGH'),
    (4, 'FDCPA Digital Enforcement',
     '201,610 debt collection harassment narratives',
     'AI-based call monitoring; real-time FDCPA violation detection',
     'MEDIUM'),
    (5, 'Minimum Consumer Compensation Standard',
     'Only 4.0% receive monetary relief (122,975 of 3.09M)',
     'Mandate minimum compensation thresholds for confirmed violations',
     'HIGH'),
]

headers_p = ['#','Policy Recommendation','Data Evidence','Action Required','Priority']
write_table(ws9, headers_p, policy_recs, start_row=3)
for r in range(4, 9):
    priority_cell = ws9.cell(row=r, column=5)
    if priority_cell.value == 'CRITICAL':
        priority_cell.fill = PatternFill("solid", fgColor="2D1B1B")
        priority_cell.font = Font(color="F85149", bold=True, name='Calibri', size=10)
    elif priority_cell.value == 'HIGH':
        priority_cell.fill = PatternFill("solid", fgColor="2D1F0D")
        priority_cell.font = Font(color="D29922", bold=True, name='Calibri', size=10)

set_col_widths(ws9, [4, 30, 40, 45, 10])

# ════════════════════════════════════════════════════════════════════
# Save workbook
# ════════════════════════════════════════════════════════════════════
wb.save(OUT)
print(f'Excel workbook saved: {OUT}')
print('Sheets created:')
for sh in wb.sheetnames:
    print(f'  - {sh}')
