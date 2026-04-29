# Advanced Scraping Patterns

## 1. Handling Anti-Bot (Cloudflare, etc.)

If standard `requests` fails, use `cloudscraper`:

```python
import cloudscraper
from parsel import Selector

scraper = cloudscraper.create_scraper()
response = scraper.get("https://example.com")
sel = Selector(text=response.text)
```

## 2. Using Selectors (Parsel/Scrapling)

### CSS vs XPath
- **CSS**: Simpler, good for classes/IDs.
- **XPath**: More powerful, good for complex relationships (e.g., "find the parent of this element").

```python
# CSS
links = sel.css('a.nav-link::attr(href)').getall()

# XPath
parent_div = sel.xpath('//span[contains(text(), "Price")]/ancestor::div[1]')
```

### Chaining
You can chain CSS and XPath:
```python
price = sel.css('div.product-card').xpath('.//span[@class="price"]/text()').get()
```

### Regex Extraction
Extract data directly from script tags or text:
```python
script_content = sel.css('script::text').get()
data = sel.css('script::text').re(r'var config = (\{.*?\});')[0]
```

## 3. Scrapling Adaptive Parser
This feature is unique to `Scrapling`. It "learns" the element's position and can find it even if the CSS/XPath changes.

```python
# First run: Scrapling finds and remembers 'h1.title'
title = page.css('h1.title::text', adaptive=True).get()

# Next run: If site updates 'h1.title' to 'h1.header', 
# Scrapling will automatically relocate it.
```

## 4. Efficient Crawling (Spider)
For large-scale tasks, use the `Spider` framework:

```python
from scrapling import Spider

class MySpider(Spider):
    def start_requests(self):
        yield self.request('https://example.com/products/1', callback=self.parse_product)

    def parse_product(self, response):
        return {
            'title': response.css('h1::text').get(),
            'price': response.css('.price::text').get()
        }

if __name__ == "__main__":
    spider = MySpider()
    spider.run()
```
