VOIVODESHIP_TO_REGION: dict[str, str] = {
    "dolnośląskie": "Południowo-Zachodni",
    "opolskie": "Południowo-Zachodni",
    "śląskie": "Południowy",
    "małopolskie": "Południowy",
    "podkarpackie": "Południowo-Wschodni",
    "świętokrzyskie": "Południowo-Wschodni",
    "lubelskie": "Wschodni",
    "podlaskie": "Wschodni",
    "warmińsko-mazurskie": "Północno-Wschodni",
    "mazowieckie": "Centralny",
    "łódzkie": "Centralny",
    "wielkopolskie": "Zachodni",
    "lubuskie": "Zachodni",
    "zachodniopomorskie": "Północno-Zachodni",
    "pomorskie": "Północny",
    "kujawsko-pomorskie": "Północny",
}


def assign_region(voivodeship: str | None) -> str | None:
    if not voivodeship:
        return None
    key = voivodeship.strip().lower()
    return VOIVODESHIP_TO_REGION.get(key)
