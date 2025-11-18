<!-- Copilot / AI Agent instructions for the "Programming-in-Python" repo -->

# Quick Orientation

This repository is a small, single-script web-scraping project. The main script is `webscrapping.py` (note the spelling). There is no package layout, tests, or CI in this repo.

Key points an AI coding agent should know before editing or extending the code:
- The project mixes two scraping approaches: `requests` + `BeautifulSoup` and `selenium` (ChromeDriver).
- Selenium uses a hard-coded `chromedriver` path: `C:\Daten\chromedriver.exe` and starts Chrome in headless mode.
- The script relies on site-specific selectors (e.g. `soup.find("h1").text` and CSS class `list__09f24__ynIEd`) which are brittle and frequently change.

# Environment & Run Commands

- Install dependencies (recommended in a virtualenv):
  - `pip install requests beautifulsoup4 selenium`
- Run the script from the repository root in PowerShell:
  - `python webscrapping.py`
- If using Selenium features, ensure `chromedriver` is installed and the executable path in `webscrapping.py` points to it (default in the file: `C:\Daten\chromedriver.exe`). Keep Chrome and ChromeDriver versions compatible.

# Patterns & Conventions (from the code)
- Use explicit `headers` with a real browser `User-Agent` when using `requests` (the script defines a Chrome UA string).
- The BeautifulSoup parser used is `html.parser` (built-in). When changing parsers, update code comments accordingly.
- Prefer explicit selector extraction and null checks. Current code often assumes elements exist (e.g. `.text` on `find("h1")`), which will raise if the selector fails.
- The file uses `time.sleep()` to wait for pages when using Selenium instead of explicit waits; consider replacing sleeps with `WebDriverWait` where reliability matters.

# Integration & External Dependencies
- The script scrapes external websites (example: Yelp). Network access and scraping policies apply — confirm legal/robots policies before broad scraping.
- Selenium requires a matching Chrome/Chromium binary and ChromeDriver. ChromeDriver path is hard-coded; consider environment-driven configuration (environment variable or CLI flag) for portability.

# What to change / Where to be careful
- If adding tests or packaging, create a `requirements.txt` and a simple `README.md` describing how to run and ChromeDriver setup.
- When improving selectors, prefer stable attributes or XPath/CSS selectors; include example selectors in commit messages for future maintainers.
- Avoid committing local absolute paths (like `C:\Daten\chromedriver.exe`). Replace with `os.environ.get('CHROMEDRIVER_PATH')` or a relative tool vendor directory.

# Examples (copied from `webscrapping.py`)
- Header usage with `requests`:
  - `response = requests.get(url, headers=header, timeout=(2, 10))`
- BeautifulSoup usage:
  - `soup = BeautifulSoup(response.text, "html.parser")`
  - `title = soup.find("h1").text`
- Selenium setup (headless):
  - `chrome_options.add_argument("--headless=new")`
  - `driver = webdriver.Chrome(service=chrome_service, options=chrome_options)`

# Safety & Useful Notes
- The repository currently has no tests; run manual checks after edits.
- Be conservative with requests frequency; add delays and retries when adding loops.
- When adding features, include a small runnable example and document the needed external tools (chromedriver path, required Chrome version).

# If you need clarification
- Ask the repo owner where they expect ChromeDriver to be installed, whether they want a `requirements.txt`, and if the script should accept CLI args or environment variables for configurable behavior.

-- End of file
