import pandas as pd
import numpy as np
import random

random.seed(42)
np.random.seed(42)

first_names = [
    "Luca", "Marco", "James", "Kai", "Phil", "Vini", "Jude", "Erling", "Kylian", "Pedri",
    "Gavi", "Bukayo", "Leandro", "Rafael", "Carlos", "Diego", "Sergio", "Antoine", "Neymar", "Robert",
    "Harry", "Trent", "Ruben", "Declan", "Mason", "Jadon", "Marcus", "Jack", "Jordan", "Raheem",
    "Ivan", "Thomas", "Manuel", "Heung-Min", "Mohamed", "Sadio", "Roberto", "David", "Gerard", "Xavi",
    "Andres", "Franck", "Eden", "Kevin", "Paul", "Bernardo", "Riyad", "Wilfried", "Romelu", "Cristiano",
    "Lionel", "Zlatan", "Thierry", "Ronaldinho", "Rivaldo", "Samuel", "Didier", "Michael", "Patrick", "Arjen",
    "Ryan", "Wayne", "Frank", "Steven", "Jamie", "Alan", "Peter", "Dani", "Jordi", "Carles",
    "Frenkie", "Ousmane", "Cody", "Lautaro", "Romero", "Julian", "Christopher", "Federico", "Rodrigo", "Lucas",
    "Yannick", "Memphis", "Tammy", "Olivier", "Alexandre", "Pierre", "Richarlison", "Fabinho", "Casemiro", "Thiago",
    "Toni", "Joshua", "Ilkay", "Serge", "Leroy", "Kingsley", "Dayot", "Jules", "William", "Lorenzo"
]

last_names = [
    "Modric", "Kroos", "Henderson", "Havertz", "Foden", "Junior", "Bellingham", "Haaland", "Mbappe", "Gonzalez",
    "Torres", "Saka", "Trossard", "Fernandez", "Silva", "Martinez", "Ramos", "Griezmann", "Santos", "Lewandowski",
    "Kane", "Alexander-Arnold", "Dias", "Rice", "Mount", "Sancho", "Rashford", "Grealish", "Henderson", "Sterling",
    "Perisic", "Muller", "Neuer", "Son", "Salah", "Mane", "Firmino", "De Gea", "Pique", "Hernandez",
    "Iniesta", "Ribery", "Hazard", "De Bruyne", "Pogba", "Silva", "Mahrez", "Zaha", "Lukaku", "Ronaldo",
    "Messi", "Ibrahimovic", "Henry", "Dinho", "Rivaldo", "Eto'o", "Drogba", "Owen", "Vieira", "Robben",
    "Giggs", "Rooney", "Lampard", "Gerrard", "Vardy", "Shearer", "Schmeichel", "Alves", "Alba", "Puyol",
    "de Jong", "Dembele", "Gakpo", "Martinez", "Cuti", "Alvarez", "Nkunku", "Valverde", "De Paul", "Moura",
    "Carrasco", "Depay", "Abraham", "Giroud", "Lacazette", "Aubameyang", "Richarlison", "Fabinho", "Casemiro", "Alcantara",
    "Kroos", "Kimmich", "Gundogan", "Gnabry", "Sane", "Coman", "Upamecano", "Kounde", "Saliba", "Pellegrini"
]

clubs = {
    "Premier League": ["Manchester City", "Arsenal", "Liverpool", "Chelsea", "Manchester United", "Tottenham", "Newcastle", "Aston Villa", "Brighton", "West Ham"],
    "La Liga": ["Real Madrid", "Barcelona", "Atletico Madrid", "Sevilla", "Real Betis", "Valencia", "Athletic Bilbao", "Real Sociedad", "Villarreal", "Osasuna"],
    "Serie A": ["Inter Milan", "Juventus", "AC Milan", "Napoli", "Roma", "Lazio", "Atalanta", "Fiorentina", "Bologna", "Torino"],
    "Bundesliga": ["Bayern Munich", "Borussia Dortmund", "RB Leipzig", "Bayer Leverkusen", "Eintracht Frankfurt", "Wolfsburg", "Freiburg", "Hoffenheim", "Union Berlin", "Mainz"],
    "Ligue 1": ["Paris Saint-Germain", "Marseille", "Monaco", "Lyon", "Lille", "Nice", "Lens", "Rennes", "Nantes", "Strasbourg"]
}

nationalities = [
    "English", "Spanish", "French", "German", "Brazilian", "Argentinian", "Portuguese", "Italian",
    "Dutch", "Belgian", "Uruguayan", "Colombian", "Norwegian", "Senegalese", "Egyptian", "Croatian",
    "Polish", "Danish", "Swedish", "Nigerian", "Ivory Coast", "Moroccan", "Algerian", "Cameroonian",
    "Austrian", "Swiss", "American", "Mexican", "Japanese", "South Korean"
]

positions = ["Striker", "Midfielder", "Defender", "Goalkeeper"]
position_weights = [0.25, 0.35, 0.30, 0.10]

def generate_player(idx):
    first = random.choice(first_names)
    last = random.choice(last_names)
    name = f"{first} {last}"
    
    league = random.choice(list(clubs.keys()))
    club = random.choice(clubs[league])
    nationality = random.choice(nationalities)
    position = random.choices(positions, weights=position_weights)[0]
    age = int(np.random.normal(26, 4))
    age = max(17, min(40, age))
    
    matches = random.randint(10, 38)
    minutes = matches * random.randint(45, 90)
    
    if position == "Striker":
        goals = max(0, int(np.random.normal(14, 7)))
        assists = max(0, int(np.random.normal(5, 3)))
        shots = max(goals, int(np.random.normal(60, 20)))
        pass_acc = round(random.uniform(70, 85), 1)
        dribbles = max(0, int(np.random.normal(60, 20)))
        tackles = max(0, int(np.random.normal(15, 8)))
        interceptions = max(0, int(np.random.normal(8, 5)))
        # Updated: Current market values for strikers (€20M-€180M range)
        market_value = int(np.random.lognormal(np.log(65), 0.9) * 1e6)
        salary = int(market_value * random.uniform(0.04, 0.10))
    elif position == "Midfielder":
        goals = max(0, int(np.random.normal(6, 4)))
        assists = max(0, int(np.random.normal(8, 4)))
        shots = max(goals, int(np.random.normal(35, 15)))
        pass_acc = round(random.uniform(78, 92), 1)
        dribbles = max(0, int(np.random.normal(80, 25)))
        tackles = max(0, int(np.random.normal(40, 15)))
        interceptions = max(0, int(np.random.normal(25, 10)))
        # Updated: Current market values for midfielders (€15M-€150M range)
        market_value = int(np.random.lognormal(np.log(45), 0.8) * 1e6)
        salary = int(market_value * random.uniform(0.04, 0.09))
    elif position == "Defender":
        goals = max(0, int(np.random.normal(2, 2)))
        assists = max(0, int(np.random.normal(3, 2)))
        shots = max(goals, int(np.random.normal(15, 8)))
        pass_acc = round(random.uniform(80, 93), 1)
        dribbles = max(0, int(np.random.normal(25, 12)))
        tackles = max(0, int(np.random.normal(70, 20)))
        interceptions = max(0, int(np.random.normal(45, 15)))
        # Updated: Current market values for defenders (€12M-€120M range)
        market_value = int(np.random.lognormal(np.log(35), 0.8) * 1e6)
        salary = int(market_value * random.uniform(0.04, 0.09))
    else:
        goals = max(0, int(np.random.normal(0, 0.5)))
        assists = max(0, int(np.random.normal(1, 1)))
        shots = max(0, int(np.random.normal(2, 2)))
        pass_acc = round(random.uniform(75, 90), 1)
        dribbles = max(0, int(np.random.normal(5, 3)))
        tackles = max(0, int(np.random.normal(10, 5)))
        interceptions = max(0, int(np.random.normal(15, 8)))
        # Updated: Current market values for goalkeepers (€8M-€80M range)
        market_value = int(np.random.lognormal(np.log(25), 0.7) * 1e6)
        salary = int(market_value * random.uniform(0.04, 0.08))
    
    market_value = max(1000000, min(250000000, market_value))  # Updated min/max for current market
    salary = max(20000, min(8000000, salary))  # Updated salary ranges
    
    yellow_cards = random.randint(0, 10)
    red_cards = random.randint(0, 3) if yellow_cards > 5 else 0
    
    age_factor = 1 - abs(age - 27) * 0.015
    market_value = int(market_value * max(0.3, age_factor))
    
    return {
        "Player Name": name,
        "Club": club,
        "League": league,
        "Age": age,
        "Nationality": nationality,
        "Position": position,
        "Matches": matches,
        "Minutes Played": minutes,
        "Goals": goals,
        "Assists": assists,
        "Shots": shots,
        "Pass Accuracy": pass_acc,
        "Dribbles": dribbles,
        "Tackles": tackles,
        "Interceptions": interceptions,
        "Yellow Cards": yellow_cards,
        "Red Cards": red_cards,
        "Market Value": market_value,
        "Salary": salary
    }

players = [generate_player(i) for i in range(350)]

star_players = [
    {"Player Name": "Erling Haaland", "Club": "Manchester City", "League": "Premier League", "Age": 24, "Nationality": "Norwegian", "Position": "Striker", "Matches": 35, "Minutes Played": 2850, "Goals": 36, "Assists": 8, "Shots": 140, "Pass Accuracy": 72.5, "Dribbles": 55, "Tackles": 10, "Interceptions": 5, "Yellow Cards": 2, "Red Cards": 0, "Market Value": 180000000, "Salary": 4200000},
    {"Player Name": "Kylian Mbappe", "Club": "Real Madrid", "League": "La Liga", "Age": 26, "Nationality": "French", "Position": "Striker", "Matches": 34, "Minutes Played": 2720, "Goals": 32, "Assists": 12, "Shots": 130, "Pass Accuracy": 79.3, "Dribbles": 110, "Tackles": 15, "Interceptions": 8, "Yellow Cards": 3, "Red Cards": 0, "Market Value": 200000000, "Salary": 5000000},
    {"Player Name": "Jude Bellingham", "Club": "Real Madrid", "League": "La Liga", "Age": 21, "Nationality": "English", "Position": "Midfielder", "Matches": 32, "Minutes Played": 2600, "Goals": 23, "Assists": 13, "Shots": 80, "Pass Accuracy": 86.2, "Dribbles": 95, "Tackles": 55, "Interceptions": 35, "Yellow Cards": 6, "Red Cards": 0, "Market Value": 180000000, "Salary": 3500000},
    {"Player Name": "Phil Foden", "Club": "Manchester City", "League": "Premier League", "Age": 24, "Nationality": "English", "Position": "Midfielder", "Matches": 33, "Minutes Played": 2540, "Goals": 19, "Assists": 11, "Shots": 75, "Pass Accuracy": 88.1, "Dribbles": 100, "Tackles": 30, "Interceptions": 18, "Yellow Cards": 3, "Red Cards": 0, "Market Value": 150000000, "Salary": 3000000},
    {"Player Name": "Bukayo Saka", "Club": "Arsenal", "League": "Premier League", "Age": 23, "Nationality": "English", "Position": "Midfielder", "Matches": 35, "Minutes Played": 2900, "Goals": 16, "Assists": 14, "Shots": 70, "Pass Accuracy": 85.5, "Dribbles": 115, "Tackles": 35, "Interceptions": 20, "Yellow Cards": 2, "Red Cards": 0, "Market Value": 140000000, "Salary": 2800000},
    {"Player Name": "Vinicius Junior", "Club": "Real Madrid", "League": "La Liga", "Age": 24, "Nationality": "Brazilian", "Position": "Striker", "Matches": 33, "Minutes Played": 2650, "Goals": 24, "Assists": 11, "Shots": 100, "Pass Accuracy": 77.8, "Dribbles": 145, "Tackles": 20, "Interceptions": 10, "Yellow Cards": 7, "Red Cards": 1, "Market Value": 180000000, "Salary": 4000000},
    {"Player Name": "Pedri", "Club": "Barcelona", "League": "La Liga", "Age": 22, "Nationality": "Spanish", "Position": "Midfielder", "Matches": 30, "Minutes Played": 2450, "Goals": 8, "Assists": 10, "Shots": 45, "Pass Accuracy": 91.4, "Dribbles": 85, "Tackles": 50, "Interceptions": 30, "Yellow Cards": 5, "Red Cards": 0, "Market Value": 120000000, "Salary": 2500000},
    {"Player Name": "Mohamed Salah", "Club": "Liverpool", "League": "Premier League", "Age": 32, "Nationality": "Egyptian", "Position": "Striker", "Matches": 35, "Minutes Played": 2800, "Goals": 28, "Assists": 13, "Shots": 120, "Pass Accuracy": 80.2, "Dribbles": 90, "Tackles": 20, "Interceptions": 12, "Yellow Cards": 1, "Red Cards": 0, "Market Value": 90000000, "Salary": 3500000},
    {"Player Name": "Harry Kane", "Club": "Bayern Munich", "League": "Bundesliga", "Age": 31, "Nationality": "English", "Position": "Striker", "Matches": 34, "Minutes Played": 2750, "Goals": 36, "Assists": 10, "Shots": 145, "Pass Accuracy": 82.0, "Dribbles": 40, "Tackles": 12, "Interceptions": 8, "Yellow Cards": 2, "Red Cards": 0, "Market Value": 100000000, "Salary": 3800000},
    {"Player Name": "Gavi", "Club": "Barcelona", "League": "La Liga", "Age": 20, "Nationality": "Spanish", "Position": "Midfielder", "Matches": 28, "Minutes Played": 2200, "Goals": 5, "Assists": 8, "Shots": 30, "Pass Accuracy": 90.8, "Dribbles": 75, "Tackles": 60, "Interceptions": 38, "Yellow Cards": 9, "Red Cards": 1, "Market Value": 80000000, "Salary": 2000000},
    {"Player Name": "Kevin De Bruyne", "Club": "Manchester City", "League": "Premier League", "Age": 33, "Nationality": "Belgian", "Position": "Midfielder", "Matches": 25, "Minutes Played": 1950, "Goals": 7, "Assists": 15, "Shots": 50, "Pass Accuracy": 89.5, "Dribbles": 60, "Tackles": 25, "Interceptions": 15, "Yellow Cards": 3, "Red Cards": 0, "Market Value": 80000000, "Salary": 3200000},
    {"Player Name": "Lautaro Martinez", "Club": "Inter Milan", "League": "Serie A", "Age": 27, "Nationality": "Argentinian", "Position": "Striker", "Matches": 33, "Minutes Played": 2700, "Goals": 27, "Assists": 7, "Shots": 100, "Pass Accuracy": 78.3, "Dribbles": 65, "Tackles": 15, "Interceptions": 8, "Yellow Cards": 4, "Red Cards": 0, "Market Value": 110000000, "Salary": 2600000},
    {"Player Name": "Ruben Dias", "Club": "Manchester City", "League": "Premier League", "Age": 27, "Nationality": "Portuguese", "Position": "Defender", "Matches": 34, "Minutes Played": 3030, "Goals": 2, "Assists": 1, "Shots": 12, "Pass Accuracy": 91.2, "Dribbles": 10, "Tackles": 85, "Interceptions": 60, "Yellow Cards": 3, "Red Cards": 0, "Market Value": 80000000, "Salary": 2000000},
    {"Player Name": "Declan Rice", "Club": "Arsenal", "League": "Premier League", "Age": 25, "Nationality": "English", "Position": "Midfielder", "Matches": 35, "Minutes Played": 3020, "Goals": 7, "Assists": 9, "Shots": 40, "Pass Accuracy": 87.4, "Dribbles": 50, "Tackles": 90, "Interceptions": 55, "Yellow Cards": 7, "Red Cards": 0, "Market Value": 100000000, "Salary": 2500000},
    {"Player Name": "Robert Lewandowski", "Club": "Barcelona", "League": "La Liga", "Age": 36, "Nationality": "Polish", "Position": "Striker", "Matches": 32, "Minutes Played": 2600, "Goals": 24, "Assists": 6, "Shots": 110, "Pass Accuracy": 81.0, "Dribbles": 30, "Tackles": 8, "Interceptions": 5, "Yellow Cards": 1, "Red Cards": 0, "Market Value": 25000000, "Salary": 2000000},
]

star_df = pd.DataFrame(star_players)
random_df = pd.DataFrame(players)
df = pd.concat([star_df, random_df], ignore_index=True)
df = df.drop_duplicates(subset=["Player Name"]).reset_index(drop=True)
df.to_csv("data/players.csv", index=False)
print(f"Dataset generated: {len(df)} players")
print(df.head())
