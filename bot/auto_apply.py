import asyncio
from playwright.async_api import async_playwright
from config import PROFILES
from scraper.naukri_scraper import login_naukri, search_jobs
from matcher.ai_matcher import filter_jobs

async def apply_to_job(page, job):
    try:
        print(f"\n🎯 Applying: {job['title']} | {job['company']}")
        
        await page.goto(job['url'])
        await page.wait_for_timeout(3000)
        
        # Apply button find pannuvom
        apply_btn = await page.query_selector("button#apply-button") or \
                    await page.query_selector("button.apply-button") or \
                    await page.query_selector("[class*='applyBtn']") or \
                    await page.query_selector("button:has-text('Apply')") or \
                    await page.query_selector("a:has-text('Apply')")
        
        if not apply_btn:
            print(f"⚠️ Apply button not found — skipping")
            return False
        
        await apply_btn.click()
        await page.wait_for_timeout(2000)
        
        # Already applied check
        already_applied = await page.query_selector("[class*='already-applied']") or \
                          await page.query_selector("text=Already Applied")
        
        if already_applied:
            print(f"⏭️ Already applied — skipping")
            return False
        
        # Chatbot / questionnaire handle
        next_btn = await page.query_selector("button:has-text('Next')")
        if next_btn:
            await next_btn.click()
            await page.wait_for_timeout(1000)
        
        # Final submit
        submit_btn = await page.query_selector("button:has-text('Submit')") or \
                     await page.query_selector("button:has-text('Apply Now')")
        
        if submit_btn:
            await submit_btn.click()
            await page.wait_for_timeout(2000)
            print(f"✅ Successfully applied!")
            return True
        else:
            print(f"⚠️ Submit button not found")
            return False
            
    except Exception as e:
        print(f"❌ Error applying: {e}")
        return False

async def run_bot(person="hema"):
    profile = PROFILES[person]
    
    applied_jobs = []
    failed_jobs = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        # Step 1: Login
        print("🔐 Logging into Naukri...")
        await login_naukri(page, profile)
        
        # Step 2: Scrape jobs
        print("\n🔍 Searching jobs...")
        all_jobs = await search_jobs(page, profile)
        print(f"📊 Found {len(all_jobs)} jobs")
        
        # Step 3: AI Filter
        print("\n🧠 AI Filtering...")
        shortlisted = filter_jobs(all_jobs)
        print(f"✅ Shortlisted {len(shortlisted)} jobs")
        
        # Step 4: Auto Apply
        print(f"\n🤖 Starting Auto Apply for {len(shortlisted)} jobs...\n")
        
        for job in shortlisted:
            if not job.get('url'):
                continue
                
            success = await apply_to_job(page, job)
            
            if success:
                applied_jobs.append(job)
            else:
                failed_jobs.append(job)
            
            # Wait between applications — avoid detection
            await page.wait_for_timeout(3000)
        
        await browser.close()
    
    # Final Report
    print(f"\n{'='*50}")
    print(f"📊 FINAL REPORT")
    print(f"{'='*50}")
    print(f"✅ Successfully Applied: {len(applied_jobs)}")
    print(f"❌ Failed/Skipped: {len(failed_jobs)}")
    print(f"\n✅ Applied Jobs:")
    for job in applied_jobs:
        print(f"  → {job['title']} | {job['company']} | {job['score']}%")
    
    return applied_jobs

if __name__ == "__main__":
    asyncio.run(run_bot("hema"))