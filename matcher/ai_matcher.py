import json
from groq import Groq

client = Groq(api_key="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")

HEMA_PROFILE = """
Name: Hemalatha
Role: Senior QA Testing Engineer
Experience: 6+ years

Technical Skills:
- Automation: Playwright (TypeScript), Selenium WebDriver (Java)
- API Testing: Postman, Rest Assured
- Frameworks: TestNG, Page Object Model (POM)
- CI/CD: Jenkins, GitHub
- Manual Testing: Functional, Regression, Smoke, E2E
- Database: SQL (Select, Join, Data Validation)
- Tools: JIRA, Chrome DevTools, Playwright Inspector, Trace Viewer
- Methodology: Agile Scrum

Domain Experience: IoT, CRM, Insurance, ERP/POS

Preferred Locations: Chennai, Bangalore, Hyderabad, Mumbai, Remote
Work Mode: Remote, Hybrid

NOT suitable for:
- Hardware/Network testing (RAN, SDWAN)
- Japanese language required roles
- SAP only roles
- Non-IT roles
- Freshers level roles
- Large MNCs with strict background verification 
  (Accenture, Cognizant, Wipro, Infosys, TCS, Capgemini, IBM)
"""

def score_job(job):
    prompt = f"""
You are a job matcher. Score this job for the candidate.

CANDIDATE PROFILE:
{HEMA_PROFILE}

JOB:
Title: {job['title']}
Company: {job['company']}
Location: {job['location']}

Return ONLY a JSON like this (no explanation, no markdown):
{{"score": 85, "reason": "Playwright match, remote ok", "apply": true}}

Score 0-100. apply=true only if score >= 70.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
        temperature=0.1
    )

    try:
        text = response.choices[0].message.content
        start = text.find('{')
        end = text.rfind('}') + 1
        result = json.loads(text[start:end])
        return result
    except:
        return {"score": 0, "reason": "parse error", "apply": False}

def filter_jobs(jobs):
    print(f"\n🧠 AI Matching {len(jobs)} jobs...\n")

    shortlisted = []
    seen = set()

    for job in jobs:
        key = f"{job['title']}_{job['company']}"
        if key in seen:
            continue
        seen.add(key)

        result = score_job(job)
        job['score'] = result.get('score', 0)
        job['reason'] = result.get('reason', '')
        job['apply'] = result.get('apply', False)

        if job['apply']:
            shortlisted.append(job)
            print(f"✅ {job['score']}% | {job['title']} | {job['company']}")
        else:
            print(f"❌ {job['score']}% | {job['title']} | {job['company']}")

    print(f"\n📊 Shortlisted: {len(shortlisted)} jobs")
    return shortlisted

if __name__ == "__main__":
    test_jobs = [
        {"title": "QA Engineer Playwright", "company": "Logic Planet", "location": "Remote"},
        {"title": "RAN Test Engineer", "company": "HCLTech", "location": "Bangalore"},
        {"title": "Playwright Automation Tester", "company": "Hexaware", "location": "Hybrid - Chennai"},
        {"title": "SDET Python", "company": "TCS", "location": "Bangalore"},
        {"title": "Japanese Test Engineer", "company": "Han Digital", "location": "Hyderabad"},
        {"title": "SDET Automation Testing", "company": "Wipro", "location": "Hybrid - Chennai"},
        {"title": "Senior Test Engineer", "company": "LTIMindtree", "location": "Hybrid - Bangalore"},
    ]

    shortlisted = filter_jobs(test_jobs)
    print(f"\n🎯 Apply to these {len(shortlisted)} jobs!")