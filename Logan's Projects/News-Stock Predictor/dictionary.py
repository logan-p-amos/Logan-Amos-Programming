import requests
import json
class DictionaryAPI:
    COL_KEY = "0ffd6b0e-d2c1-42bf-bc4d-cec2aa690b42"
    MED_KEY = "2b276f06-4610-4a7f-b84b-380551055b11"
    url = "https://www.dictionaryapi.com/api/v3/references/collegiate/json/"

    def __init__(self):
        """Stores url and api key"""
        self.api_url = self.url
        self.api_key = self.COL_KEY

    def __str__(self):
        """returns what class/object does"""
        return f"DictionaryAPI using {self.api_url}"

    def get(self, word):
        """looks up word in dictionary"""
        response = requests.get(self.api_url + word, params={"key": self.api_key})
        if response.status_code != 200:
            return []

        entries = []
        for entry in response.json():
            if type(entry) == dict:
                entries.append(entry)
        return entries

    def get_synonyms(self, word):
        """finds synonyms of the word, and returns the first 2"""
        synonyms = []
        entries = self.get(word)

        for entry in entries:
            if "syns" not in entry:
                continue

            for section in entry["syns"]:
                for part in section["pt"]:
                    if part[0] == "text":
                        text = part[1]

                        pieces = text.split("{sc}")

                        for piece in pieces[1:]:
                            synonym = piece.split("{/sc}")[0]
                            if synonym != word and synonym not in synonyms:
                                synonyms.append(synonym)
        return synonyms[:2]