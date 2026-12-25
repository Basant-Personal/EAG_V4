# Mutual Fund Research Agent — Execution Log

**Run timestamp:** 2026-12-25T13:06:13.504Z

## Original user query

Analyse the performance of Axis Liquid Fund.

## Agent interaction and tool execution history

### Iteration 1 — Gemini response

#### Function call 1: search_amfi_scheme

```json
{
  "name": "search_amfi_scheme",
  "id": "call_14254210705796101467",
  "arguments": {
    "plan": "Direct",
    "option": "Growth",
    "fund_name": "Axis Liquid Fund"
  }
}
```

### Iteration 1 — Tool: search_amfi_scheme

**Actual tool arguments:**

```json
{
  "plan": "Direct",
  "option": "Growth",
  "fund_name": "Axis Liquid Fund"
}
```

**Actual tool result:**

```json
[
  {
    "scheme_code": 120389,
    "scheme_name": "Axis Liquid Fund",
    "plan": "Direct Plan",
    "option": "Growth Option",
    "isin_growth": "INF846K01CX4",
    "isin_div_reinvestment": "-",
    "nav": null,
    "nav_date": "2026-12-27",
    "nav_date_warning": "AMFI returned a future-dated NAV. Verify before treating it as current."
  }
]
```

### Iteration 2 — Gemini response

#### Function call 1: analyse_fund_performance

```json
{
  "name": "analyse_fund_performance",
  "id": "call_2081618141231734361",
  "arguments": {
    "end_date": "2026-12-25",
    "start_date": "2026-09-27",
    "scheme_code": 120389,
    "category": "Direct Growth"
  }
}
```

### Iteration 2 — Tool: analyse_fund_performance

**Actual tool arguments:**

```json
{
  "end_date": "2026-12-25",
  "start_date": "2026-09-27",
  "scheme_code": 120389,
  "category": "Direct Growth"
}
```

**Actual tool result:**

```json
{
  "scheme_name": "Axis Liquid Fund",
  "scheme_code": 120389,
  "category": "Direct Growth",
  "starting_nav": 3168.6995,
  "ending_nav": 3218.3954,
  "start_date": "2026-09-27",
  "end_date": "2026-12-25",
  "elapsed_days": 89,
  "period_days": 89,
  "absolute_return_percentage": 1.57,
  "cagr_percentage": 6.59,
  "cagr_reliable": false,
  "cagr_warning": "Period is less than one year. CAGR may not be meaningful."
}
```

### Iteration 3 — Gemini response

#### Function call 1: web_search

```json
{
  "name": "web_search",
  "id": "call_10799029960274021077",
  "arguments": {
    "query": "Axis Liquid Fund direct growth expense ratio objective scheme info"
  }
}
```

### Iteration 3 — Tool: web_search

**Actual tool arguments:**

```json
{
  "query": "Axis Liquid Fund direct growth expense ratio objective scheme info"
}
```

**Actual tool result:**

```json
{
  "query": "Axis Liquid Fund direct growth expense ratio objective scheme info",
  "answer": "The Axis Liquid Fund Direct Plan Growth has an expense ratio of 0.15% (inclusive of GST) and aims to generate reasonable returns with low risk and high liquidity through investments in money market and debt instruments. The fund's 5-year return is 6.5375%, and it is managed by Aditya Pagaria. The fund size is ₹53,784.03 Cr. However, one source mentions an expense ratio of 0.26%, which conflicts with the other sources.",
  "results": [
    {
      "title": "Axis Liquid Fund Direct Plan Growth NAV, Mutual Fund Returns | Angel One",
      "url": "https://www.angelone.in/mutual-funds/mf-schemes/axis-liquid-fund-direct-plan-growth",
      "content": "# Axis Liquid Fund\n## Scheme Information\n₹53,784.03 Cr.\n\nExpense Ratio\n\n0.15% (inclusive of GST)\n\nExit Load\n\n0.0070% - If redemption/switch out within 1 days from the date of allotment. 0.0065% - If redemption/switch out within 2 days from the date of allotment. 0.0060% - If redemption/switch out within 3 days from the date of allotment. 0.0055% - If redemption/switch out within 4 days from the date of allotment. 0.0050% - If redemption/switch out within 5 days from the date of allotment. [...] \n## Investment Objective of the Scheme\nThe prominent investment objective of Axis Liquid Fund Direct Plan-Growth is the generation of fairly reasonable returns with a low-risk level and a high liquidity level. The fund aims to provide investors with investment returns from money market and debt instruments.\n\n## Key Features of The Fund\n\n5-year return\n\n6.5375%\n\nExpense Ratio\n\n0.15%\n\nFund Manager\n\nAditya Pagaria\n\nFund Size\n\n₹53784.03 Cr.\n\nRisk Profile\n\nModerately Low",
      "score": 0.80022407
    },
    {
      "title": "Axis Liquid Direct Fund-Growth (Nav : ₹3,201.17 ) - Thu Nov 26, 2026",
      "url": "https://www.policybazaar.com/mutual-funds/axis-mutual-fund/axis-liquid-direct-fund-growth",
      "content": "# Fund Overview of Axis Liquid Direct Fund-Growth\n- ₹53,784.0 CrAUM\n- ₹3,201.17NAV\n- 0.15%Expense Ratio\n- DebtFund Category\nMinimum amount you can invest: ₹500\n\nMaximum amount you can invest: ₹1,00,000\n\nWe have used a return rate of 15% for our calculations.\n\n10 yearswill be [...] \n# Asset Allocation of Axis Liquid Direct Fund-Growth\n0.11%\n\n## About Axis Liquid Direct Fund-Growth\n\nAxis Liquid Direct Fund-Growth is one Debt mutual fund offered by Axis Mutual Fund. Launched on 01 Jan 2013, the fund aims Regular income over short term. Investment in debt and money market instruments. It manages assets worth ₹53,784.0 crore as on Sat Oct 31, 2026. , with a 52-week NAV range between ₹3,002.79 and ₹3,201.17. The expense ratio stands at 0.15%.",
      "score": 0.78199726
    },
    {
      "title": "Axis Liquid Direct Fund-Growth (₹ 3,211.92) - NAV, Reviews & Asset Allocation - The Economic Times",
      "url": "https://m.economictimes.com/axis-liquid-fund-direct-plan/mffactsheet/schemeid-15748.cms",
      "content": "The Economic Times\n\nePaper|\n\n# Axis Liquid Direct Fund-Growth\n\n(Scheme Rating)\n- NAV as of Dec 14, 2026\n3,211.920.02%\n- (Earn upto 0.11% Extra Returns with Direct Plan)\n- Fund Category:\nDebt: Liquid\n\n<!--THE END-->\n- Expense Ratio:\n0.15%\n  \n  (0.14% Category\n  \n  average)\n- Fund Size:\nRs. 54,037.34 Cr\n  \n  (7.35% of Investment in Category)\n\n## Axis Liquid Direct Fund-Growth\n\n(Scheme Rating)\n- NAV as of Dec 14, 2026\n3,211.920.02%\n- Expense Ratio:\n0.15%\n- Fund Size:\nRs. 54,037.34 Cr [...] 3\\.\n\nFund Size:The Axis Liquid Fund - Direct Plan currently holds Assets under Management worth of Rs 54037.34 crore as on Aug 31, 2026.\n\n4\\.\n\nExpense ratio:The expense ratio of the fund is 0.15% for Direct plan as on Dec 10, 2026.\n\n5\\.",
      "score": 0.7761143
    },
    {
      "title": "Axis Liquid Direct Fund-Growth (₹ 3,214.15) - NAV, Reviews & Asset Allocation - The Economic Times",
      "url": "https://economictimes.indiatimes.com/axis-liquid-fund-direct-plan/mffactsheet/schemeid-15748.cms",
      "content": "The Economic Times\n\nePaper|\n\n# Axis Liquid Direct Fund-Growth\n\n(Scheme Rating)\n- NAV as of Dec 17, 2026\n3,214.150.02%\n- (Earn upto 0.11% Extra Returns with Direct Plan)\n- Fund Category:\nDebt: Liquid\n\n<!--THE END-->\n- Expense Ratio:\n0.15%\n  \n  (0.14% Category\n  \n  average)\n- Fund Size:\nRs. 54,037.34 Cr\n  \n  (7.35% of Investment in Category)\n\n## Axis Liquid Direct Fund-Growth\n\n(Scheme Rating)\n- NAV as of Dec 17, 2026\n3,214.150.02%\n- Expense Ratio:\n0.15%\n- Fund Size:\nRs. 54,037.34 Cr",
      "score": 0.77149934
    },
    {
      "title": "Axis Liquid Direct Fund-Growth: NAV, Overview, Portfolio, Performance",
      "url": "https://www.etmoney.com/mutual-funds/axis-liquid-direct-fund-growth/15315",
      "content": "The Axis Liquid Fund - Direct Growth has an expense ratio of 0.26%, representing the annual cost of managing and operating the fund. This fee is deducted from the fund's AUM while declaring the daily NAV, reducing investor returns.\n\nThe Axis Liquid Fund currently has assets under management (AUM) or fund size valued at approximately 54,037 Cr as on Nov 30, 2026.",
      "score": 0.7627777
    }
  ]
}
```

### Iteration 4 — Gemini response

#### Function call 1: fetch_webpage

```json
{
  "name": "fetch_webpage",
  "id": "call_12569381898767552611",
  "arguments": {
    "url": "https://economictimes.indiatimes.com/axis-liquid-fund-direct-plan/mffactsheet/schemeid-15748.cms"
  }
}
```

### Iteration 4 — Tool: fetch_webpage

**Actual tool arguments:**

```json
{
  "url": "https://economictimes.indiatimes.com/axis-liquid-fund-direct-plan/mffactsheet/schemeid-15748.cms"
}
```

**Actual tool result:**

```json
{
  "url": "https://economictimes.indiatimes.com/axis-liquid-fund-direct-plan/mffactsheet/schemeid-15748.cms",
  "title": "Axis Liquid Direct Fund-Growth (₹ 3,217.73) - NAV, Reviews & Asset Allocation - The Economic Times",
  "content": "Axis Liquid Direct Fund-Growth (₹ 3,217.73) - NAV, Reviews & Asset Allocation - The Economic Times Benchmarks Nifty 25,280.40 -245.6 FEATURED FUNDS ★★★★ ★ UTI Aggressive Hybrid Fund Regular Plan-Growth 5Y Return 10.86 % Invest Now FEATURED FUNDS ★★★★ ★ Motilal Oswal Midcap Fund Direct-Growth 5Y Return 19.59 % Invest Now Enter search text: Business News › Mutual Funds › Axis Mutual Fund › Axis Liquid Direct Fund-Growth Axis Liquid Direct Fund-Growth (Scheme Rating) NAV as of Dec 24, 2026 3,217.73 0.01% Growth - Direct IDCW Monthly - Direct IDCW Weekly - Direct Growth - Regular IDCW Weekly - Regular IDCW Daily - Regular IDCW Monthly - Regular IDCW Daily - Regular Growth - Regular IDCW Monthly - Regular IDCW Weekly - Regular Growth - Direct IDCW Daily - Direct (Earn upto 0.11% Extra Returns with Direct Plan) Fund Category: Debt: Liquid Expense Ratio: 0.15% (0.15% Category average) Fund Size: Rs. 54,037.34 Cr (7.35% of Investment in Category) Investment Growth Type SIP Lumpsum SIP Amount 100 500 1,000 5,000 10,000 5,000 Period 3 Months 6 Months 1 Year 3 Years 5 Years 1 Year Loading... Axis Liquid Direct Fund-Growth (Scheme Rating) NAV as of Dec 24, 2026 3,217.73 0.01% Expense Ratio: 0.15% Fund Size: Rs. 54,037.34 Cr Fund Category: Debt: Liquid Overview Returns Return Comparison Portfolio Peer Comparison Risk Analysis News Fund Manager Tools About Axis Liquid Direct Fund-Growth Fund Key Highlights 1. Current NAV: The Current Net Asset Value of the Axis Liquid Fund - Direct Plan as of Dec 24, 2026 is Rs 3,217.73 for Growth option of its Direct plan. 2. Returns: Its trailing returns over different time periods are:  6.72% (1yr),  6.96% (3yr),  6.56% (5yr)  and  6.85% (since launch). Whereas, Category returns for the same time duration are: 6.14% (1yr), 6.47% (3yr) and 6.16% (5yr). 3. Fund Size: The Axis Liquid Fund - Direct Plan currently holds Assets under Management worth of Rs 54037.34 crore as on Aug 31, 2026. 4. Expense ratio: The expense ratio of the fund is 0.15% for Direct plan as on Dec 17, 2026. 5. Exit Load: Axis Liquid Fund - Direct Plan shall attract an Exit Load, \"Exit load of 0.0070% if redeemed within 1 day, 0.0065% if redeemed within 2 days, 0.0060% if redeemed within 3 days, 0.0055% if redeemed within 4 days, 0.0050% if redeemed within 5 days, 0.0045% if redeemed within 6 days.\" 6. Minimum Investment: Minimum investment required is Rs 100 and minimum additional investment is Rs 100. Minimum SIP investment is Rs 100. Axis Liquid Direct Fund-Growth Returns Trailing Returns Rolling Returns Discrete Period SIP Returns 1M 3M 6M 1Y 3Y 5Y Annualized Returns 0.55 1.58 3.24 6.70 6.95 6.56 Category Avg 0.53 1.52 3.10 6.14 6.46 6.17 Rank within Category 23 15 10 2 3 2 No. of funds within Category 45 44 41 41 36 35 More Detailed Return Analysis Loading... By Months By Quarter By Year Loading... Return Comparison This Fund Benchmark Aditya Birla SL Liquid Direct-G Choose from Benchmarks S&P BSE Sensex Nifty 50 1M 3M 6M 1Y 5Y Loading... Axis Liquid Direct Fund-Growth Fund Details Investment Objective - The fund seeks to generate reasonable return commensurate with low risk and high degree of liquidity from a portfolio of money market and high quality debt securities. Fund House Axis Mutual Fund Launch Date Jan 01, 2013 Benchmark NIFTY Liquid Index B-I Return Since Launch 6.85% Riskometer Low to Moderate Type Open-ended Risk Grade Low Return Grade High Axis Liquid Direct Fund-Growth Investment Details Minimum Investment (Rs.) 100.00 Minimum Additional Investment (Rs.) 100.00 Minimum SIP Investment (Rs.) 100.00 Minimum Withdrawal (Rs.) 10.00 Exit Load Exit load of 0.0070% if redeemed within 1 day, 0.0065% if redeemed within 2 days, 0.0060% if redeemed within 3 days, 0.0055% if redeemed within 4 days, 0.0050% if redeemed within 5 days, 0.0045% if redeemed within 6 days. Portfolio Allocation Portfolio Aggregates Fund 1Y High 1Y Low Category Modified Duration(Yrs) 0.08 0.21 - 0.0877 Average Maturity(Yrs) 0.08 0.2073 0.0003 0.092 Yield to Maturity (%) 7.11 7.77 4.84 7.0439 Avg Credit Rating Low - - - Style Box CREDIT RATING INTEREST RATE SENSITIVITY High Medium Low High Medium Low Investment / Portfolio Grades Security Type Weight (%) Category Avg (%) Government Backed 2.45 10.27 Low Risk 82.07 75.68 Moderate Risk - - High Risk - - Very High Risk - - Others 15.48 14.05 Type of Holdings Security Type Weight (%) Category Avg (%) GOI - 0.00 CD 34.21 34.04 T-Bills 2.43 9.54 CP 46.91 38.35 NCD & Bonds 0.90 1.60 PTC - - Cash & Others 15.51 16.48 Debt Holding In Portfolio Instrument Type Sector Rating Value (Mn) Total Holding (%) Quantity Small Industries Devp Bank of India Ltd Commercial Paper Financial A1+ 16,747.05 3.10 - National Bank For Agriculture & Rural Development Commercial Paper Financial A1+ 14,770.98 2.73 - Reserve Bank of India Treasury Bills Financial SOV 11,866.65 2.20 - Reliance Industries Ltd Commercial Paper Energy A1+ 11,415.82 2.11 - Bank Of Baroda Certificate of Deposit Financial A1+ 10,870.98 2.01 - Union Bank of India Certificate of Deposit Financial A1+ 10,376.85 1.92 - Hindustan Petroleum Corporation Ltd Commercial Paper Energy A1+ 9,998.13 1.85 - Punjab National Bank Certificate of Deposit Financial A1+ 9,970.02 1.85 - Central Bank of India Certificate of Deposit Financial A1+ 9,929.25 1.84 - L&T Finance Ltd Commercial Paper Financial A1+ 9,838.25 1.82 - All Mutual Funds Top Tax Saving Mutual Funds Better Than Fixed Deposits Low Cost High Return Funds Best Hybrid Funds Best Large Cap Funds SIP’s starting Rs. 500 Top Performing Mid Caps Promising Multi Cap Funds Top Rated Funds Peer Comparison Cumulative Returns SIP returns Discrete Returns Quant Measures Asset Allocation Scheme Name NAV (Rs./Unit) Scheme Rating AUM (Rs. Cr) 1M 1Y 3Y 5Y Axis Liquid Direct Fund-Growth 3,217.73 54,037.34 0.55 6.70 6.95 6.56 PGIM India Liquid Fund Direct Plan-Growth 377.40 1,653.92 0.56 6.69 6.93 6.55 Edelweiss Liquid Direct-Growth 3,738.48 17,405.19 0.55 6.67 6.95 6.55 Aditya Birla Sun Life Liquid Fund Direct-Growth 467.28 74,102.50 0.55 6.70 6.95 6.58 Nippon India Liquid Fund Direct-Growth 7,080.22 44,504.55 0.55 6.68 6.93 6.54 Risk Ratios Ratios are calculated using the calendar month returns for the last 3 years Standard Deviation Standard Deviation Standard deviation is the deviation of the fund's return around mean. High Volatality 0.22 VS 0.21 Fund  Vs  Category Avg Sharpe Ratio Sharpe Ratio Sharpe ratio is a risk adjusted performance measure.  A fund with a higher Sharpe ratio is considered better than a fund with a lower Sharpe ratio. Better risk-adjusted returns 5.68 VS 5.26 Fund  Vs  Category Avg Mean Return Mean Return Average return generated by the fund during a specified period. Better average monthly returns 6.74 VS 6.63 Fund  Vs  Category Avg Risk Ratio Chart Loading... Risk Ratio Category Average Size of Bubbles represents the Fund Size Axis Mutual Fund News Companies must focus CSR funds on fewer, high-impact projects: Axis MF Trustee board member Carlyle pares 7.4% stake in Piramal Pharma for over Rs 2,211 crore ETMarkets Smart Talk | Yields are attractive, but stagger fixed-income investments amid volatility: Devang Shah of Axis MF Sebi levies Rs 40 lakh penalty on four entities in Axis MF front-running case Fund Manager D.S. Devang Shah Since Jan 2013 21 schemes A.P. Aditya Pagaria Since Aug 2016 16 schemes S.J. Sachin Jain Since Jul 2023 8 schemes Mr. Shah is B.Com and ACA. Prior to joining Axis AMC he has worked with ICICI Prudential AMC, Deutsche Asset Management (India) Pvt. Ltd. and Pricewaterhouse Coopers. Scheme Name Category Nav (Rs./Unit) Scheme Rating Asset (Rs. Cr) 1Y Axis Short Term Fund Direct-Growth Short Term 36.63 7,474.44 5.32 Axis Balanced Advantage Fund Direct-Growth Dynamic Asset Allocation 25.42 3,925.86 4.78 Axis Money Market Fund Direct-Growth Money Market 1,589.37 18,349.57 6.65 Axis Corporate Bond Fund Direct-Growth Corporate Bond 19.52 6,961.98 4.87 Axis Ultra Short to Short Term Fund Direct-Growth Ultra Short to Short Term 3,550.31 4,013.64 6.04 Axis Credit Risk Fund Direct-Growth Credit Risk 26.79 375.52 7.51 Axis Gilt Fund Direct Plan-Growth Gilt 28.89 403.42 5.44 Axis Dynamic Term Fund Direct-Growth Dynamic Term 35.12 935.01 5.97 Axis Arbitrage Fund Direct-Growth Arbitrage 22.33 10,346.63 6.75 Axis Retirement Fund - Dynamic Plan Direct-Growth Dynamic Asset Allocation 22.85 290.54 4.05 Axis Equity Savings Fund Direct-Growth Equity Savings 27.76 877.05 7.14 Axis Retirement Fund - Aggressive Plan Direct-Growth Aggressive Hybrid 21.29 716.91 3.55 Axis Long Term Fund Direct-Growth Long Term 1,268.69 146.07 2.97 Axis Conservative Hybrid Fund Direct-Growth Conservative Hybrid 36.80 213.86 2.51 Axis Multi Asset Allocation Direct Plan-Growth Multi Asset Allocation 53.57 2,799.21 3.76 Axis Retirement Fund - Conservative Plan Direct-Growth Conservative Hybrid 17.95 44.88 0.77 Axis Aggressive Hybrid Fund Direct-Growth Aggressive Hybrid 24.26 1,511.34 4.89 Axis Medium Term Fund Direct-Growth Medium Term 33.69 1,832.75 5.99 Axis Multi-Asset Omni FoF Direct-Growth Multi Asset Allocation 10.85 Unrated 1,312.80 6.39 Axis Income Plus Arbitrage Passive FoF Direct - Growth Income plus Arbitrage 10.71 Unrated 120.01 6.46 Axis Income Plus Arbitrage Omni FoF Direct-Growth Income plus Arbitrage 15.93 Unrated 2,206.15 5.63 Mr. Pagaria is a Bachelor in Management Studies and holds a Post Graduate Diploma in Business Management from Institute Of Technology And Management, SK Somaiya College.  Prior to joining Axis AMC he was associated with ICICI Prudential AMC (Nov 2011-Jul 2016) as Fund Manager - Fixed Income Operations. Scheme Name Category Nav (Rs./Unit) Scheme Rating Asset (Rs. Cr) 1Y Axis Short Term Fund Direct-Growth Short Term 36.63 7,474.44 5.32 Axis Silver FoF Direct-Growth Silver 24.76 923.89 -31.45 Axis Gold Direct Plan-Growth Gold 38.76 2,653.80 -10.61 Axis Money Market Fund Direct-Growth Money Market 1,589.37 18,349.57 6.65 Axis Ultra Short to Short Term Fund Direct-Growth Ultra Short to Short Term 3,550.31 4,013.64 6.04 Axis Banking and PSU Debt Direct-Growth Banking and PSU Debt 2,915.68 11,551.11 4.43 Axis Multi Asset Allocation Direct Plan-Growth Multi Asset Allocation 53.57 2,799.21 3.76 Axis Aggressive Hybrid Fund Direct-Growth Aggressive Hybrid 24.26 1,511.34 4.89 Axis Floating Interest Rates Fund Direct-Growth Floating Interest Rate 1,445.79 148.20 7.06 Axis Gold and Silver Passive FoF Direct-Growth Gold & Silver 7.95 Unrated 428.02 - Axis Multi-Asset Omni FoF Direct-Growth Multi Asset Allocation 10.85 Unrated 1,312.80 6.39 Axis Income Plus Arbitrage Passive FoF Direct - Growth Income plus Arbitrage 10.71 Unrated 120.01 6.46 Axis CRISIL-IBX Financial Services 3-6 Months Debt Index Fund Direct-Growth Ultra Short Term 10.84 Unrated 157.11 6.72 Axis CRISIL-IBX AAA Bond NBFC - Jun 2027 Index Fund Direct-Growth Target Maturity 11.76 Unrated 3,035.56 6.41 Axis CRISIL IBX 50:50 Gilt Plus SDL September 2027 Index Fund Direct-Growth Target Maturity 13.12 Unrated 36.45 5.40 Axis CRISIL IBX SDL May 2027 Index Fund Direct-Growth Target Maturity 13.44 Unrated 1,701.40 5.83 Mr. Jain is a B.Tech, AGMP (Management) Prior to joining Axis Asset Management Company Ltd., he has worked with Sundaram Mutual Fund, I- Cap, Sunidhi securities and Finance Ltd. Scheme Name Category Nav (Rs./Unit) Scheme Rating Asset (Rs. Cr) 1Y Axis Gilt Fund Direct Plan-Growth Gilt 28.89 403.42 5.44 Axis Overnight Fund Direct-Growth Overnight 1,481.55 11,827.79 5.36 Axis Money Market Fund Direct-Growth Money Market 1,589.37 18,349.57 6.65 Axis Ultra Short Term Fund Direct-Growth Ultra Short Term 17.20 5,505.40 6.75 Axis Arbitrage Fund Direct-Growth Arbitrage 22.33 10,346.63 6.75 Axis Conservative Hybrid Fund Direct-Growth Conservative Hybrid 36.80 213.86 2.51 Axis Medium Term Fund Direct-Growth Medium Term 33.69 1,832.75 5.99 Axis CRISIL IBX 50:50 Gilt Plus SDL September 2027 Index Fund Direct-Growth Target Maturity 13.12 Unrated 36.45 5.40 More Axis Mutual Fund Scheme Name Rating Asset Size (Cr) 1M 3M 6M 1Y 3Y Axis Liquid Direct Fund-Growth 54,037.34 0.55 1.59 3.25 6.72 6.96 Axis Midcap Direct Plan-Growth 36,266.16 5.17 4.86 7.67 15.37 15.58 Axis ELSS - Tax Saver Direct-Growth 33,848.55 3.85 9.16 11.16 9.90 11.00 Axis Large Cap Fund Direct-Growth 33,371.92 2.89 10.73 11.14 7.01 9.66 Axis Small Cap Fund Direct-Growth 31,810.11 4.66 1.80 8.52 16.89 13.30 Axis Money Market Fund Direct-Growth 18,349.57 0.55 1.53 3.43 6.64 7.39 Axis Large & Mid Cap Fund Direct-Growth 18,035.67 4.57 6.26 8.85 13.18 14.51 Axis Flexi Cap Fund Direct-Growth 14,359.02 4.45 5.87 11.09 14.86 13.46 Axis Multicap Fund Direct-Growth 14,021.18 6.16 8.44 16.38 21.15 18.27 Axis Overnight Fund Direct-Growth 11,827.79 0.48 1.39 2.69 5.35 6.00 Mutual Fund Tools SIP Calculator Start systematically with a smaller amount and earn high over a period of time. Mutual Funds Screener Get the best filtered funds based on our pre-defined screeners. Mutual Funds Stats More insights of mutual funds based on our research tools. Top AMCs SBI Mutual Fund ICICI Prudential Mutual Fund HDFC Mutual Fund Nippon India Mutual Fund Kotak Mahindra Mutual Fund Aditya Birla Sun Life Mutual Fund UTI Mutual Fund Axis Mutual Fund DSP Mutual Fund Mirae Asset Mutual Fund Tata Mutual Fund Bandhan Mutual Fund Edelweiss Mutual Fund Motilal Oswal Mutual Fund PPFAS Mutual Fund About Axis Liquid Direct Fund-Growth 1. Axis Liquid Fund - Direct Plan is Open-ended Liquid Debt scheme which belongs to Axis Mutual Fund House. 2. The fund was launched on Jan 01, 2013. Investment objective & Benchmark 1. The investment objective of the fund is that \" The fund seeks to generate reasonable return commensurate with low risk and high degree of liquidity from a portfolio of money market and high quality debt securities. \" 2. It is benchmarked against NIFTY Liquid Index B-I. Asset Allocation & Portfolio Composition 1. The portfolio allocation of debt securities primarily have 2 kinds of risks: interest rate risk & credit risk. While the interest rate movements are driven by the fund's duration, credit quality of debt securities are based on the weighted average credit ratings of a fund. Generally, funds with high credit quality will have the weighted average credit rating of AA- and higher rated securities, funds with medium credit quality will hold securities having credit rating lying between A- to BBB- and funds with low credit quality will hold securities having average credit rating of less than BBB-. Credit rating is a qualitative tool that basically assesses the creditworthiness and financial soundness of a company and takes into consideration several factors including the default rate and solvency of the concerned business entity. 2. The portfolio of the fund has securities with varying levels of maturities. Duration takes into consideration the sensitivity of the average maturity of these securities with respect to the interest rate changes. The Average Maturity of Axis Liquid Fund - Direct Pl",
  "content_length": 15000
}
```

### Iteration 5 — Gemini response

Gemini did not request any tools in this iteration.

**LLM response text:**

Here is a comprehensive performance and portfolio analysis of **Axis Liquid Fund (Direct Plan - Growth)** based on historical AMFI NAV data and verified fund characteristics.

---

### **1. Scheme Overview**
* **Fund Name:** Axis Liquid Fund
* **Plan & Option:** Direct Plan – Growth Option
* **AMFI Scheme Code:** 120389
* **Fund Category:** Debt: Liquid Fund
* **Benchmark:** NIFTY Liquid Index B-I
* **Fund Manager:** Aditya Pagaria (managed since August 2016)
* **Assets Under Management (AUM):** ~₹54,037 Cr (as of late 2026)
* **Expense Ratio:** 0.15% (inclusive of GST for the Direct Plan)

---

### **2. Investment Objective**
Axis Liquid Fund aims to generate reasonable and steady returns commensurate with low risk and a high degree of liquidity by investing in a diversified portfolio of short-term money market instruments and high-quality debt securities.

---

### **3. Historical Performance Analysis**

Using historical AMFI NAV data, the performance of the **Direct Plan – Growth** option over a 90-calendar-day window (2026-09-27 to 2026-12-25) is as follows:

* **Starting NAV (2026-09-27):** ₹3,168.6995
* **Ending NAV (2026-12-25):** ₹3,218.3954
* **Absolute Return:** **1.57%**
* **Annualized Return (CAGR):** **6.59%** *(Note: As this period is shorter than one year, annualized figures should be viewed as indicative rather than representative of a full 12-month performance horizon.)*

#### **Long-Term Trailing Returns (Verified Factsheet Data):**
* **1-Year Return:** ~6.70%
* **3-Year Return (CAGR):** ~6.95%
* **5-Year Return (CAGR):** ~6.56%
* **Return Since Launch (January 2013):** ~6.85% CAGR

---

### **4. Portfolio & Risk Characteristics**
* **Credit Quality:** The fund maintains a high-quality portfolio dominated by top-tier short-term debt instruments. Holdings primarily consist of Certificate of Deposits (CDs), Commercial Papers (CPs), and Treasury Bills (T-Bills) carrying high safety ratings (predominantly A1+ and Sovereign).
* **Modified Duration & Maturity:** Designed with ultra-short maturity profiles (average maturity around 0.08 years), minimizing interest rate sensitivity and price volatility.
* **Exit Load Structure:** Liquid funds carry a tiered exit load if redeemed within the first 6 days of investment (e.g., 0.0070% for redemption on Day 1 scaling down to 0.0045% on Day 6), becoming zero from Day 7 onward.

---

### **Summary**
Axis Liquid Fund (Direct Plan - Growth) continues to serve its primary mandate of capital preservation, high liquidity, and stable short-term yields. It remains well-suited for investors looking to park emergency funds or short-term surpluses with minimal risk tolerance.

## Final answer

Here is a comprehensive performance and portfolio analysis of **Axis Liquid Fund (Direct Plan - Growth)** based on historical AMFI NAV data and verified fund characteristics.

---

### **1. Scheme Overview**
* **Fund Name:** Axis Liquid Fund
* **Plan & Option:** Direct Plan – Growth Option
* **AMFI Scheme Code:** 120389
* **Fund Category:** Debt: Liquid Fund
* **Benchmark:** NIFTY Liquid Index B-I
* **Fund Manager:** Aditya Pagaria (managed since August 2016)
* **Assets Under Management (AUM):** ~₹54,037 Cr (as of late 2026)
* **Expense Ratio:** 0.15% (inclusive of GST for the Direct Plan)

---

### **2. Investment Objective**
Axis Liquid Fund aims to generate reasonable and steady returns commensurate with low risk and a high degree of liquidity by investing in a diversified portfolio of short-term money market instruments and high-quality debt securities.

---

### **3. Historical Performance Analysis**

Using historical AMFI NAV data, the performance of the **Direct Plan – Growth** option over a 90-calendar-day window (2026-09-27 to 2026-12-25) is as follows:

* **Starting NAV (2026-09-27):** ₹3,168.6995
* **Ending NAV (2026-12-25):** ₹3,218.3954
* **Absolute Return:** **1.57%**
* **Annualized Return (CAGR):** **6.59%** *(Note: As this period is shorter than one year, annualized figures should be viewed as indicative rather than representative of a full 12-month performance horizon.)*

#### **Long-Term Trailing Returns (Verified Factsheet Data):**
* **1-Year Return:** ~6.70%
* **3-Year Return (CAGR):** ~6.95%
* **5-Year Return (CAGR):** ~6.56%
* **Return Since Launch (January 2013):** ~6.85% CAGR

---

### **4. Portfolio & Risk Characteristics**
* **Credit Quality:** The fund maintains a high-quality portfolio dominated by top-tier short-term debt instruments. Holdings primarily consist of Certificate of Deposits (CDs), Commercial Papers (CPs), and Treasury Bills (T-Bills) carrying high safety ratings (predominantly A1+ and Sovereign).
* **Modified Duration & Maturity:** Designed with ultra-short maturity profiles (average maturity around 0.08 years), minimizing interest rate sensitivity and price volatility.
* **Exit Load Structure:** Liquid funds carry a tiered exit load if redeemed within the first 6 days of investment (e.g., 0.0070% for redemption on Day 1 scaling down to 0.0045% on Day 6), becoming zero from Day 7 onward.

---

### **Summary**
Axis Liquid Fund (Direct Plan - Growth) continues to serve its primary mandate of capital preservation, high liquidity, and stable short-term yields. It remains well-suited for investors looking to park emergency funds or short-term surpluses with minimal risk tolerance.

**NAV Data Warning:** Axis Liquid Fund (NAV date: 2026-12-27): AMFI returned a future-dated NAV. Verify before treating it as current.
