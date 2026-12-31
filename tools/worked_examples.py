#!/usr/bin/env python3
"""Evaluate every calculator with realistic inputs and print the results.

The tool pages carry a worked example, and it has to agree with what the page
actually computes. Rather than hand-copy numbers, this runs the real COMPUTE
function out of tools/calcs.json through node and prints the rows.

Usage:
    python3 tools/worked_examples.py            # all calculators, JSON
    python3 tools/worked_examples.py emi sip    # just these ids
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "tools" / "calcs.json").read_text(encoding="utf-8"))
RUNNER = Path(__file__).parent / "worked_examples.js"


# Calculators where the generic rules produce a silly example (a 12-month home
# loan, an 18% FD). Each entry lists the exact inputs a person would type.
OVERRIDES: dict[str, dict[str, str]] = {
    # Round, easy-to-follow numbers. The point of an example is that a reader
    # can check the arithmetic in their head, so avoid anything that needs a
    # calculator to follow.
    # The generic loan page demonstrates a car loan; the home loan page below
    # demonstrates a mortgage. Identical example rows on both made the two pages
    # read as the same calculator.
    "emi": {"p": "800000", "r": "9", "m": "60"},
    "homeemi": {"loan": "3000000", "rate": "8", "years": "20"},
    "compint": {"p": "50000", "r": "12", "t": "10", "n": "4"},
    "simpleint": {"p": "100000", "r": "10", "t": "5"},
    "sip": {"monthly": "10000", "rate": "12", "years": "10"},
    "ppf": {"annual": "100000", "rate": "7", "years": "15"},
    "fd": {"principal": "100000", "rate": "7", "years": "5", "frequency": "1"},
    "rd": {"monthly": "5000", "rate": "7", "months": "24"},
    "nps": {"monthly": "5000", "rate": "10", "years": "20"},
    "epf": {"employee": "5000", "employer": "5000", "rate": "8", "years": "20"},
    "gratuity": {"salary": "50000", "years": "10"},
    # ₹6,000 LTV against a ₹2,000 CAC is exactly 3 : 1, and a ₹1,00,000 machine
    # with ₹20,000 salvage over 8 years is ₹10,000 a year - both checkable in the head.
    "ltvcac": {"ltv": "6000", "cac": "2000"},
    "depreciation": {"cost": "100000", "salvage": "20000", "life": "8"},
    "incometax": {"income": "1000000", "deductions": "100000"},
    "hra": {"hra": "20000", "rent": "20000", "salary": "60000", "metro": "1"},
    # `ded` is a percentage field; 100000 read as 100000% and the page shipped a
    # negative in-hand figure (₹-1,19,88,00,000 a year).
    "takehome": {"ctc": "1200000", "ded": "12"},
    "gst": {"amt": "10000", "rate": "18"},
    # ₹10,000 of market, ₹6,000 sold — 60%, checkable in your head.
    "marketplace": {"sp": "10000", "comm": "10", "ship": "500", "other": "500"},
    "landed": {"mfg": "500", "pack": "50", "ship": "100", "other": "50"},
    "codrto": {"orders": "1000", "rto": "20", "lossper": "200"},
    "discountimpact": {"sp": "1000", "cp": "700", "disc": "10"},
    "mrpreverse": {"mrp": "1000", "retmargin": "20", "distmargin": "10"},
    "distmargin": {"mfg": "500", "dist": "600", "mrp": "1000"},
    "importduty": {"value": "100000", "duty": "20", "igst": "18"},
    "cac": {"spend": "100000", "cust": "200"},
    "ltv": {"aov": "1000", "freq": "4", "life": "3", "gm": "50"},
    "aov": {"rev": "100000", "orders": "200"},
    "roas": {"rev": "100000", "spend": "20000"},
    "saas": {"mrev": "100000", "users": "200"},
    "burn": {"cash": "1000000", "burn": "100000"},
    "runrate": {"lm": "100000"},
    "breakeven": {"fixed": "100000", "sp": "1000", "vc": "600"},
    "roi": {"profit": "100000", "inv": "1000000"},
    # Both margin pages took the generic ladder and shipped the same ₹4.5 lakh /
    # ₹1.8 lakh example, so the pair read as one calculator. Different revenue
    # and a different story: 7% net on ₹8 lakh against 12% operating on ₹5 lakh.
    "netmargin": {"rev": "800000", "np": "56000"},
    "opmargin": {"rev": "500000", "ebit": "60000"},
    # "Monthly revenue" and "Monthly profit" match the generic "month" rule and
    # became 24, so both pages shipped a payback of 104,166 / 18,750 months.
    "payback": {"cac": "6000", "mrev": "3000", "gm": "40"},
    "franchise": {"inv": "1000000", "mprofit": "50000"},
    "impval": {"amt": "1000000", "eq": "10"},
    "prepost": {"pre": "9000000", "amt": "1000000"},
    "dilution": {"before": "100", "offered": "10"},
    "bmi": {"weight": "70", "height": "175"},
    "savegoal": {"goal": "1000000", "have": "100000", "monthly": "10000"},
    # The generic ladder gave start=end=new=12, so the page shipped a 0% retention
    # / 100% churn example — the opposite of the guide's own 90/10 illustration.
    "retention": {"start": "1000", "end": "1000", "new": "100"},
    # Generic 450000/180000/95000 read like a placeholder order; the guide's
    # 20%-margin agency account is what the page is actually arguing about.
    "clientprofit": {"fee": "200000", "delivery": "130000", "overhead": "30000"},
    # 1 crore market, 10% reachable, 10% winnable — round at every step.
    "tam": {"tam": "10000000", "sampct": "10", "sompct": "10"},
    "numwords": {"n": "100000"},
    "rentalyield": {"rent": "20000", "price": "5000000"},
    "stampduty": {"value": "5000000", "stamp": "6", "registration": "1"},
    "downpayment": {"price": "5000000", "ltv": "80"},
    "propertyvalue": {"area": "1000", "rate": "5000"},
    "propertyroi": {"purchase": "5000000", "sale": "6000000", "rent": "240000", "years": "5"},
    "ctc": {"gross": "50000", "pf": "1800", "benefits": "2000"},
    "freelance": {"income": "100000", "hours": "5", "weeks": "4"},
    # Market share is the example the user asked for: 10,000 in the market,
    # 6,000 sold, so 60%.
    "marketshare": {"market": "10000", "sold": "6000"},
    # Two different names, so the pairing tools do not compare Rahul with Rahul.
    "lovefun": {"name1": "Rahul", "name2": "Priya"},
    "compatibility": {"name1": "Rahul", "name2": "Priya"},
    "babyname": {"name": "Aarav"},
    "numerology": {"name": "Aarav", "dob": "2019-08-14"},
    "agefun": {"dob": "1995-06-15"},
    "zodiac": {"dob": "1992-11-30"},
    "rashi": {"dob": "1995-06-15"},
    "luckynumber": {"dob": "1995-06-15"},
    "daysbetween": {"start": "2026-04-01", "end": "2026-10-21"},
    # The generic rules read "yearly" as a number of years and "yearly
    # revenue" as 5, so the yearly-figure tools carry their own example.
    "dscr": {"noi": "1800000", "debt": "1200000"},
    "wacc": {"eq": "9000000", "debt": "3000000", "re": "18", "rd": "12", "tax": "25"},
    "invturn": {"cogs": "4800000", "inv": "800000"},
    "revperemp": {"revenue": "12000000", "emp": "12"},
    # Without this, "COGS (yearly)" hits the "year" rule above and becomes 5,
    # so the page shipped "3,90,55,000 days". Round figures that resolve to
    # 60 inventory, 45 receivable and 30 payable days - the copy quotes them.
    "ccc": {"inv": "600000", "cogs": "3650000", "recv": "900000",
            "rev": "7300000", "pay": "300000", "purch": "3650000"},
    "wc": {"ca": "900000", "cl": "600000"},
    # The generic "clients"/"hours" rule made both examples 12 and 12, so the
    # pages shipped a 100% churn and a 100% utilization - the copy quotes 5% and
    # 75%, so the examples have to agree with it.
    "churn": {"lost": "6", "start": "120"},
    "utilization": {"billable": "480", "available": "640"},
    # The generic rules gave brokerage an 18% commission on ₹4.5 lakh (₹81,000 -
    # no agent charges 18%) and gave CPC-to-CPA a ₹4.5 lakh click at 18%, which
    # returns a ₹25 lakh customer. Both pages quoted the copy's own figures, so
    # the example had to agree: 1% on a ₹50 lakh flat, ₹20 a click at 4%.
    "brokerage": {"amount": "5000000", "rate": "1"},
    "cpcpa": {"cpc": "20", "rate": "4"},
    # The generic rules put 12 in Clicks, Leads and Conversions, so both of these
    # pages shipped a 100% conversion rate and three identical stage costs. The
    # copy quotes one month of spend split across a real funnel (₹20 a click,
    # ₹200 a lead, ₹2,000 a sale) and a ₹200 CPM that clears at ₹10 a click.
    "funnel": {"spend": "50000", "clicks": "2500", "leads": "250", "conv": "25"},
    "cpmcpc": {"cpm": "200", "impressions": "50000", "clicks": "1000"},
    # The generic rupee ladder gave the ask a ₹4.5 lakh cheque against a ₹1.8
    # lakh valuation - a 250% equity offer - and the exit an ₹81,000 payout that
    # disagreed with the guide's own ₹4.5 crore example. Both now match the copy.
    "ask": {"need": "4500000", "yourval": "18000000"},
    "exitcalc": {"eq": "18", "exitval": "45000000"},
    # The generic ladder gave both of these a ₹4.5 lakh cheque and ₹1.8 lakh of
    # revenue, so MOIC shipped "0.40x / -16.7%" as its realistic example (a deal
    # that lost 60%) and royalty showed an 18% royalty on ₹1.8 lakh revenue,
    # repaying a ₹45 lakh cheque in 13.9 years. Both now match the figures the
    # guide quotes: 3x over 5 years, and 5% of ₹1.8 crore against ₹45 lakh.
    "moicirr": {"inv": "1000000", "exit": "3000000", "years": "5"},
    "royalty": {"amt": "4500000", "roy": "5", "rev": "18000000"},
}


def realistic_inputs(calc: dict) -> dict[str, str]:
    """A believable set of numbers for one calculator.

    Amounts are in rupees and stay in the range a small Indian business would
    actually type, so the example reads like a real order rather than a
    round-number placeholder.
    """
    if calc["id"] in OVERRIDES:
        return dict(OVERRIDES[calc["id"]])
    out: dict[str, str] = {}
    rupees = ["450000", "180000", "95000", "60000"]
    i = 0
    for inp in calc["inputs"]:
        key = inp["k"].lower()
        label = inp["l"].lower()
        hay = key + " " + label
        kind = inp.get("type", "number")
        unit = inp.get("u", "")
        if kind == "date":
            out[inp["k"]] = "1995-06-15"
        elif kind == "text":
            out[inp["k"]] = "Rahul"
        elif "%" in unit or any(w in hay for w in ("pct", "percent", "rate", "interest", "margin", "roi", "disc", "comm", "rto", "tax")):
            out[inp["k"]] = "18"
        elif any(w in hay for w in ("month", "tenure", "period")):
            out[inp["k"]] = "24"
        elif any(w in hay for w in ("year", "yr")):
            out[inp["k"]] = "5"
        elif key in ("people", "cust", "clients", "users", "orders", "clicks", "leads", "conversions", "hours", "available", "billable", "start", "end", "new", "lost", "freq", "life", "frequency", "n"):
            out[inp["k"]] = "12"
        elif unit == "₹":
            out[inp["k"]] = rupees[i % len(rupees)]
            i += 1
        else:
            out[inp["k"]] = "12"
    return out


def evaluate(ids: list[str] | None) -> dict:
    calcs = DATA["calcs"]
    if ids:
        calcs = [c for c in calcs if c["id"] in ids]
    req = {c["id"]: {"inputs": realistic_inputs(c)} for c in calcs}
    proc = subprocess.run(
        ["node", str(RUNNER)], input=json.dumps(req), capture_output=True,
        text=True, cwd=str(ROOT), timeout=120,
    )
    if proc.returncode != 0:
        raise SystemExit(f"node failed: {proc.stderr[:400]}")
    return json.loads(proc.stdout)


def main() -> None:
    ids = sys.argv[1:] or None
    print(json.dumps(evaluate(ids), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
