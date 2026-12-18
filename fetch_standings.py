import requests, json, os

API_KEY = os.environ["RIOT_KEY"]

LIGAS = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND"]
DIVISIONES = ["IV", "III", "II", "I"]

def calcular_total(tier, rank, lp):
    if tier in ["MASTER", "GRANDMASTER", "CHALLENGER"]:
        return 2800 + lp
    return LIGAS.index(tier) * 400 + DIVISIONES.index(rank) * 100 + lp

with open("jugadores.json", encoding="utf-8") as f:
    jugadores = json.load(f)

headers = {"X-Riot-Token": API_KEY}
resultados = []

for j in jugadores:
    nombre, tag = j["nombre"], j["tag"]
    r1 = requests.get(
        f"https://americas.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{nombre}/{tag}",
        headers=headers)
    if r1.status_code != 200:
        print(nombre, "error", r1.status_code)
        continue
    puuid = r1.json()["puuid"]
    r2 = requests.get(
        f"https://la1.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}",
        headers=headers)

    entro = False
    for cola in r2.json():
        if cola["queueType"] == "RANKED_SOLO_5x5":
            entro = True
            w, l = cola["wins"], cola["losses"]
            wr = round(w / (w + l) * 100, 1) if w + l > 0 else 0
            resultados.append({
                "nombre": nombre,
                "rango": f"{cola['tier']} {cola['rank']}",
                "lp": cola["leaguePoints"],
                "wins": w, "losses": l, "winrate": wr,
                "total": calcular_total(cola["tier"], cola["rank"], cola["leaguePoints"])
            })
    if not entro:
        resultados.append({
            "nombre": nombre, "rango": "UNRANKED",
            "lp": 0, "wins": 0, "losses": 0, "winrate": 0, "total": -1
        })

resultados.sort(key=lambda x: (x["total"], x["winrate"]), reverse=True)

with open("standings.json", "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print("Listo, tabla actualizada")
