# Alcoolyte

Simulateur d'estimation du taux d'alcoolémie basé sur la **formule de Widmark**, pensé pour être léger, sans dépendance externe et rapide à utiliser sur mobile comme sur ordinateur.

> ⚠️ **Avertissement** : Les résultats fournis sont des estimations purement indicatives. **Ne jamais utiliser cette application pour décider de conduire.**

## Fonctionnalités

- **Calcul en temps réel** via le backend Python (`/api/taux`) avec rafraîchissement automatique.
- **Jauge visuelle et seuils légaux français** (`0.2 g/L` jeune conducteur, `0.5 g/L` limite standard, `0.8 g/L` seuil délictuel).
- **Raccourcis soirée** en un clic (Demi, Pinte, Vin, Shot, Cocktail, Coupe) + ajout personnalisé.
- **Estimations pratiques** : heure de retour à `0.00 g/L`, heure de passage sous `0.50 g/L`, et quantité d'alcool pur ingérée (en grammes et en unités).
- **Sauvegarde locale (`localStorage`)** : les consommations restent enregistrées en cas de rechargement de la page.
- **Brocco-mètre** : illustrations cartoon de Brocco qui réagissent au taux d'alcoolémie estimé.
- **Zéro dépendance externe** : uniquement la bibliothèque standard Python 3.

## Lancement rapide

### En local avec Python
```bash
git clone https://github.com/matthieukeruzoret/Alcoolyte.git
cd Alcoolyte
python3 app.py
```
L'application est accessible sur `http://localhost:8000` (port configurable via la variable d'environnement `PORT`).

### Avec Docker / Podman (image OCI)
```bash
# Docker
tar -cf - . | sudo docker load
sudo docker run --rm -p 8000:8000 alcoolyte:latest

# Podman (sans root)
podman run --rm -p 8000:8000 oci:.
```

## Modèle mathématique

L'estimation repose sur la formule de Widmark :

$$C(t) = \max\left(0,\ \frac{\sum (V_i \times \frac{d_i}{100} \times 0.8)}{m \times k} - 0.15 \times \Delta t\right)$$

- $V_i$ : volume du verre en mL
- $d_i$ : degré d'alcool (%)
- $0.8\ \text{g/mL}$ : densité de l'éthanol
- $m$ : poids en kg
- $k$ : coefficient de diffusion (`0.7` pour un homme, `0.6` pour une femme)
- $0.15\ \text{g/L/h}$ : vitesse moyenne d'élimination
- $\Delta t$ : temps écoulé en heures depuis le premier verre
