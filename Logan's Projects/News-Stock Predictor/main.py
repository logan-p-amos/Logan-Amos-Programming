import yfinance as yf
from news import NewsAPI
from dictionary import DictionaryAPI

sector_names = ["Technology", "Healthcare", "Financial Services", "Energy",
                "Consumer Cyclical", "Consumer Defensive", "Communication Services",
                "Industrials", "Basic Materials", "Real Estate", "Utilities"]
sector_keys = ["technology", "healthcare", "financial-services", "energy",
               "consumer-cyclical", "consumer-defensive", "communication-services",
               "industrials", "basic-materials", "real-estate", "utilities"]

def pick_sector():
    """let's user pick a sector of yahoo finance stock market"""
    print("Pick a Sector")
    for i in range(len(sector_names)):
        print(f"{i+1}. {sector_names[i]}")

    choice = input("Select a Number: ")
    while not choice.isdigit() or  int(choice) < 1 or int(choice) > len(sector_names):
        choice = input(f"Pick a number between 1 and {len(sector_names)}: ")

    index = int(choice) -1
    return sector_names[index], sector_keys[index]

def clean_name(name):
    """removes common company name endings"""
    for ending in [" Corporation", " Corp.", " Corp", " Inc.", " Inc", " Company", " Ltd.", " Ltd", " Limited"]:
        name = name.replace(ending, "")
    return name.replace(",", "")

def get_companies(sector_key):
    """uses yfinance to get the top 8 companies in the sector"""
    table = yf.Sector(sector_key).top_companies
    companies = []
    if table is None:
        return companies
    for symbol, row in table.head(8).iterrows():
        companies.append((symbol, clean_name(row["name"])))
    return companies


def get_score_value(item):
    """returns the polarity score(how positive/negative) of the news"""
    return item[2]


def main():
    """runs program. gets all companies, sector, and sector synonyms, processes news, and prints results"""
    news = NewsAPI()
    dictionary = DictionaryAPI()

    sector_name, sector_key = pick_sector()
    print("Analyzing the news... this takes a few seconds.\n")

    companies = get_companies(sector_key)
    if len(companies) == 0:
        print("Couldn't get companies from Yahoo Finance. Wait a minute and try again.")
        return

    scores = []
    for symbol, name in companies:
        articles = news.get_company_news(name)
        score = news.get_score(articles)
        scores.append((symbol, name, score))

    scores = sorted(scores, key=get_score_value, reverse=True)
    bets = scores[:3]
    shorts = scores[-3:]

    word = sector_name.split()[0].lower()
    synonyms = dictionary.get_synonyms(word)
    sector_articles = news.get_sector_news(sector_name) + news.get_synonym_news(synonyms)
    sector_score = news.get_score(sector_articles)

    total = sector_score
    for symbol, name, score in scores:
        total = total + score
    average = total / (len(scores) + 1)

    if average > 0:
        direction = "UP"
    elif average < 0:
        direction = "DOWN"
    else:
        direction = "FLAT (not enough news found)"

    bet_text = ""
    for symbol, name, score in bets:
        bet_text = bet_text + f"\n  {name} ({symbol}): {score:+.2f}"
    short_text = ""
    for symbol, name, score in shorts:
        short_text = short_text + f"\n  {name} ({symbol}): {score:+.2f}"

    print("BET ON:" + bet_text)
    print("SHORT:" + short_text)
    print(f"SECTOR: {sector_name} looks likely to go {direction} (average score {average:+.2f})")


main()