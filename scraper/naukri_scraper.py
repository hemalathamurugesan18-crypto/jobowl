import asyncio
from playwright.async_api import async_playwright
from config import PROFILES

async def login_naukri(page, profile):
    print(f"🔐 Logging in: {profile['naukri']['email']}")
    
    await page.goto("https://www.naukri.com/nlogin/login")
    await page.wait_for_timeout(2000)
    
    # Email enter
    await page.fill("#usernameField", profile['naukri']['email'])
    await page.fill("#passwordField", profile['naukri']['password'])
    await page.click("button[type='submit']")
    
    await page.wait_for_timeout(3000)
    print("✅ Login successful!")

async def search_jobs(page, profile):
    jobs = []
    
    for keyword in profile['job_search']['keywords']:
        for location in profile['job_search']['locations']:
            print(f"🔍 Searching: {keyword} in {location}")
            
            url = f"https://www.naukri.com/{keyword.lower().replace(' ', '-')}-jobs-in-{location.lower()}?experience={profile['job_search']['experience']}"
            
            await page.goto(url)
            await page.wait_for_timeout(4000)
            
            # Updated selectors
            job_cards = await page.query_selector_all("div.srp-jobtuple-wrapper")
            
            if not job_cards:
                job_cards = await page.query_selector_all("article.jobTupleHeader")
            
            if not job_cards:
                job_cards = await page.query_selector_all("[class*='jobTuple']")

            print(f"   Found {len(job_cards)} cards on page")
            
            for card in job_cards[:10]:
                try:
                    title_el = await card.query_selector("a.title") or \
                               await card.query_selector("[class*='title']") or \
                               await card.query_selector("a[href*='job-listings']")
                    
                    company_el = await card.query_selector("a.comp-name") or \
                                 await card.query_selector("[class*='comp-name']") or \
                                 await card.query_selector("[class*='company']")
                    
                    location_el = await card.query_selector("li.loc") or \
                                  await card.query_selector("[class*='location']") or \
                                  await card.query_selector("span.locWdth")
                    
                    job = {
                        "title": await title_el.inner_text() if title_el else "N/A",
                        "company": await company_el.inner_text() if company_el else "N/A",
                        "location": await location_el.inner_text() if location_el else "N/A",
                        "url": await title_el.get_attribute("href") if title_el else "",
                        "keyword": keyword
                    }
                    
                    if job['title'] != "N/A":
                        jobs.append(job)
                        print(f"   ✅ {job['title']} | {job['company']}")
                        
                except Exception as e:
                    continue
    
    return jobs

async def run_scraper(person="hema"):
    profile = PROFILES[person]
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # headless=False so we can see
        page = await browser.new_page()
        
        await login_naukri(page, profile)
        jobs = await search_jobs(page, profile)
        
        print(f"\n📊 Total jobs found: {len(jobs)}")
        for job in jobs:
            print(f"  → {job['title']} | {job['company']} | {job['location']}")
        
        await browser.close()
        return jobs

if __name__ == "__main__":
    asyncio.run(run_scraper("hema"))