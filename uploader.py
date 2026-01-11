from playwright.async_api import async_playwright, expect
import asyncio
import os
import time

def parse_netscape_cookies(cookie_file):
    """
    Parse Netscape/Mozilla cookies.txt format and convert to Playwright format.
    
    Args:
        cookie_file: Path to cookies.txt file
        
    Returns:
        List of cookie dictionaries compatible with Playwright
    """
    cookies = []
    
    if not os.path.exists(cookie_file):
        raise FileNotFoundError(f"Cookie file not found: {cookie_file}")
    
    with open(cookie_file, 'r', encoding='utf-8') as f:
        for line in f:
            # Strip whitespace
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Split by tabs (Netscape format uses tabs)
            parts = line.split('\t')
            
            # Netscape format: domain, flag, path, secure, expiration, name, value
            if len(parts) < 7:
                continue
            
            domain = parts[0]
            path = parts[2]
            secure = parts[3].upper() == 'TRUE'
            expires = parts[4]
            name = parts[5]
            value = parts[6]
            
            # Convert expiration to integer, handle session cookies
            try:
                expires_int = int(expires) if expires != '0' else -1
            except ValueError:
                expires_int = -1
            
            cookie = {
                'name': name,
                'value': value,
                'domain': domain,
                'path': path,
                'expires': expires_int,
                'httpOnly': False,
                'secure': secure,
                'sameSite': 'Lax'
            }
            
            cookies.append(cookie)
    
    return cookies

async def click_turn_on_when_ready(page, timeout=30):
    end_time = asyncio.get_event_loop().time() + timeout

    while asyncio.get_event_loop().time() < end_time:
        try:
            button = page.get_by_role("button", name="Turn on")
            if await button.count() > 0:
                if await button.is_visible() and await button.is_enabled():
                    await button.click()
                    print("✅ 'Turn on' button clicked")
                    return
        except Exception:
            pass

        await asyncio.sleep(0.5)  # poll every 500ms

    print("ℹ️ 'Turn on' button never appeared, skipping")

async def click_got_it_when_ready(page, timeout=30):
    end_time = asyncio.get_event_loop().time() + timeout

    while asyncio.get_event_loop().time() < end_time:
        try:
            button = page.get_by_role("button", name="Got it")
            if await button.count() > 0:
                if await button.is_visible() and await button.is_enabled():
                    await button.click()
                    print("✅ 'Got it' button clicked")
                    return
        except Exception:
            pass

        await asyncio.sleep(0.5)  # poll every 500ms

    print("ℹ️ 'Got it' button never appeared, skipping")

async def click_and_type(page, text, tags=None, timeout=30):
    end = asyncio.get_event_loop().time() + timeout

    while asyncio.get_event_loop().time() < end:
        span = page.locator('span[data-text="true"]')

        if await span.count() > 0 and await span.first.is_visible():
            await span.first.click()
            await page.keyboard.press("Control+A")
            await page.keyboard.press("Backspace")
            await page.keyboard.type(text+" ", delay=50)
            print("✅ Text entered successfully")
            if tags:
                for tag in tags:
                    await page.keyboard.type(tag, delay=50)
                    time.sleep(5)
                    await page.keyboard.press("Enter", delay=300)
            print("✅ Tags entered successfully")
            return

        await asyncio.sleep(0.5)

    print("❌ Could not find editable span")

async def wait_for_all_checks_and_post(page, timeout=120):
    end_time = asyncio.get_event_loop().time() + timeout

    uploaded_span = page.locator("span", has_text="Uploaded")
    post_button = page.locator('[data-e2e="post_video_button"]')

    upload_confirmed = False

    while asyncio.get_event_loop().time() < end_time:
        # 1️⃣ Check if upload completed
        if not upload_confirmed and await uploaded_span.count() > 0:
            upload_text = (await uploaded_span.first.inner_text()).lower()
            if "uploaded" in upload_text:
                print("✅ File successfully uploaded!")
                upload_confirmed = True
        
        # 2️⃣ Once uploaded, wait for post button to be ready
        if upload_confirmed:
            try:
                # Wait for button to exist and be visible
                await post_button.wait_for(state="visible", timeout=2000)
                
                # Check if it's enabled
                if await post_button.is_enabled():
                    await post_button.click()
                    print("🚀 Post button clicked")
                    return
                else:
                    print("⏳ Post button visible but not enabled yet, waiting...")
            except Exception as e:
                print(f"⏳ Waiting for post button... ({str(e)[:50]})")

        await asyncio.sleep(0.5)

    print("❌ Timeout: Post button never became enabled")

async def click_post_now_when_ready(page, timeout=30):
    end_time = asyncio.get_event_loop().time() + timeout

    while asyncio.get_event_loop().time() < end_time:
        try:
            button = page.get_by_role("button", name="Post now")
            if await button.count() > 0:
                if await button.is_visible() and await button.is_enabled():
                    await button.click()
                    print("✅ 'Post now' button clicked")
                    return
        except Exception:
            pass

        await asyncio.sleep(0.5)  # poll every 500ms

    print("ℹ️ 'Post now' button never appeared, skipping")

async def upload(desc, tags, cookies_file):
    # cookies_file = 'cookies.txt'
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)
        
        # Create context
        context = await browser.new_context()
        
        # Parse and add cookies
        try:
            cookies = parse_netscape_cookies(cookies_file)
            print(f"Loaded {len(cookies)} cookies")
            
            # Add cookies to the browser context
            await context.add_cookies(cookies)
            
        except FileNotFoundError as e:
            print(f"Error: {e}")
            await browser.close()
            return
        
        # Create a new page and navigate
        page = await context.new_page()
        await page.goto('https://www.tiktok.com/tiktokstudio/upload?from=webapp&lang=en-GB')
        
        # Verify cookies are loaded (optional)
        page_cookies = await context.cookies()
        print(f"Browser now has {len(page_cookies)} cookies")
        
        # Your automation code here
        await page.set_input_files('input.jsx-2995057667[type="file"]', '/mnt/1670554E70553629/Python-Comding/auto reddit/output/final_with_subs.mp4')
        print("File is being uploaded...")
        
        await click_turn_on_when_ready(page)
        await click_got_it_when_ready(page)
        tags.append("#fyp")
        tags.append("#reddit")
        await click_and_type(page, desc, tags=tags)
        await wait_for_all_checks_and_post(page)
        await click_post_now_when_ready(page)
        
        # Clean up
        await browser.close()

