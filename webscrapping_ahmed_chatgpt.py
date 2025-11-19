# yelp_scraper_pages.py
# -*- coding: utf-8 -*-
from __future__ import annotations

import os
import re
import time
import random
import platform
from typing import List, Dict, Optional
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

import pandas as pd
from bs4 import BeautifulSoup
from dateutil import parser as dateparser

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ---------------- General utilities ----------------

def make_soup(html: str) -> BeautifulSoup:
    """Use lxml if installed; fallback to built-in parser."""
    try:
        import lxml  # noqa: F401
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def parse_date_to_iso(s: Optional[str]) -> Optional[str]:
    if not s:
        return None
    try:
        return dateparser.parse(s, dayfirst=True, fuzzy=True).date().isoformat()
    except Exception:
        return None


def add_or_replace_query_param(url: str, key: str, value: str) -> str:
    u = urlparse(url)
    q = dict(parse_qs(u.query))
    q[key] = [value]
    return urlunparse((u.scheme, u.netloc, u.path, u.params, urlencode(q, doseq=True), u.fragment))


# ---------------- Selenium session helpers ----------------

def create_driver(chromedriver_path: Optional[str] = None, headless: bool = False) -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-extensions")
    opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36")
    if headless:
        opts.add_argument("--headless=new")

    service = Service(executable_path=chromedriver_path) if chromedriver_path else Service()
    driver = webdriver.Chrome(service=service, options=opts)
    driver.set_page_load_timeout(45)
    return driver


def accept_cookies_if_present(driver: webdriver.Chrome, timeout: int = 6) -> None:
    locators = [
        (By.ID, "onetrust-accept-btn-handler"),
        (By.XPATH, '//button[contains(.,"Accept")]'),
        (By.XPATH, '//button[contains(.,"I agree")]'),
        (By.XPATH, '//button[contains(.,"Alle akzeptieren") or contains(.,"Zustimmen")]'),
    ]
    end = time.time() + timeout
    for by, sel in locators:
        try:
            WebDriverWait(driver, max(1, int(end - time.time()))
                          ).until(EC.element_to_be_clickable((by, sel))).click()
            break
        except Exception:
            continue


def expand_read_more(driver: webdriver.Chrome) -> None:
    for xp in ['//button[contains(.,"Read more")]', '//button[contains(.,"mehr")]']:
        for b in driver.find_elements(By.XPATH, xp):
            try:
                driver.execute_script("arguments[0].click();", b)
            except Exception:
                pass


def gentle_scroll(driver: webdriver.Chrome) -> None:
    # Reveal lazy content + pager if needed
    for y in (800, 1600, 2400, 3600, 9999999):
        driver.execute_script(f"window.scrollTo(0, {y});")
        time.sleep(0.6)


def wait_for_any_stars(driver: webdriver.Chrome, timeout: int = 20) -> None:
    # Don't localize too hard; just wait for any star img aria-label
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.XPATH, '//*[@role="img" and contains(@aria-label,"star")]'))
    )


# ---------------- HTML parsing (class-based first, with fallbacks) ----------------

DATE_TEXT_RE = re.compile(
    r'(\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\b\.?\s+\d{1,2},\s*\d{4}'
    r'|\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b'
    r'|\b\d{4}-\d{2}-\d{2}\b)', re.I
)

def find_reviews_ul(soup: BeautifulSoup):
    """
    Yelp uses multiple <ul class="list__..."> blocks.
    Heuristic: select the <ul> that contains the most <li> with a star widget + textual content.
    """
    candidates = soup.select("ul[class*=list__]")
    best_ul, best_score = None, -1
    for ul in candidates:
        lis = ul.find_all("li", recursive=False) or ul.find_all("li")
        score = 0
        for li in lis:
            if li.select_one('div[aria-label*="star rating"]') and (li.find("p") or li.find("span")):
                score += 1
        if score > best_score:
            best_ul, best_score = ul, score
    return best_ul


def text_or_none(el) -> Optional[str]:
    return el.get_text(" ", strip=True) if el else None


def parse_review_li(li) -> Optional[Dict]:
    """Parse one <li> review card with class-based selectors first, then fallbacks."""
    # Rating (stable via aria-label)
    rating_el = li.select_one('div[aria-label*="star rating"]')
    if not rating_el:
        return None
    m = re.search(r'(\d+(?:\.\d)?)', rating_el.get("aria-label", ""))
    if not m:
        return None
    rating = float(m.group(1))

    # Date: prefer <time>, else span with date-like text, else fuzzy search
    date_text = None
    t = li.find("time")
    if t:
        date_text = t.get("datetime") or t.get_text(strip=True)
    if not date_text:
        # Your selector that worked on first page:
        s = li.select_one('span.y-css-1vi7y4e')
        if s:
            date_text = s.get_text(strip=True)
    if not date_text:
        # Generic fallback: any span that looks like a date
        cand_span = li.find(lambda tag: tag.name == "span" and DATE_TEXT_RE.search(tag.get_text(" ", strip=True) or ""))
        date_text = text_or_none(cand_span)
    date_iso = parse_date_to_iso(date_text)
    if not date_iso:
        return None  # treat as non-review if we cannot date it

    # Review text: try your working selector first, then fallbacks
    txt_el = (li.select_one('p.comment__09f24__D0cxf span.raw__09f24__T4Ezm') or
              li.select_one('span.raw__09f24__T4Ezm') or
              li.find("p"))
    text = text_or_none(txt_el)
    if not text or len(text.strip()) < 20:
        return None

    # Optional extras
    user_el = li.select_one('a.y-css-1x1e1r2') or li.select_one('a[href*="/user_details?"]')
    username = text_or_none(user_el)
    loc_el = li.find("div", {"data-testid": "UserPassportInfoTextContainer"})
    location = text_or_none(loc_el)

    return {
        "username": username,
        "location": location,
        "rating": rating,
        "date_raw": date_text,
        "date": date_iso,
        "text": text
    }


def parse_reviews_from_html(html: str) -> List[Dict]:
    soup = make_soup(html)
    ul = find_reviews_ul(soup)
    if not ul:
        return []
    out: List[Dict] = []
    for li in ul.find_all("li"):
        rec = parse_review_li(li)
        if rec:
            out.append(rec)

    # de-duplicate by (text, date)
    seen, uniq = set(), []
    for r in out:
        key = (r["text"], r["date"])
        if key not in seen:
            seen.add(key)
            uniq.append(r)
    return uniq


# ---------------- Main scrape routine ----------------

def scrape_yelp_business(url: str,
                         chromedriver_path: Optional[str] = None,
                         max_pages: int = 10,
                         pause_range=(1.8, 3.2),
                         headless: bool = False) -> pd.DataFrame:
    """
    Visit ?start=0,10,... pages, extract reviews per page, return DataFrame.
    """
    driver = create_driver(chromedriver_path=chromedriver_path, headless=headless)
    try:
        all_rows: List[Dict] = []
        seen = set()

        for page in range(max_pages):
            start = page * 10
            page_url = add_or_replace_query_param(url, "start", str(start))

            driver.get(page_url)
            if page == 0:
                accept_cookies_if_present(driver)

            # allow content to render
            try:
                wait_for_any_stars(driver, timeout=18)
            except Exception:
                # continue but likely empty
                pass

            expand_read_more(driver)
            gentle_scroll(driver)  # reveal full DOM
            html = driver.page_source
            rows = parse_reviews_from_html(html)

            new = 0
            for r in rows:
                key = (r["text"], r["date"])
                if key not in seen:
                    seen.add(key)
                    all_rows.append(r)
                    new += 1

            print(f"[page {page+1}/{max_pages}] start={start} -> added {new}, total={len(all_rows)}")

            # polite randomized delay
            time.sleep(random.uniform(*pause_range))

            # Simple stop condition: if a later page yields zero new rows twice in a row, break
            if page >= 1 and new == 0:
                # assume we've reached the end
                break

        df = pd.DataFrame(all_rows)
        return df

    finally:
        driver.quit()


# ---------------- Script entry point ----------------

if __name__ == "__main__":
    BASE_URL = "https://www.yelp.com/biz/hofbr%C3%A4uhaus-m%C3%BCnchen"

    # Choose chromedriver path per OS (adjust as needed)
    os_name = platform.system().lower()
    if os_name == "windows":
        CHROMEDRIVER = r"chromedrivers\chromedriver.exe"  # your folder
    elif os_name == "darwin":
        CHROMEDRIVER = r"chromedrivers/chromedriver"
    else:
        CHROMEDRIVER = None  # assume on PATH

    os.makedirs("data/raw", exist_ok=True)

    df = scrape_yelp_business(
        url=BASE_URL,
        chromedriver_path=CHROMEDRIVER,
        max_pages=10,
        pause_range=(2.2, 3.8),
        headless=False
    )

    # final safety filter + export
    if not df.empty:
        df = df.dropna(subset=["date", "rating", "text"])
        df = df[df["text"].astype(str).str.strip().str.len() >= 20]
        df = df.drop_duplicates(subset=["text", "date"]).reset_index(drop=True)

    print(df.head())
    print(f"Total reviews captured: {len(df)}")

    csv_path = "data/raw/hofbrauhaus_munich_reviews.csv"
    json_path = "data/raw/hofbrauhaus_munich_reviews.json"
    df.to_csv(csv_path, index=False, encoding="utf-8")
    df.to_json(json_path, orient="records", force_ascii=False)

    print(f"Saved to:\n - {csv_path}\n - {json_path}")
