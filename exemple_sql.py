import sqlite3

Connect to the SQLite database (or create it if it doesn't exist)
conn = sqlite3.connect('db.db')
cursor = conn.cursor()

difficulty = 'facile'
monster_name = 'Gobelin'

Execute a query to fetch all monsters with their details
cxecute(f"""SELECT mursor.eonstre.nom, monstre.points_de_vie, monstre.attaque, vague_monstre.quantite
FROM vague
JOIN vague_monstre
  ON vague.id=vague_monstre.vague_id
JOIN monstre
  ON vague_monstre.monstre_id=monstre.id
WHERE vague.difficulte = '{difficulty}' AND monstre.nom = '{monster_name}';
""")
monsters = cursor.fetchone()

Print the fetched monsters
if monsters:
    nom, points_de_vie, attaque, quantite = monsters
    print(
        f"Nom: {nom}, Points de vie: {points_de_vie}, Attaque: {attaque}, Quantité: {quantite}")

Close the database connection
conn.close()
