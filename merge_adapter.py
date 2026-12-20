"""Merge unified ATS API -> candidates.jsonl for rank.py.
Live:  MERGE_API_KEY=.. MERGE_ACCOUNT_TOKEN=.. python merge_adapter.py out.jsonl
Mock:  python merge_adapter.py out.jsonl --mock 5000
"""
import json, os, random, sys, urllib.request
from datetime import date, timedelta

BASE = "https://api.merge.dev/api/ats/v1/candidates"
DEFAULT_YOE = 5  # ponytail: Merge has no YoE/history; flat default, parse resume attachment if ranking quality matters


def fetch():
    url = BASE + "?page_size=100"
    h = {"Authorization": f"Bearer {os.environ['MERGE_API_KEY']}",
         "X-Account-Token": os.environ["MERGE_ACCOUNT_TOKEN"]}
    while url:
        page = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h)))
        yield from page["results"]
        url = f"{BASE}?page_size=100&cursor={page['next']}" if page.get("next") else None


def to_engine(c):
    loc = (c.get("locations") or [""])[0]
    title, company = c.get("title") or "", c.get("company") or ""
    return {
        "candidate_id": c["id"],
        "profile": {"current_title": title, "current_company": company, "location": loc,
                    "country": "India" if "india" in loc.lower() else "",
                    "years_of_experience": DEFAULT_YOE, "summary": ""},
        "career_history": [{"title": title, "company": company, "description": "", "is_current": True,
                            "start_date": c.get("created_at") or "", "duration_months": DEFAULT_YOE * 12}],
        "education": [],
        "skills": [{"name": t, "proficiency": None, "duration_months": None} for t in c.get("tags") or []],
        "redrob_signals": {"last_active_date": (c.get("last_interaction_at") or "")[:10] or None,
                           "verified_email": bool(c.get("email_addresses")),
                           "verified_phone": bool(c.get("phone_numbers")),
                           "offer_acceptance_rate": -1, "github_activity_score": -1},  # -1 = engine's "no data"
    }


def mock(n):  # same shape as Merge GET /candidates results
    titles = ["ML Engineer", "Search Engineer", "NLP Engineer", "Data Scientist", "Marketing Manager",
              "Backend Engineer", "AI Research Engineer", "Recruiter", "Recommendation Systems Engineer"]
    cities = ["Pune", "Noida", "Bengaluru", "Hyderabad", "Delhi"]
    for i in range(n):
        d = date.today() - timedelta(days=random.randint(0, 400))
        yield {"id": f"mock-{i:06d}", "title": random.choice(titles),
               "company": random.choice(["Razorpay", "Swiggy", "TCS", "CRED", "Glance"]),
               "locations": [f"{random.choice(cities)}, India"], "tags": ["python", "ranking"],
               "last_interaction_at": f"{d}T10:00:00Z", "created_at": f"{d - timedelta(days=30)}T10:00:00Z",
               "email_addresses": [{"value": "a@b.c"}], "phone_numbers": []}


if __name__ == "__main__":
    out = sys.argv[1]
    src = mock(int(sys.argv[3])) if "--mock" in sys.argv else fetch()
    with open(out, "w") as f:
        for c in src:
            f.write(json.dumps(to_engine(c)) + "\n")