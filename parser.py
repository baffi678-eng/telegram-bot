import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0"}


# 🔥 фильтр
def is_good(title):
    if len(title) < 25:
        return False

    bad = ["видео", "shorts", "смотри", "подписывайся"]
    return not any(word in title.lower() for word in bad)


# 🧠 удаление дублей
def unique(news):
    seen = set()
    result = []

    for title, link, img in news:
        if title not in seen:
            seen.add(title)
            result.append((title, link, img))

    return result


# 💻 VC
def parse_vc():
    url = "https://vc.ru/new"
    r = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(r.text, "html.parser")

    news = []

    for a in soup.find_all("a"):
        title = a.get_text(strip=True)
        link = a.get("href")

        if title and link and link.startswith("/") and is_good(title):
            news.append((title, "https://vc.ru" + link, None))

    return news


# 🏦 РБК
def parse_rbc():
    url = "https://www.rbc.ru/technology_and_media/"
    r = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(r.text, "html.parser")

    news = []

    for a in soup.find_all("a"):
        title = a.get_text(strip=True)
        link = a.get("href")

        if title and link and "rbc.ru" in link and is_good(title):
            news.append((title, link, None))

    return news


# 🎮 StopGame
def parse_games():
    url = "https://stopgame.ru/news"
    r = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(r.text, "html.parser")

    news = []

    for a in soup.find_all("a"):
        title = a.get_text(strip=True)
        link = a.get("href")

        if title and link and "/news/" in link and is_good(title):
            news.append((title, "https://stopgame.ru" + link, None))

    return news


# 🚀 главная функция
def get_news(topic):
    if topic == "technology":
        news = parse_vc() + parse_rbc()
    elif topic == "crypto":
        news = parse_rbc()
    elif topic == "games":
        news = parse_games()
    else:
        news = []

    news = unique(news)

    return news[:5]