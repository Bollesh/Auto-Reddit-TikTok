from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, BrowserConfig
from bs4 import BeautifulSoup

async def generate_posts(urls):
    crawler_config = CrawlerRunConfig()
    browser_config = BrowserConfig(
        headless=True,
        viewport_height=1200,
        viewport_width=1920  
    )
    async with AsyncWebCrawler(config=browser_config) as crawler:
        results = await crawler.arun_many(
            urls=urls, 
            config=crawler_config,
        )
        for result in results:   # type: ignore
            print(f"URL: {result.url}")
            last_part = result.url.strip('/').split('/')[-1]
            with open(f"posts/{last_part}", "w") as f:
                soup = BeautifulSoup(result.html, 'html.parser')
                try:
                    title = soup.find("h1", attrs={"slot": "title"}).get_text(strip=True)  # type: ignore
                    f.write(f"{title}\n")

                    body_div = soup.find("div", attrs={"property": "schema:articleBody"})
                    ps = body_div.find_all("p") # type: ignore
                    
                    for p in ps:
                        f.write(p.get_text(strip=True) + "\n")
                except:
                    print("Couldn't extract post... storing markdown")
                    f.write(result.markdown)