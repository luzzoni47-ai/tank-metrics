#!/usr/bin/env python3
"""Link each blog post to the calculators that answer its question.

Sir asked for the blog and the calculators to point at each other. The news
pages already do this (gen_news.py writes a `related` list), and the tool pages
already link to sibling tools, but a blog post linked to nothing: a reader who
finished "What is EBITDA?" had no way to run the number, and the calculator
pages had no editorial context pointing back.

This adds one "Run the numbers" section near the end of every blog post and
back-links it from the matching calculator pages. The mapping is explicit
rather than guessed, because a wrong link is worse than no link: the section
names the tool and says what it answers.

Idempotent: the section carries a `<!-- blog-tools -->` marker, so a second run
changes nothing.

Usage:
    python3 tools/wire_blog_tools.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "public" / "site"
TOOLS = SITE / "tools"
URL_MAP = json.loads((ROOT / "tools" / "url-map.json").read_text(encoding="utf-8"))
MARKER = "<!-- blog-tools -->"

# post slug -> [(clean url, tool name, why it is relevant)]
MAP: dict[str, list[tuple[str, str, str]]] = {
    "blog-client-profitability-explained": [
        ("/client-profitability", "Client Profitability",
         "put one client's fee, delivery cost and overhead share in and see the profit and margin that client actually leaves"),
        ("/employee-utilization-rate", "Employee Utilization Rate",
         "work out how much of the team's paid time a client really consumes, before billing the next retainer"),
    ],
    "blog-maharashtra-stamp-duty-ready-reckoner": [
        ("/stamp-duty-calculator", "Stamp Duty Calculator",
         "price the duty and registration on your own property value at the rate that applies to your state and buyer category"),
        ("/property-valuation-calculator", "Property Valuation Calculator",
         "estimate the area-times-rate value that the ready reckoner floor is compared against"),
    ],
    "blog-card-payment-fees-explained": [
        ("/cod-and-rto-loss-calculator", "COD & RTO Loss Calculator",
         "compare what a card sale keeps against what a cash-on-delivery order loses after the courier fee"),
        ("/working-capital", "Working Capital",
         "size the cash that sits in T+2 settlement before it reaches your bank account"),
    ],
    "blog-fy-vs-ay-tax-calculator": [
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "enter the income of the financial year you earned in, so the slabs applied are that year's slabs"),
        ("/salary-take-home-estimator", "Salary Take-Home Estimator",
         "turn a CTC for the year into the taxable salary the calculator actually starts from"),
    ],
    "blog-freelance-rate-in-dollars": [
        ("/freelancer-hourly-rate", "Freelancer Hourly Rate",
         "settle the rupee rate per hour before you translate it into a dollar invoice"),
        ("/agency-profit-margin", "Agency Profit Margin",
         "see what is left of the project fee once delivery cost and the payment fees are taken out"),
    ],
    "blog-income-tax-calculator-what-to-enter": [
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "run the six inputs from this guide through both regimes and see what each deduction is worth"),
        ("/salary-take-home-estimator", "Salary Take-Home Estimator",
         "turn the offer letter's CTC into the gross pay that actually goes into the tax calculator"),
    ],
    "blog-section-44ad-presumptive-tax": [
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "put the 6% or 8% deemed profit in as business income and see the slab tax the section leaves you with"),
        ("/net-profit-margin", "Net Profit Margin",
         "work out the margin you really earn and compare it with the 8% the section deems, which is the whole decision"),
    ],
    "blog-hra-exemption-explained": [
        ("/hra-exemption-calculator", "HRA Exemption Calculator",
         "put your own basic salary, HRA received and rent in to get the exemption this post works out by hand"),
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "see the exemption land in taxable income under the old regime, the only regime that allows it"),
    ],
    "blog-mobile-shop-profit-margin": [
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "put your own cost and selling price in to get the gross profit and margin this post works out on one handset"),
        ("/inventory-turnover-ratio", "Inventory Turnover Ratio",
         "see how many times a year your stock sells through, which is the number that decides whether a price drop eats the margin"),
    ],
    "blog-tam-sam-som-explained": [
        ("/tam-sam-som", "TAM / SAM / SOM",
         "put your own total market, reachable share and winnable share in to get the three sizes this post explains"),
        ("/market-share-calculator", "Market Share Calculator",
         "turn the SOM you can win into a share of the market, which is the number an investor compares across years"),
    ],
    "blog-depreciation-explained": [
        ("/straight-line-depreciation", "Straight-Line Depreciation",
         "put your own asset cost, resale value and useful life in to get the yearly and monthly charge this post explains"),
        ("/net-profit-margin", "Net Profit Margin",
         "see the depreciation line inside the margin you actually keep, not the cash the month left behind"),
    ],
    "blog-cofounder-equity-split": [
        ("/co-founder-equity-split", "Co-founder Equity Split",
         "score each founder's time, cash and clients out of 100 and see the percentage that follows"),
        ("/cap-table-and-esop-pool", "Cap Table & ESOP Pool",
         "put the agreed split on a cap table beside the pool you carved out before dividing"),
    ],
    "blog-gst-composition-scheme-explained": [
        ("/gst-calculator", "GST Calculator",
         "see the CGST and SGST a normal invoice carries on the same turnover, which is what the flat rate replaces"),
        ("/mrp-reverse-calculator", "MRP Reverse",
         "take the GST out of a printed MRP when you pay the tax from your own margin instead of adding it on top"),
    ],
    "blog-moic-vs-irr-explained": [
        ("/moic-and-irr", "MOIC & IRR",
         "put your invested and returned amounts in to get the multiple and the yearly rate this post explains"),
        ("/exit-calculator", "Exit Calculator",
         "work out what your own stake actually pays on the day the company is sold"),
    ],
    "blog-debt-equity-deal-pricing": [
        ("/debt-equity-deal", "Debt + Equity Deal",
         "split one mixed cheque into its debt and equity halves and see the stake the equity half buys"),
        ("/pre-money-and-post-money-valuation", "Pre-Money & Post-Money Valuation",
         "work out the post-money the equity half is priced against before you accept a percentage"),
    ],
    "blog-gratuity-explained": [
        ("/gratuity-calculator", "Gratuity Calculator",
         "put an employee's basic plus DA and completed years in to get the 15/26 amount this post explains"),
        ("/epf-calculator", "EPF Calculator",
         "see the other staff cost that builds every month beside the gratuity you have to fund"),
    ],
    "blog-personal-loan-roi": [
        ("/loan-emi-calculator", "Loan EMI Calculator",
         "turn a flat quote and a reducing quote into the monthly instalment each one really charges"),
        ("/return-on-investment-roi", "Return on Investment (ROI)",
         "put the interest and the fees together to get the annualised return a loan costs you"),
    ],
    "blog-cac-payback-period-explained": [
        ("/cac-payback-period", "CAC Payback Period",
         "put your own acquisition cost, monthly revenue and margin in to get the payback this post explains"),
        ("/ltv-cac-ratio", "LTV : CAC Ratio",
         "read the size of the return beside the month it actually arrives"),
    ],
    "blog-churn-rate-explained": [
        ("/churn-rate", "Churn Rate",
         "put your own starting customers and lost customers in to get the rate this post explains"),
        ("/repeat-rate-retention-and-churn", "Repeat Rate, Retention & Churn",
         "read retention and repeat rate beside churn, which is how the post says to use them"),
    ],
    "blog-debt-vs-equity-cost": [
        ("/wacc-calculator", "WACC Calculator",
         "put your own equity, debt and their costs in to see the blended cost of capital this post explains"),
        ("/loan-emi-calculator", "Loan EMI Calculator",
         "turn the interest rate on borrowed money into the monthly instalment it actually costs"),
    ],
    "blog-return-on-capital-employed-explained": [
        ("/return-on-capital-employed", "Return on Capital Employed (ROCE)",
         "put your own operating profit and capital employed into the ratio this post explains"),
        ("/return-on-investment-roi", "Return on Investment (ROI)",
         "compare a single investment's return with the business-wide ROCE"),
        ("/working-capital", "Working Capital",
         "see how stock and supplier credit set the capital you have to fund"),
    ],
    "blog-dscr-explained": [
        ("/debt-service-coverage-ratio-dscr", "Debt Service Coverage Ratio (DSCR)",
         "put your own monthly cash and loan instalment in to get the multiple this post explains"),
        ("/loan-emi-calculator", "Loan EMI Calculator",
         "work out the monthly instalment that sits in the bottom half of the DSCR fraction"),
    ],
    "blog-working-capital-turnover-ratio": [
        ("/working-capital", "Working Capital",
         "put your own stock, customer dues and supplier bills into the number this post divides sales by"),
        ("/cash-conversion-cycle", "Cash Conversion Cycle",
         "see the days your money stays tied up, which is what slows the turnover"),
    ],
    "blog-cpm-vs-cpc-explained": [
        ("/cpm-to-cpc-converter", "CPM to CPC Converter",
         "put your own CPM and click-through rate in to see what each click really costs"),
        ("/return-on-ad-spend-roas", "Return on Ad Spend (ROAS)",
         "check what each rupee of ad spend brings back once the clicks turn into orders"),
    ],
    "blog-gross-margin-explained": [
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "put your own revenue and cost of goods sold in to get the gross margin this post explains"),
        ("/markup-vs-margin", "Markup vs Margin",
         "see how the same profit shows up as a bigger markup and a smaller margin"),
    ],
    "blog-average-order-value-explained": [
        ("/average-order-value-aov", "Average Order Value (AOV)",
         "put your own net sales and order count in to get the AOV this post explains"),
        ("/contribution-margin", "Contribution Margin",
         "check what each order actually leaves after its direct costs, which is what a bigger basket must protect"),
    ],
    "blog-fd-monthly-payout-vs-cumulative": [
        ("/fd-fixed-deposit-calculator", "FD (Fixed Deposit) Calculator",
         "put your own deposit, rate and term in to see the monthly payout or the maturity value this post compares"),
        ("/rd-recurring-deposit-calculator", "RD (Recurring Deposit) Calculator",
         "check what reinvesting the monthly payout at the same rate would earn"),
    ],
    "blog-low-investment-business-ideas-india": [
        ("/break-even-point", "Break-Even Point",
         "put your own monthly fixed costs and contribution per sale in to see how many sales the month needs"),
        ("/contribution-margin", "Contribution Margin",
         "work out what one sale leaves behind after its direct costs"),
    ],
    "blog-break-even-roas-explained": [
        ("/break-even-ad-spend", "Break-Even Ad Spend",
         "put your own order value and per-order costs in to get the ROAS your ads must clear"),
        ("/cod-and-rto-loss-calculator", "COD & RTO Loss Calculator",
         "see what the returned COD parcels cost, which is what moves the break-even ROAS up"),
    ],
    "blog-old-vs-new-tax-regime": [
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "run your own income through both sets of slabs and see which regime charges less"),
        ("/salary-take-home-estimator", "Salary Take-Home Estimator",
         "turn a CTC into the taxable salary the regime comparison actually starts from"),
    ],
    "blog-working-capital-explained": [
        ("/working-capital", "Working Capital",
         "put your own stock, customer dues and supplier bills into the number this post sizes"),
        ("/cash-conversion-cycle", "Cash Conversion Cycle",
         "see the days your money stays tied up, which is what sets the working capital you need"),
    ],
    "blog-dark-store-franchise-roi-explained": [
        ("/franchise-store-roi", "Franchise / Store ROI",
         "put the opening cost and the monthly profit into the payback this post works out"),
        ("/contribution-margin", "Contribution Margin",
         "turn one order's margin into what it leaves towards the fixed monthly bill"),
    ],
    "blog-cod-rto-loss-explained": [
        ("/cod-and-rto-loss-calculator", "COD & RTO Loss Calculator",
         "turn your own COD order count and RTO rate into the money the returns are costing"),
        ("/discount-impact-on-profit", "Discount Impact on Profit",
         "check what a prepaid discount really costs before you use it to cut the RTO rate"),
    ],
    "blog-fd-interest-after-tds": [
        ("/fd-fixed-deposit-calculator", "FD (Fixed Deposit) Calculator",
         "see the quarterly compounding and the maturity value behind the interest this post explains"),
        ("/rd-recurring-deposit-calculator", "RD (Recurring Deposit) Calculator",
         "compare the same after-tax return on monthly deposits instead of a lump sum"),
    ],
    "blog-advance-tax-four-dates": [
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "work out the year's tax first, then split it into the four instalments this post explains"),
        ("/working-capital", "Working Capital Calculator",
         "see how much cash the instalments hold back while the year is still running"),
    ],
    "blog-mutual-fund-exit-load-explained": [
        ("/sip-calculator", "SIP Calculator",
         "see how a monthly investment grows when you hold past the exit load window"),
        ("/cagr-compound-annual-growth-rate", "CAGR Calculator",
         "compare the yearly return of funds held for different lengths of time"),
    ],
    "blog-property-valuation-certificate": [
        ("/property-valuation-calculator", "Property Valuation Calculator",
         "estimate the flat yourself before the valuer visits, so you know what the certificate should land near"),
        ("/stamp-duty-calculator", "Stamp Duty Calculator",
         "see the government's ready reckoner floor and the stamp duty it carries, which is not the value a lender uses"),
    ],
    "blog-property-valuation-explained": [
        ("/property-valuation-calculator", "Property Valuation Calculator",
         "multiply your own carpet area by the going rate per square foot to get the value this post explains"),
        ("/built-up-area-vs-carpet-area", "Built-up Area vs Carpet Area",
         "see how much bigger the built-up figure is than the carpet area you actually use"),
    ],
    "blog-employee-productivity-rate-explained": [
        ("/revenue-per-employee", "Revenue per Employee",
         "divide your yearly revenue by headcount to get the output per person this post explains"),
        ("/employee-utilization-rate", "Employee Utilization Rate",
         "see how much of the team's paid time actually goes into output"),
    ],
    "blog-contribution-margin-explained": [
        ("/contribution-margin", "Contribution Margin",
         "put your own selling price and variable cost into the margin this post explains"),
        ("/break-even-point", "Break-Even Point",
         "divide your fixed costs by the contribution per unit to find the sales that cover them"),
    ],
    "blog-freelancer-hourly-rate-explained": [
        ("/freelancer-hourly-rate", "Freelancer Hourly Rate",
         "turn your target income and billable hours into the rate you must charge"),
        ("/employee-utilization-rate", "Employee Utilization Rate",
         "measure the share of your hours a client actually pays for"),
    ],
    "blog-tds-on-freelance-income": [
        ("/freelancer-hourly-rate", "Freelancer Hourly Rate",
         "set a fee that already survives the 10% the client deducts before paying"),
        ("/income-tax-calculator-old-vs-new-regime", "Income Tax Calculator (Old vs New Regime)",
         "work out the final tax that the TDS credits are settled against at filing"),
    ],
    "blog-rental-yield-explained": [
        ("/rental-yield-calculator", "Rental Yield Calculator",
         "turn any flat's monthly rent and price into the yearly yield this post explains"),
        ("/property-roi-calculator", "Property ROI Calculator",
         "add price growth and rent over a holding period to see the total return"),
    ],
    "blog-wine-shop-profit-margin": [
        ("/break-even-point", "Break-Even Point",
         "find the bottles a month that cover the shop's rent and fixed costs"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin on a single bottle from its price and cost"),
    ],
    "blog-hardware-shop-profit-margin": [
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin on a single sale from its price and cost"),
        ("/break-even-point", "Break-Even Point",
         "find the sales a month that cover the shop's rent and fixed costs"),
    ],
    "blog-ebitda-vs-gross-margin": [
        ("/ebitda-and-margin", "EBITDA & Margin",
         "enter your revenue, cost of goods and operating expenses to get the margin this post explains"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin on a single sale from its price and cost"),
    ],
    "blog-fmcg-distributor-margin-explained": [
        ("/distributor-and-retailer-margin", "Distributor & Retailer Margin",
         "split an MRP into the company, distributor and retailer prices"),
        ("/markup-vs-margin", "Markup vs Margin",
         "see why the same rupee margin is two different percentages"),
    ],
    "blog-inventory-turnover-ratio-explained": [
        ("/inventory-turnover-ratio", "Inventory Turnover Ratio",
         "put your own cost of goods sold and average stock into the ratio this post explains"),
        ("/working-capital", "Working Capital",
         "see how much cash your stock is holding up at any one time"),
    ],
    "blog-cash-conversion-cycle-explained": [
        ("/cash-conversion-cycle", "Cash Conversion Cycle",
         "measure the days your money stays locked up, from stock to payment"),
        ("/working-capital", "Working Capital",
         "see how much cash your stock and unpaid invoices are holding up"),
    ],
    "blog-msme-loan-eligibility": [
        ("/debt-service-coverage-ratio-dscr", "Debt Service Coverage Ratio (DSCR)",
         "check whether your earnings cover the loan instalment a bank is judging you on"),
        ("/working-capital", "Working Capital",
         "see how much cash your stock and unpaid invoices leave you to run on"),
    ],
    "blog-msme-loan-for-women": [
        ("/loan-emi-calculator", "Loan EMI Calculator",
         "turn the amount, rate and tenure a lender quotes into the monthly instalment you will actually pay"),
        ("/debt-service-coverage-ratio-dscr", "Debt Service Coverage Ratio (DSCR)",
         "check whether the unit's profit covers the instalment before you sign"),
    ],
    "blog-msme-loan-application": [
        ("/loan-emi-calculator", "Loan EMI Calculator",
         "turn the amount, rate and tenure you are applying for into the monthly instalment"),
        ("/working-capital", "Working Capital",
         "see how much cash the business needs to run while the loan is being repaid"),
    ],
    "blog-revenue-per-employee-explained": [
        ("/employee-cost-ctc-calculator", "Employee Cost (CTC)",
         "see what each person on the team really costs the business"),
        ("/employee-utilization-rate", "Employee Utilization Rate",
         "measure how much of each person's time is billable output"),
    ],
    "blog-hsn-code-for-online-sellers": [
        ("/gst-calculator", "GST Calculator",
         "split any price into the base amount and the CGST and SGST on it"),
        ("/marketplace-fee-calculator", "Marketplace Fee Calculator",
         "see what a platform commission leaves you after the sale"),
        ("/import-duty-and-customs-calculator", "Import Duty & Customs",
         "add the customs duty and IGST the same code drives at the border"),
    ],
    "blog-roas-explained": [
        ("/return-on-ad-spend-roas", "Return on Ad Spend (ROAS)",
         "put your own revenue and ad spend into the ratio this post explains"),
        ("/break-even-ad-spend", "Break-Even Ad Spend",
         "find the ad spend your profit can carry before the campaign loses money"),
    ],
    "blog-employee-utilization-rate-explained": [
        ("/employee-utilization-rate", "Employee Utilization Rate",
         "put your own billable and available hours into the ratio this post explains"),
        ("/freelancer-hourly-rate", "Freelancer Hourly Rate",
         "turn your target income and billable hours into the rate you must charge"),
    ],
    "blog-why-profitable-shop-runs-out-of-cash": [
        ("/working-capital", "Working Capital",
         "see how much cash your stock and unpaid invoices are holding up"),
        ("/cash-conversion-cycle", "Cash Conversion Cycle",
         "measure the days your money stays locked up, from stock to payment"),
    ],
    "blog-cagr-explained": [
        ("/cagr-compound-annual-growth-rate", "CAGR",
         "get the one steady yearly rate from your own start and end figures"),
        ("/month-on-month-year-on-year-growth", "Month-on-Month / Year-on-Year Growth",
         "see how one month compares with the last, before you smooth it into a yearly rate"),
    ],
    "blog-reverse-pricing-explained": [
        ("/mrp-reverse-calculator", "MRP Reverse",
         "work back from your selling price to the cost the item has to come in at"),
        ("/markup-vs-margin", "Markup vs Margin",
         "see why the same rupee figure is two different percentages"),
    ],
    "blog-grocery-store-profit-margin": [
        ("/break-even-point", "Break-Even Point",
         "find the baskets a month that cover the shop's rent and fixed costs"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin on a single sale from its price and cost"),
        ("/net-profit-margin", "Net Profit Margin",
         "see what is left after the rent, the bills and the spoilage"),
    ],
    "blog-coffee-shop-profit-margin": [
        ("/break-even-point", "Break-Even Point",
         "find the cups a month that cover the shop's rent and fixed costs"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin on a single cup from its price and cost"),
    ],
    "blog-landed-cost-meaning": [
        ("/landed-cost-calculator", "Landed Cost",
         "roll product, freight, insurance and duty into one true cost per unit"),
        ("/import-duty-and-customs-calculator", "Import Duty & Customs",
         "add customs duty and IGST to your own order value"),
    ],
    "blog-import-duty-explained": [
        ("/import-duty-and-customs-calculator", "Import Duty & Customs",
         "add customs duty and IGST to your own order value"),
        ("/landed-cost-calculator", "Landed Cost",
         "roll every cost up into the real price of the goods"),
    ],
    "blog-what-is-ebitda": [
        ("/ebitda-and-margin", "EBITDA & Margin",
         "enter your revenue, cost of goods and operating expenses"),
        ("/net-profit-margin", "Net Profit Margin",
         "see what is left after interest and tax"),
    ],
    "blog-ltv-cac-ratio-explained": [
        ("/ltv-cac-ratio", "LTV:CAC Ratio",
         "put your own numbers into the ratio this post explains"),
        ("/customer-acquisition-cost-cac", "Customer Acquisition Cost",
         "work out what one customer really costs you"),
        ("/customer-lifetime-value-ltv", "Customer Lifetime Value",
         "build the LTV figure from your own order value and churn"),
    ],
    "blog-startup-valuation-explained": [
        ("/implied-valuation", "Implied Valuation",
         "turn an offer and a stake into a company value"),
        ("/pre-money-and-post-money-valuation", "Pre-Money & Post-Money",
         "see how a round splits into before and after"),
        ("/revenue-multiple", "Revenue Multiple",
         "compare your valuation with your revenue"),
    ],
    "blog-burn-rate-runway-guide": [
        ("/burn-rate-and-runway", "Burn Rate & Runway",
         "work out how many months your cash still buys"),
        ("/run-rate", "Run Rate",
         "scale a single month to a year"),
    ],
    "blog-marketplace-fees-explained": [
        ("/marketplace-fee-calculator", "Marketplace Fee Calculator",
         "see what a platform commission leaves you"),
        ("/cod-and-rto-loss-calculator", "COD & RTO Loss",
         "price the returns that eat an online seller's margin"),
    ],
    "blog-markup-vs-margin-explained": [
        ("/markup-vs-margin", "Markup vs Margin",
         "get both figures from your cost and selling price"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "see what is left after the direct cost of the sale"),
    ],
    "blog-break-even-point-explained": [
        ("/break-even-point", "Break-Even Point",
         "find the sales level where your profit is zero"),
        ("/contribution-margin", "Contribution Margin",
         "work out how much each sale adds towards fixed costs"),
    ],
    "blog-pharma-distributor-margin-explained": [
        ("/distributor-and-retailer-margin", "Distributor & Retailer Margin",
         "split an MRP into the stockist, retailer and manufacturer prices"),
        ("/mrp-reverse-calculator", "MRP Reverse",
         "work back from an MRP to the cost the pack has to come in at"),
        ("/markup-vs-margin", "Markup vs Margin",
         "see why the same rupee figure is two different percentages"),
    ],
    "blog-discount-impact-on-profit-explained": [
        ("/discount-impact-on-profit", "Discount Impact on Profit",
         "see what a discount leaves of your profit before you announce it"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin the discount is eating into"),
        ("/break-even-point", "Break-Even Point",
         "find how many extra sales a discount forces you to make"),
    ],
    "blog-boutique-profit-margin-explained": [
        ("/break-even-point", "Break-Even Point",
         "find the pieces you must sell to cover the shop's fixed costs"),
        ("/gross-profit-and-margin", "Gross Profit & Margin",
         "get the margin on a single piece from its price and cost"),
        ("/contribution-margin", "Contribution Margin",
         "see how much each piece adds towards the rent"),
    ],
    "blog-arpu-average-revenue-per-user": [
        ("/arpu-mrr-and-arr", "ARPU, MRR & ARR",
         "put your own revenue and user count into the ARPU formula"),
        ("/customer-lifetime-value-ltv", "Customer Lifetime Value",
         "turn a monthly ARPU into what one user is worth over their whole life"),
        ("/churn-rate", "Churn Rate",
         "measure how fast users leave, which caps what ARPU can earn you"),
    ],
    "blog-franchise-roi-explained": [
        ("/franchise-store-roi", "Franchise / Store ROI",
         "put your own sales, running costs and opening cost into the outlet's return"),
        ("/return-on-investment-roi", "Return on Investment (ROI)",
         "turn any profit and investment into a yearly percentage"),
    ],
    "blog-ctc-vs-in-hand-salary": [
        ("/employee-cost-ctc-calculator", "Employee Cost (CTC)",
         "add employer PF and benefits to a gross salary to see the real monthly cost"),
        ("/salary-take-home-estimator", "Salary Take-Home Estimator",
         "turn an annual CTC into the monthly in-hand pay after deductions"),
    ],
}

BACKLINK_MARKER = "<!-- tool-blog -->"


def blog_section(rows: list[tuple[str, str, str]]) -> str:
    items = "".join(
        f'<li><a href="{url}">{name}</a> — {why}.</li>' for url, name, why in rows
    )
    return (
        MARKER
        + '<section class="related-tools blog-tools"><h2>Run the numbers</h2>'
        + "<p>This post explains the idea. These free calculators do the "
        + "arithmetic on your own figures, right in your browser.</p>"
        + f'<ul class="related-list">{items}</ul></section>'
    )


# Words that carry no topic, reused to score a post against a calculator name.
STOP = {
    "blog", "guide", "explained", "explain", "what", "is", "the", "and", "for",
    "of", "to", "in", "on", "a", "an", "how", "why", "your", "you", "with",
    "calculator", "calculation", "calculate", "simple", "first", "time",
    "founders", "founder", "small", "business", "businesses", "india", "indian",
    "vs", "versus", "point", "full", "form", "free", "run", "numbers",
}

# Used when a post's title matches no calculator name: the tools a visitor to
# a small-business finance site is most likely to want next.
DEFAULT_TOOLS = [
    ("/percentage-calculator", "Percentage Calculator"),
    ("/gross-profit-and-margin", "Gross Profit & Margin"),
    ("/break-even-point", "Break-Even Point"),
]


def tools_for_post(slug: str, title: str, slugs: dict[str, str],
                   names: dict[str, str]) -> list[tuple[str, str, str]]:
    """Curated links when the post is in MAP, otherwise the closest tools.

    The daily guide run writes a new post without touching this file, so a
    hand-written map alone would leave every future post with no calculator
    links. This falls back to scoring the post title against the calculator
    names, and then to the category defaults, so the section always exists.
    """
    if slug in MAP:
        return MAP[slug]

    words = {w for w in re.split(r"[^a-z0-9]+", f"{slug} {title}".lower())
             if w and w not in STOP and len(w) > 2}
    scored = []
    for cid, name in names.items():
        name_words = {w for w in re.split(r"[^a-z0-9]+", name.lower()) if w}
        hits = len(words & name_words)
        if hits:
            scored.append((hits, cid))
    scored.sort(key=lambda x: (-x[0], x[1]))
    picks = [cid for _h, cid in scored[:3]]
    if len(picks) < 2:
        return [
            (url, name, "put your own numbers through this calculation")
            for url, name in DEFAULT_TOOLS
        ]
    return [
        (f"/{slugs[cid]}", names[cid],
         "put your own numbers through this calculation")
        for cid in picks
    ]


def clean_url(slug: str) -> str:
    """The public path for a post file.

    The post file is `blog-what-is-ebitda.html` but the site serves it at
    `/what-is-ebitda` (next.config.mjs redirects the `/site/blog-*.html` form,
    and url-map.json holds the clean path). Using the file stem directly
    produced 16 dead links - every one of them a 404 - so the mapping is read
    from url-map.json rather than guessed.
    """
    return URL_MAP.get(f"/{slug}.html") or f"/{slug.removeprefix('blog-')}"


def post_title(text: str) -> str:
    m = re.search(r'<div class="page-hero">.*?<h1>(.*?)</h1>', text, re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def main() -> None:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from gen_tool_pages import build_slugs, DATA

    slugs = build_slugs(DATA["calcs"])
    names = {c["id"]: c["name"] for c in DATA["calcs"]}
    changed_posts = 0
    by_tool: dict[str, list[tuple[str, str]]] = {}

    for page in sorted(SITE.glob("blog-*.html")):
        slug = page.stem
        text = page.read_text(encoding="utf-8")
        title = post_title(text)
        rows = tools_for_post(slug, title, slugs, names)
        if not rows:
            print(f"skip (no tools matched): {slug}")
            continue
        for url, _name, _why in rows:
            by_tool.setdefault(url, []).append((slug, title))
        if MARKER in text:
            # The marker only proves a section exists, not that it names the
            # right calculators. The scaffolder used to stamp the reference
            # post's section into every new page, so a post could ship with
            # another post's links. Rebuild the section when its links differ
            # from the ones this post should carry.
            m = re.search(
                re.escape(MARKER)
                + r'\s*<section class="related-tools blog-tools">.*?</section>',
                text,
                re.S,
            )
            if m and re.findall(r'href="([^"]+)"', m.group(0)) != [u for u, _n, _w in rows]:
                text = text[: m.start()] + blog_section(rows) + text[m.end() :]
                page.write_text(text, encoding="utf-8")
                changed_posts += 1
            continue
        anchor = '<footer class="site-footer">'
        idx = text.find(anchor)
        if idx == -1:
            print(f"skip (no footer anchor): {slug}")
            continue
        cut = text.rfind("</div></div>", 0, idx)
        if cut == -1:
            cut = idx
        text = text[:cut] + blog_section(rows) + text[cut:]
        page.write_text(text, encoding="utf-8")
        changed_posts += 1

    changed_tools = 0
    for url, posts in by_tool.items():
        page = TOOLS / f"{url.lstrip('/')}.html"
        if not page.exists():
            continue
        text = page.read_text(encoding="utf-8")
        items = "".join(
            f'<li><a href="{clean_url(slug)}">{title}</a> — the guide behind '
            f"this calculator.</li>"
            for slug, title in posts
        )
        if BACKLINK_MARKER in text:
            # The section already exists, so a new guide has to be merged into
            # it; skipping outright would leave every later post with a
            # one-way link. Only the missing guides are appended.
            m = re.search(
                re.escape(BACKLINK_MARKER) + r".*?<ul class=\"related-list\">(.*?)</ul>",
                text, re.S)
            if not m:
                continue
            have = set(re.findall(r'href="([^"]+)"', m.group(1)))
            extra = "".join(
                f'<li><a href="{clean_url(slug)}">{title}</a> — the guide '
                f"behind this calculator.</li>"
                for slug, title in posts if clean_url(slug) not in have
            )
            if not extra:
                continue
            text = text[: m.end(1)] + extra + text[m.end(1) :]
            page.write_text(text, encoding="utf-8")
            changed_tools += 1
            continue
        section = (
            BACKLINK_MARKER
            + '<section class="related-tools tool-blog"><h2>Read the guide</h2>'
            + f'<ul class="related-list">{items}</ul></section>'
        )
        anchor = '<nav class="tool-nav">'
        if anchor in text:
            text = text.replace(anchor, section + anchor, 1)
        else:
            text = text.replace('<footer class="site-footer">',
                                section + '<footer class="site-footer">', 1)
        page.write_text(text, encoding="utf-8")
        changed_tools += 1

    total_posts = len(list(SITE.glob("blog-*.html")))
    print(f"blog posts linked: {changed_posts}/{total_posts}")
    print(f"calculator pages back-linked: {changed_tools}")


if __name__ == "__main__":
    main()
