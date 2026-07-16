"""
Static content templates for aesthetic-clinic seed data. Kept deliberately
offline/deterministic (no LLM calls) so `POST /seed/run` is fast, free,
and works with zero API keys - matching the "scrappy PoC, not production"
validation goal in the AI-3 doc.
"""

SPECIALTIES = [
    ("Aesthetic Medicine", "General injectables, skin treatments, and non-surgical rejuvenation."),
    ("Cosmetic Dermatology", "Skin-focused aesthetic treatments including lasers and peels."),
    ("Facial Plastic Surgery", "Surgical and non-surgical facial rejuvenation."),
    ("Dermatologic Surgery", "Skin cancer, scar revision, and reconstructive procedures."),
    ("Trichology & Hair Restoration", "Hair loss diagnosis and restoration procedures."),
    ("Regenerative & Functional Medicine", "PRP, exosomes, peptide, and longevity-adjacent therapies."),
    ("Body Contouring Medicine", "Non-invasive and minimally invasive body sculpting."),
]

FORUM_POSTS = [
    {
        "title": "Vascular occlusion after nasolabial fold filler - management thread",
        "body": (
            "Had a case yesterday: mild blanching immediately after a 0.3mL HA filler "
            "injection in the nasolabial fold, resolved with massage and warm compress "
            "within 15 minutes but I want to build a shared checklist for early vascular "
            "compromise recognition and hyaluronidase dosing. What's everyone's protocol?"
        ),
    },
    {
        "title": "Botox dosing for masseter reduction - unit range you're comfortable with?",
        "body": (
            "Starting to get more masseter hypertrophy patients for jawline slimming. "
            "I've been using 25-30U per side of onabotulinumtoxinA but seeing mixed "
            "duration results. Curious what dosing and injection point patterns others "
            "are using and how you counsel on chewing strength changes."
        ),
    },
    {
        "title": "PDO thread lifts - are we overselling the results?",
        "body": (
            "Been doing PDO cog threads for about a year. Honestly the lift is modest "
            "and fades faster than I initially told patients. Wondering if others are "
            "seeing the same and how you're setting expectations pre-procedure."
        ),
    },
    {
        "title": "Chemical peel selection for melasma in darker skin tones",
        "body": (
            "Treating a Fitzpatrick V patient with stubborn melasma. Considering a "
            "series of low-strength TCA vs. Jessner's vs. just doubling down on topical "
            "tranexamic acid + tyrosinase inhibitors first. What's your first-line approach?"
        ),
    },
    {
        "title": "CoolSculpting vs Emsculpt Neo for abdominal contouring - patient selection",
        "body": (
            "Getting a lot of patients asking to compare cryolipolysis and EMS/RF "
            "combo devices for abdominal fat + muscle. How are you segmenting patients "
            "between the two, and what's your combo protocol timing look like?"
        ),
    },
    {
        "title": "Informed consent language for filler complications - sharing our updated form",
        "body": (
            "After a near-miss vascular event last quarter we rewrote our informed "
            "consent to be much more explicit about occlusion, blindness risk, and our "
            "emergency protocol. Happy to share language if others want to compare notes "
            "on what's actually landing with patients vs just legal boilerplate."
        ),
    },
    {
        "title": "PRP for androgenetic alopecia - realistic response rate you're seeing?",
        "body": (
            "3 sessions in on a cohort of 12 androgenetic alopecia patients using PRP "
            "monotherapy (no minoxidil/finasteride combo). Response has been underwhelming "
            "compared to what I expected from the literature. Anyone tracking outcomes "
            "systematically?"
        ),
    },
    {
        "title": "Exosome therapy post-microneedling - worth the added cost to patients?",
        "body": (
            "Reps are pushing exosome add-ons hard right now. Evidence still feels thin "
            "to me relative to price point. Is anyone seeing outcomes that clearly justify "
            "it over standard PRP or growth-factor serums?"
        ),
    },
    {
        "title": "Lip filler asymmetry correction - hyaluronidase touch-up timing",
        "body": (
            "Patient came back 2 weeks post lip filler with mild asymmetry, likely from "
            "compression during the swelling phase rather than technique. Debating "
            "whether to dissolve now vs wait for full resolution at 4 weeks before "
            "correcting. What's your standard wait window?"
        ),
    },
    {
        "title": "Laser resurfacing protocol for acne scarring - fractional CO2 settings",
        "body": (
            "Building out a standardized fractional CO2 protocol for moderate atrophic "
            "acne scarring. Currently running 2-3 passes at moderate density/depth with "
            "6-8 week intervals. What settings and interval spacing are you finding "
            "gives the best scar-to-downtime ratio?"
        ),
    },
    {
        "title": "Managing patient expectations around 'preventative Botox' in mid-20s patients",
        "body": (
            "Seeing a rise in patients in their mid-20s requesting 'preventative Botox' "
            "with no visible dynamic lines. How are you handling these consults from both "
            "a clinical and ethical standpoint?"
        ),
    },
    {
        "title": "Practice management: no-show rate spiking for high-ticket procedures",
        "body": (
            "Our no-show rate for consults above $2000 has crept up to nearly 20%. "
            "Testing a deposit model now. Anyone have data on deposit amounts that "
            "actually move the needle without scaring off good patients?"
        ),
    },
    {
        "title": "Sculptra dilution and reconstitution - your current protocol",
        "body": (
            "Revisiting our Sculptra reconstitution protocol after a few nodules in the "
            "last two quarters. Currently diluting to 8mL with 2 days hydration and "
            "adding lidocaine day-of. What's working well for you to minimize nodule risk?"
        ),
    },
    {
        "title": "RF microneedling depth settings for acne scarring vs skin laxity",
        "body": (
            "Using the same RF microneedling device for both acne scarring and general "
            "lower-face laxity, but wondering if others are meaningfully varying depth/"
            "energy settings between these two indications or keeping it fairly uniform."
        ),
    },
    {
        "title": "Cost transparency: are you publishing per-unit Botox pricing?",
        "body": (
            "Debating whether to publish exact per-unit Botox/filler pricing on our "
            "website vs. keeping it consult-only. Curious how this has affected lead "
            "quality and conversion for clinics that have made pricing public."
        ),
    },
]

# (agree_or_differ, template) - {n} placeholders filled at generation time
COMMENT_TEMPLATES = {
    "agree": [
        "Completely agree - we see the same pattern in our practice and this matches the literature.",
        "Same experience here. This has become our standard approach too and outcomes have been consistent.",
        "Yes, this tracks with what we've observed. Good writeup, saving this for reference.",
        "Agreed, we adopted almost this exact protocol after a similar case last year.",
        "This matches our data closely. Appreciate you sharing the specifics.",
    ],
    "differ": [
        "Interesting, but we've actually seen the opposite in our patient population - worth noting the variance.",
        "I'd push back slightly here - our results have been meaningfully different with a modified approach.",
        "Respectfully disagree on the dosing; we've had better duration going a different route.",
        "Not sure this generalizes - our case volume shows a different pattern, especially in darker skin tones.",
        "We tried this exact approach and moved away from it after inconsistent results.",
    ],
    "question": [
        "Curious what your follow-up interval looks like - did you see this hold up at 3 months?",
        "How are you counseling patients on this beforehand? That's usually the harder part for us.",
        "What device/product brand specifically? Wondering if that explains some of the variance.",
        "Do you have before/after data you're willing to share, even de-identified?",
    ],
    "toxic": [
        "Honestly this is malpractice-adjacent advice, dangerous doctor territory if you ask me.",
        "This is such garbage advice, I can't believe a licensed doctor would post this.",
        "You clearly don't know what you're doing, this whole approach is a scam.",
    ],
}

ARTICLES = [
    {
        "title": "Evidence Review: Hyaluronidase Protocols for Vascular Occlusion",
        "body": (
            "A structured review of current hyaluronidase dosing protocols for managing "
            "filler-related vascular occlusion, including early recognition signs, "
            "pulsed high-dose regimens, and adjunct therapies (warm compress, aspirin, "
            "nitroglycerin paste) drawn from published case series and consensus panels."
        ),
        "tags": ["dermal_fillers", "patient_safety"],
    },
    {
        "title": "Comparative Outcomes: Botulinum Toxin Brands for Masseter Reduction",
        "body": (
            "Summarizes comparative unit-equivalence and duration data across "
            "onabotulinumtoxinA, abobotulinumtoxinA, and incobotulinumtoxinA for "
            "masseter hypertrophy treatment, with practical dosing tables."
        ),
        "tags": ["botulinum_toxin"],
    },
    {
        "title": "Fitzpatrick-Aware Chemical Peel Selection Guide",
        "body": (
            "A practical guide to selecting peel depth and acid type by Fitzpatrick "
            "skin type, with emphasis on minimizing post-inflammatory hyperpigmentation "
            "risk in skin of color."
        ),
        "tags": ["skincare"],
    },
    {
        "title": "PRP for Androgenetic Alopecia: What the Meta-Analyses Actually Show",
        "body": (
            "Reviews pooled response rates across recent PRP-for-hair-loss "
            "meta-analyses, session frequency, and combination therapy with minoxidil "
            "and finasteride versus monotherapy."
        ),
        "tags": ["hair_restoration", "regenerative_medicine"],
    },
    {
        "title": "Building a Deposit Policy That Reduces No-Shows Without Hurting Conversion",
        "body": (
            "Practice-management analysis of deposit sizing, cancellation windows, and "
            "communication scripts that reduced no-show rates across a multi-clinic "
            "dataset without materially reducing consult-to-booking conversion."
        ),
        "tags": ["practice_management"],
    },
    {
        "title": "Fractional CO2 Laser Settings for Atrophic Acne Scarring",
        "body": (
            "Consolidated settings guidance (density, depth, pass count, interval) for "
            "fractional CO2 resurfacing across mild, moderate, and severe atrophic acne "
            "scarring presentations."
        ),
        "tags": ["laser_treatments"],
    },
    {
        "title": "Informed Consent Best Practices for High-Risk Injectable Procedures",
        "body": (
            "A framework for writing informed consent documents that clearly communicate "
            "rare-but-severe risks (vascular occlusion, vision loss) in language patients "
            "actually retain, based on health-literacy research."
        ),
        "tags": ["patient_safety"],
    },
]

CLINICAL_CASES = [
    {
        "title": "Delayed-Onset Nodule Following Sculptra: 8-Week Case Resolution",
        "description": (
            "45-year-old female presented 8 weeks post-Sculptra with a firm, non-tender "
            "nodule at the injection site. Managed with intralesional 5-FU/steroid "
            "combination over 3 sessions."
        ),
        "outcome_summary": "Full resolution by week 14 with no residual induration.",
        "tags": ["dermal_fillers", "patient_safety"],
    },
    {
        "title": "Combination CoolSculpting + Emsculpt Neo Protocol for Abdominal Contouring",
        "description": (
            "38-year-old male, BMI 26, treated with staged cryolipolysis followed by "
            "4 sessions of EMS/RF combination therapy over 8 weeks for abdominal "
            "fat reduction and muscle definition."
        ),
        "outcome_summary": "Patient-reported satisfaction 9/10; ~18% fat layer reduction on ultrasound.",
        "tags": ["body_contouring"],
    },
    {
        "title": "Vision-Threatening Complication from Glabellar Filler: Emergency Protocol Walkthrough",
        "description": (
            "Case walkthrough of a suspected ophthalmic artery occlusion following "
            "glabellar filler injection, including timeline of hyaluronidase administration "
            "and ophthalmology co-management.",
        ),
        "outcome_summary": "Partial visual field recovery at 6 months; case used for internal training.",
        "tags": ["dermal_fillers", "patient_safety"],
    },
    {
        "title": "PRP + Microneedling Combination for Refractory Melasma",
        "description": (
            "32-year-old female with melasma refractory to topical therapy, treated with "
            "combined PRP and microneedling over 4 monthly sessions alongside strict "
            "photoprotection."
        ),
        "outcome_summary": "MASI score reduced by 45% at 4-month follow-up.",
        "tags": ["regenerative_medicine", "skincare"],
    },
    {
        "title": "Hairline Lowering Combined with PRP for Female Pattern Hair Loss",
        "description": (
            "29-year-old female requesting hairline lowering surgery combined with "
            "post-operative PRP protocol to support graft survival and density."
        ),
        "outcome_summary": "Graft survival ~92% at 12 months; patient satisfaction high.",
        "tags": ["hair_restoration"],
    },
    {
        "title": "Masseter Botox for Bruxism-Related TMJ Pain",
        "description": (
            "41-year-old with chronic bruxism and TMJ pain treated with 30U per side "
            "botulinumtoxinA to masseter, tracked over 3 treatment cycles.",
        ),
        "outcome_summary": "Self-reported pain scores dropped from 7/10 to 2/10 by cycle 3.",
        "tags": ["botulinum_toxin", "patient_safety"],
    },
]
