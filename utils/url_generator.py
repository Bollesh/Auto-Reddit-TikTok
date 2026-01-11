import os
from dotenv import load_dotenv
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, BrowserConfig

load_dotenv()

async def generate_urls(subreddit, fil):
    browser_config = BrowserConfig(
        headless=True,
        viewport_height=1200,
        viewport_width=1920  
    )  
    run_config = CrawlerRunConfig(
        verbose=True,
        js_code=[
            # Wait for page to load
            "await new Promise(r => setTimeout(r, 2000));",
            # Scroll down multiple times
            """
            for(let i = 0; i < 20; i++) {
                window.scrollTo(0, document.body.scrollHeight);
                await new Promise(r => setTimeout(r, 2000));
            }
            """,
            # Final wait
            "await new Promise(r => setTimeout(r, 2000));"
        ],
        delay_before_return_html=2
    )   

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url=f"https://www.reddit.com/r/{subreddit}/{fil}",
            config=run_config
        )
        links = result.links["internal"] # type: ignore
        url_list = []
        links_path = os.getenv("LINKS_PATH")
        with open(links_path, "w") as f:  # type: ignore
            for link in links:
                if "comments" in link["href"]:
                    url_list.append(link["href"])
                    f.write(link["href"]+"\n")
    return url_list
