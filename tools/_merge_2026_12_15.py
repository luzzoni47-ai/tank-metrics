#!/usr/bin/env python3
"""One-off merge: real per-tool copy for the two worst calculators (2026-12-15).

Adds/overwrites `brokerage` and `cpcpa` in both guide files, with an authored
FAQ override, worked-example framing and (in worked_examples.py) realistic
example inputs. Deleted after the run.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"

EN = {
    "brokerage": {
        "what": (
            "Brokerage / Agent Commission answers the one cost in a property deal that is "
            "paid to a person rather than to the government: how much cash goes to the agent "
            "who put the buyer and the seller together. Enter the Transaction Amount — the "
            "price actually agreed for the sale, or the rent for a rental — and the Commission "
            "Rate the agent quoted, and it returns the single rupee figure you write on that "
            "cheque. A ₹50,00,000 flat at 1% is ₹50,000, and the same flat at the 2% some "
            "agents open with is ₹1,00,000.\n\n"
            "The tool is one multiplication on purpose, because India has no statutory "
            "brokerage rate. Nothing in law fixes 1% or 2%; the figure is whatever you agreed "
            "before the agent made the introduction, and it moves with the city, the property "
            "value and how hard the flat was to sell. That is why the rate is a field here "
            "instead of a rule, and why the comparison worth making is the agent's first quote "
            "against the rate you finally signed — on a large ticket the gap between the two is "
            "the biggest single saving in the transaction."
        ),
        "formula": (
            "Brokerage = Transaction Amount × Commission Rate ÷ 100. On a sale, put the full "
            "agreed price in Transaction Amount and the percentage in Commission Rate: "
            "₹50,00,000 at 1% returns ₹50,000, and 2% returns ₹1,00,000. On a rental the "
            "convention is one month's rent, so enter the annual rent and 8.33% (one month in "
            "twelve) — ₹3,00,000 a year returns ₹24,990, which is that one-month figure rounded. "
            "The result is the agent's commission only: a GST-registered agent bills 18% GST on "
            "top, so ₹50,000 of brokerage reaches you as a ₹59,000 invoice."
        ),
        "when": [
            "An agent has quoted a percentage and you want the rupee figure in front of you "
            "before you agree to it.",
            "You are renting and want to check the one-month ask against the same flat priced "
            "on an annual-rent basis.",
            "Two agents are quoting different rates on the same property and you want the gap "
            "in rupees rather than in percentage points.",
        ],
        "mistakes": [
            "Entering the home loan amount instead of the sale price. Brokerage is charged on "
            "the transaction value the agent negotiated, and the bank's sanctioned amount is a "
            "different number that usually includes nothing of the fee.",
            "Planning to fold the brokerage into the loan. Lenders fund the property, not the "
            "agent, so the fee is cash on the day of the deal alongside stamp duty and "
            "registration.",
            "Reading one month's rent as one month from each side. The rental convention is one "
            "month in total; who pays it, or whether landlord and tenant split it, is a clause "
            "you negotiate, not a second charge.",
        ],
        "faq": [
            [
                "Is property brokerage a fixed rate in India?",
                "No. Nothing fixes it at 1% or 2%. It is negotiated before the agent makes the "
                "introduction and varies by city and by property value, and high-value deals "
                "usually negotiate the percentage down — which is why the rate is an input here "
                "rather than a rule.",
            ],
            [
                "Who pays the brokerage on a rental?",
                "The one-month convention is a total, not a charge per side. Whether the "
                "landlord, the tenant or both share it is set in the agreement; this calculator "
                "returns the fee itself, so enter the amount the agent is actually charging.",
            ],
            [
                "Is GST charged on brokerage?",
                "Yes. A GST-registered property agent bills 18% GST on the commission, so a "
                "₹50,000 brokerage carries ₹9,000 of GST and the invoice total is ₹59,000. The "
                "figure this tool returns is the commission before GST.",
            ],
            [
                "Can brokerage be added to the home loan?",
                "No. Lenders fund the property and not the agent's fee, so brokerage is paid in "
                "cash at the deal. Budget for it next to stamp duty and registration, not next "
                "to the down payment.",
            ],
        ],
        "intro": "A ₹50,00,000 flat at the 1% rate a metro agent typically quotes.",
        "outro": (
            "Change the rate to 2% and the same flat pays ₹1,00,000 — the whole negotiation, "
            "sitting in one field."
        ),
    },
    "cpcpa": {
        "what": (
            "CPC to CPA Converter turns the price of a click into the price of a customer. It "
            "takes the two numbers an ad platform already reports — Cost Per Click from the "
            "campaign and Conversion Rate from the landing page — and divides the first by the "
            "second to give CPA, the cost per acquisition. ₹20 a click that converts 4 times in "
            "100 costs ₹500 a customer; the same ₹20 at 2% costs ₹1,000, with no change to the "
            "ad, the audience or the bid.\n\n"
            "The decision it settles is the bid ceiling. Once you know what a customer is "
            "allowed to cost, this is the arithmetic that says what a click is allowed to cost, "
            "and that is the number to type into the bid field instead of guessing at it. It "
            "stops at the first acquisition: repeat orders, margin and lifetime value sit "
            "outside it, so a ₹500 CPA is only good news if one customer is worth more than "
            "₹500 to you over the whole relationship."
        ),
        "formula": (
            "CPA = Cost Per Click ÷ (Conversion Rate ÷ 100). ₹20 a click at 4% is ₹20 ÷ 0.04 = "
            "₹500. Read it backwards to set a bid: Maximum CPC = Target CPA × (Conversion Rate "
            "÷ 100), so a ₹300 target at 3% allows ₹9 a click. The tool shows an em dash while "
            "Conversion Rate is zero, because nothing divides by zero — a zero conversion rate "
            "is a tracking gap or a brand-new campaign, not a free customer."
        ),
        "when": [
            "You have a campaign's CPC and its conversion rate and want the real cost of a "
            "customer before you raise the budget.",
            "You know the most a customer can cost you and need the maximum bid that still "
            "clears it.",
            "You are choosing between buying more traffic and rebuilding the landing page, and "
            "want both options quoted in the same unit.",
        ],
        "mistakes": [
            "Comparing a CPA that counts form fills with a CPA that counts paid orders. Same "
            "word, different event, and the cheaper-looking channel is usually the one counting "
            "the weaker action.",
            "Optimising the ad when the landing page is losing the sale. The conversion rate is "
            "the denominator here and it usually moves further than the CPC does.",
            "Using one blended conversion rate across mobile and desktop traffic that behave "
            "nothing alike, then wondering why the CPA never arrives.",
        ],
        "faq": [
            [
                "What is the difference between CPC and CPA?",
                "CPC is what a visit costs; CPA is what a customer costs. Every click is paid "
                "for whether it converts or not, so CPA is always the larger number — the CPC "
                "divided by the share of clicks that turned into the action you count.",
            ],
            [
                "How do I turn a target CPA into a bid?",
                "Divide: Maximum CPC = Target CPA × Conversion Rate. At a ₹300 target and a 3% "
                "conversion rate the bid ceiling is ₹9. Raise the conversion rate and the same "
                "target supports a higher bid, which is how a better landing page wins auctions "
                "it used to lose.",
            ],
            [
                "Why does the converter show a dash instead of a number?",
                "Because Conversion Rate is zero. Nothing divides by zero, and a zero "
                "conversion rate is a tracking problem or a brand-new campaign — not a CPA of "
                "zero.",
            ],
            [
                "Does CPA include my fixed costs?",
                "No. It is media cost per acquisition only: ad spend divided by conversions. "
                "Salaries, tools and creative production are not in it, so compare the CPA "
                "against contribution margin per customer and not against revenue.",
            ],
        ],
        "intro": "₹20 a click at a 4% conversion rate, a normal paid-search campaign for a mid-priced product.",
        "outro": (
            "Drop the conversion rate to 2% and the same click costs ₹1,000 a customer; the ad "
            "did not change, the landing page did."
        ),
    },
}

HI = {
    "brokerage": {
        "what": (
            "Brokerage / Agent Commission property deal ki woh ek cost nikalta hai jo kisi "
            "aadmi ko jaati hai, sarkar ko nahi: jo agent buyer aur seller ko milaya, usko "
            "kitna cash milega. Transaction Amount mein wahi price daalo jo sale par tay hui, "
            "ya rental par kiraya, aur Commission Rate mein agent ka quote kiya percentage — "
            "tool ek hi rupee figure deta hai, wahi jo cheque par likhta hai. ₹50,00,000 ka "
            "flat 1% par ₹50,000, aur wahi flat 2% par ₹1,00,000, jo kai agents shuru mein "
            "bolte hain.\n\n"
            "Tool sirf ek multiplication hai, kyunki India mein brokerage ka koi statutory rate "
            "nahi hai. Kanoon mein 1% ya 2% fix nahi hai; jo aapne agent ke introduction se "
            "pehle tay kiya wahi figure hai, aur woh sheher, property value aur flat kitna "
            "mushkil se bika, iske hisaab se badalta hai. Isliye rate yahan ek field hai, rule "
            "nahi — aur asli comparison agent ke pehle quote aur aapke final signed rate ka hai; "
            "bade deal mein yahi gap sabse badi saving hoti hai."
        ),
        "formula": (
            "Brokerage = Transaction Amount × Commission Rate ÷ 100. Sale par poora tay hua "
            "price Transaction Amount mein aur percentage Commission Rate mein: ₹50,00,000 par "
            "1% se ₹50,000, aur 2% se ₹1,00,000. Rental par convention ek mahine ka kiraya hai, "
            "toh saal ka kiraya aur 8.33% (barah mein se ek mahina) daalo — ₹3,00,000 saal ka "
            "₹24,990 deta hai, jo wahi ek mahine ka figure rounded hai. Result sirf agent ka "
            "commission hai: GST-registered agent 18% GST upar lagata hai, toh ₹50,000 ka "
            "brokerage ₹59,000 ka invoice ban jaata hai."
        ),
        "when": [
            "Agent ne percentage quote kiya hai aur maan lene se pehle rupee figure dekhna hai.",
            "Kiraye par le rahe ho aur ek mahine ki demand ko saal ke kiraye ke hisaab se "
            "check karna hai.",
            "Do agents alag rates bol rahe hain aur gap percentage points mein nahi, rupees "
            "mein chahiye.",
        ],
        "mistakes": [
            "Home loan ka amount daal dena sale price ki jagah. Brokerage us transaction value "
            "par lagta hai jo agent ne negotiate ki; bank ka sanctioned amount alag number hai.",
            "Brokerage ko loan mein add karne ka plan. Lender property fund karta hai, agent "
            "nahi, toh fee deal ke din cash jaati hai, stamp duty aur registration ke saath.",
            "Ek mahine ka kiraya dono side se maan lena. Rental convention total ek mahina hai; "
            "kaun deta hai ya landlord-tenant baantte hain, ye agreement ki clause hai, doosra "
            "charge nahi.",
        ],
        "faq": [
            [
                "Kya India mein property brokerage fixed rate hai?",
                "Nahi. 1% ya 2% kanoon se fix nahi hai. Ye agent ke introduction se pehle "
                "negotiate hota hai aur sheher aur property value ke hisaab se badalta hai; bade "
                "deal mein percentage neeche aata hai — isliye rate yahan input hai, rule nahi.",
            ],
            [
                "Rental par brokerage kaun deta hai?",
                "Ek mahine ka convention total hai, per side nahi. Landlord de, tenant de ya dono "
                "baantein, ye agreement mein tay hota hai; ye calculator fee deta hai, toh jo "
                "agent asli mein charge kar raha hai wahi amount daalo.",
            ],
            [
                "Kya brokerage par GST lagta hai?",
                "Haan. GST-registered property agent commission par 18% GST lagata hai, toh "
                "₹50,000 brokerage par ₹9,000 GST aur invoice total ₹59,000. Tool GST se pehle "
                "ka commission deta hai.",
            ],
            [
                "Kya brokerage home loan mein add ho sakta hai?",
                "Nahi. Lender property fund karta hai, agent ki fee nahi, toh brokerage deal ke "
                "din cash dena padta hai. Ise stamp duty aur registration ke saath budget karo, "
                "down payment ke saath nahi.",
            ],
        ],
        "hi_intro": "₹50,00,000 ka flat, metro agent ka usual 1% rate.",
        "hi_outro": (
            "Rate 2% kar do toh wahi flat ₹1,00,000 dega — poora negotiation ek field mein."
        ),
    },
    "cpcpa": {
        "what": (
            "CPC to CPA Converter click ke price ko customer ke price mein badalta hai. Ad "
            "platform jo do numbers pehle se batata hai — campaign ka Cost Per Click aur landing "
            "page ka Conversion Rate — wahi leta hai aur pehle ko doosre se divide karke CPA "
            "deta hai, cost per acquisition. ₹20 ka click jo 100 mein 4 baar convert karta hai, "
            "₹500 ka customer padta hai; wahi ₹20 2% par ₹1,000 ka, ad, audience ya bid badle "
            "bina.\n\n"
            "Ye tool bid ki ceiling tay karta hai. Jab pata ho customer kitne ka ho sakta hai, "
            "tab yahi ganit batata hai click kitne ka ho sakta hai — aur wahi number bid field "
            "mein daalna chahiye, andaaze se nahi. Ye pehli acquisition par rukta hai: repeat "
            "orders, margin aur lifetime value iske bahar hain, toh ₹500 ka CPA tabhi achha hai "
            "jab ek customer poore rishte mein ₹500 se zyada ka ho."
        ),
        "formula": (
            "CPA = Cost Per Click ÷ (Conversion Rate ÷ 100). ₹20 ka click 4% par ₹20 ÷ 0.04 = "
            "₹500. Ulta karke bid set karo: Maximum CPC = Target CPA × (Conversion Rate ÷ 100), "
            "toh ₹300 target 3% par ₹9 ka bid deta hai. Conversion Rate zero hone par tool em "
            "dash dikhata hai, kyunki zero se divide nahi hota — zero conversion rate tracking "
            "ki kami ya naya campaign hai, free customer nahi."
        ),
        "when": [
            "Campaign ka CPC aur conversion rate pata hai aur budget badhane se pehle customer "
            "ki asli cost chahiye.",
            "Pata hai customer maximum kitne ka ho sakta hai aur usse clear karne wala maximum "
            "bid nikalna hai.",
            "Zyaada traffic kharidna hai ya landing page dobara banana hai — dono option ek hi "
            "unit mein chahiye.",
        ],
        "mistakes": [
            "Form fill gine wale CPA ko paid order gine wale CPA se compare karna. Word ek, "
            "event alag — aur sasta dikhne wala channel aksar kamzor action ginta hai.",
            "Ad sudharna jab landing page sale gawa raha ho. Conversion rate yahan denominator "
            "hai aur CPC se zyada hilta hai.",
            "Mobile aur desktop traffic ka ek blended conversion rate use karna, jab dono bilkul "
            "alag behave karte hain, aur phir CPA na aane par hairan hona.",
        ],
        "faq": [
            [
                "CPC aur CPA mein kya farak hai?",
                "CPC ek visit ka price hai; CPA ek customer ka. Har click ka paisa jaata hai, "
                "convert ho ya nahi, isliye CPA hamesha bada number hota hai — CPC ko un clicks "
                "ke hisse se divide karo jo aapka action ban gaye.",
            ],
            [
                "Target CPA se bid kaise nikalun?",
                "Divide karo: Maximum CPC = Target CPA × Conversion Rate. ₹300 target aur 3% "
                "conversion par bid ceiling ₹9 hai. Conversion rate badhao toh wahi target zyada "
                "bid sambhalta hai — isi tarah behtar landing page woh auction jeetta hai jo "
                "pehle haara tha.",
            ],
            [
                "Converter number ki jagah dash kyun dikhata hai?",
                "Kyunki Conversion Rate zero hai. Zero se divide nahi hota, aur zero conversion "
                "rate tracking ki dikkat ya naya campaign hota hai — CPA zero nahi.",
            ],
            [
                "Kya CPA mein fixed costs aate hain?",
                "Nahi. Ye sirf media cost per acquisition hai: ad spend divided by conversions. "
                "Salary, tools aur creative kharcha isme nahi, toh CPA ko contribution margin "
                "se compare karo, revenue se nahi.",
            ],
        ],
        "hi_intro": "₹20 per click, 4% conversion rate — ek normal paid-search campaign.",
        "hi_outro": (
            "Conversion 2% kar do toh wahi click ₹1,000 ka customer; ad nahi badla, landing page "
            "badla."
        ),
    },
}


def merge(path: Path, new: dict) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    data["calcs"].update(new)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{path.name}: {len(new)} guides merged ({', '.join(new)})")


merge(TOOLS / "tool_guides.json", EN)
merge(TOOLS / "tool_guides_hinglish.json", HI)
