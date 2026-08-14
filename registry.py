"""Who to opt out of, how, and how to recognise them in a mailbox.

Every entry needs a working opt-out route. An entry without one is a name on a
list you cannot act on, which is worse than no entry: it reads like progress.

`match` is a regex tested against the sender address, case-insensitively. The
patterns are deliberately domain-shaped rather than word-shaped, because a
substring like "dice" matches "prejudice" and a scan that cries wolf is a scan
people stop running.

`effort` is honest about what the opt-out costs you:
    instant  a web form, done in a minute
    email    you must send mail and wait
    id       they demand a photo ID, which is its own privacy decision
    account  you must log in or create an account to leave
"""

from __future__ import annotations

BROKERS = [
    # ---------------------------------------------------------- people search
    dict(name="Spokeo", match=r"\bspokeo\.com\b", kind="people-search",
         optout="https://www.spokeo.com/optout", effort="instant",
         note="Paste the profile URL, confirm by email."),
    dict(name="Whitepages", match=r"\bwhitepages\.com\b", kind="people-search",
         optout="https://www.whitepages.com/suppression-requests", effort="instant",
         note="Requires a phone call-back to confirm."),
    dict(name="BeenVerified", match=r"\bbeenverified\.com\b", kind="people-search",
         optout="https://www.beenverified.com/app/optout/search", effort="instant"),
    dict(name="PeopleLooker", match=r"\bpeoplelooker\.(com|zendesk\.com)\b",
         kind="people-search",
         optout="https://www.peoplelooker.com/f/optout/search", effort="instant",
         note="Same parent company as BeenVerified; opt out of both."),
    dict(name="Intelius", match=r"\bintelius\.com\b", kind="people-search",
         optout="https://www.intelius.com/opt-out", effort="instant"),
    dict(name="TruthFinder", match=r"\btruthfinder\.com\b", kind="people-search",
         optout="https://www.truthfinder.com/opt-out/", effort="instant"),
    dict(name="Instant Checkmate", match=r"\binstantcheckmate\.com\b",
         kind="people-search",
         optout="https://www.instantcheckmate.com/opt-out/", effort="instant"),
    dict(name="PeopleFinders", match=r"\bpeoplefinders\.com\b", kind="people-search",
         optout="https://www.peoplefinders.com/opt-out", effort="instant"),
    dict(name="Radaris", match=r"\bradaris\.com\b", kind="people-search",
         optout="https://radaris.com/control/privacy", effort="account",
         note="Wants an account before it will remove anything."),
    dict(name="MyLife", match=r"\bmylife\.com\b", kind="people-search",
         optout="https://www.mylife.com/ccpa/index.pubview", effort="email",
         note="Historically the most obstructive. Expect to chase it."),
    dict(name="TruePeopleSearch", match=r"\btruepeoplesearch\.com\b",
         kind="people-search",
         optout="https://www.truepeoplesearch.com/removal", effort="instant"),
    dict(name="FastPeopleSearch", match=r"\bfastpeoplesearch\.com\b",
         kind="people-search",
         optout="https://www.fastpeoplesearch.com/removal", effort="instant"),
    dict(name="ThatsThem", match=r"\bthatsthem\.com\b", kind="people-search",
         optout="https://thatsthem.com/optout", effort="instant"),
    dict(name="Nuwber", match=r"\bnuwber\.com\b", kind="people-search",
         optout="https://nuwber.com/removal/link", effort="instant"),
    dict(name="Social Catfish", match=r"\bsocialcatfish\.com\b", kind="people-search",
         optout="https://socialcatfish.com/opt-out/", effort="instant"),
    dict(name="FamilyTreeNow", match=r"\bfamilytreenow\.com\b", kind="people-search",
         optout="https://www.familytreenow.com/optout", effort="instant",
         note="Also exposes relatives. Worth doing even with no mail from them."),
    dict(name="PeekYou", match=r"\bpeekyou\.com\b", kind="people-search",
         optout="https://www.peekyou.com/about/contact/optout/", effort="instant"),
    dict(name="Clustrmaps", match=r"\bclustrmaps\.com\b", kind="people-search",
         optout="https://clustrmaps.com/bl/opt-out", effort="instant",
         note="Publishes home addresses. High priority if listed."),

    # ------------------------------------------------------ B2B contact resale
    dict(name="ZoomInfo", match=r"\bzoominfo\.com\b", kind="b2b-contact",
         optout="https://www.zoominfo.com/about/privacy-center/opt-out",
         effort="id", note="Demands ID. Decide whether that trade is worth it."),
    dict(name="RocketReach", match=r"\brocketreach\.co\b", kind="b2b-contact",
         optout="https://rocketreach.co/optout", effort="instant"),
    dict(name="Apollo.io", match=r"\bapollo\.io\b", kind="b2b-contact",
         optout="https://apollo.io/privacy-policy/remove-info", effort="instant"),
    dict(name="Lusha", match=r"\blusha\.com\b", kind="b2b-contact",
         optout="https://www.lusha.com/opt-out/", effort="instant"),
    dict(name="SignalHire", match=r"\bsignalhire\.com\b", kind="b2b-contact",
         optout="https://www.signalhire.com/privacy", effort="email"),
    dict(name="ContactOut", match=r"\bcontactout\.com\b", kind="b2b-contact",
         optout="https://contactout.com/optout", effort="instant"),
    dict(name="Seamless.AI", match=r"\bseamless\.ai\b", kind="b2b-contact",
         optout="https://seamless.ai/privacy-policy", effort="email"),

    # ------------------------------------------------- job scrapers / republish
    # These matter differently: they republish real jobs, so leaving entirely
    # can cost you real inbound. Deactivate the ALERTS, keep the account only
    # if you actually applied through them.
    dict(name="Lensa", match=r"\blensa\.com\b", kind="job-scraper",
         optout="https://lensa.com/privacy", effort="account",
         note="Creates profiles from applications made elsewhere. Delete the "
              "account, do not merely unsubscribe."),
    dict(name="PostJobFree", match=r"\bpostjobfree\.com\b", kind="job-scraper",
         optout="https://www.postjobfree.com/unsubscribe", effort="instant"),
    dict(name="ZipRecruiter", match=r"\bziprecruiter\.com\b", kind="job-scraper",
         optout="https://www.ziprecruiter.com/profile/settings", effort="account",
         note="Set the resume to private rather than deleting, if job hunting."),
    dict(name="Jobcase", match=r"\bjobcase\.com\b", kind="job-scraper",
         optout="https://www.jobcase.com/settings", effort="account"),
    dict(name="Talent.com", match=r"\btalent\.com\b", kind="job-scraper",
         optout="https://www.talent.com/unsubscribe", effort="instant"),
    dict(name="Jooble", match=r"\bjooble\.org\b", kind="job-scraper",
         optout="https://jooble.org/unsubscribe", effort="instant"),
    dict(name="Adzuna", match=r"\badzuna\.com\b", kind="job-scraper",
         optout="https://www.adzuna.com/unsubscribe", effort="instant"),
]

#: Things everyone should do once, whether or not a broker showed up in mail.
#: Ordered by value per minute spent.
BASELINE = [
    dict(name="Google Results about you",
         url="https://myactivity.google.com/results-about-you",
         why="Asks Google to drop search results exposing your phone, address "
             "or email. It does not delete the source page, it removes the "
             "route most people would actually take to find it."),
    dict(name="National Do Not Call Registry",
         url="https://www.donotcall.gov/",
         why="Free, permanent, takes a minute. Legitimate callers must honour "
             "it, which is what makes the remaining calls easy to identify as "
             "scams."),
    dict(name="DMAchoice (ANA)",
         url="https://dmachoice.thedma.org/",
         why="A few dollars for ten years. Covers the direct-marketing "
             "cooperatives that many smaller brokers buy from."),
    dict(name="Optery / DeleteMe / Incogni",
         url="https://www.optery.com/",
         why="Paid services that file removals continuously. Worth it only "
             "because brokers relist you: a one-time sweep decays within "
             "months. Optery has a free tier that at least shows you where "
             "you appear."),
    dict(name="Have I Been Pwned",
         url="https://haveibeenpwned.com/",
         why="Tells you which breach put your address in circulation. You "
             "cannot undo it, but it tells you whether to rotate a password "
             "rather than just filter mail."),
]
