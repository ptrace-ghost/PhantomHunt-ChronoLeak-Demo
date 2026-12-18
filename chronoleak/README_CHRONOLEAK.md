# ⏱️ ChronoLeak — L'Scanner dyal l'Wa9t (Timing Side-Channel)

## 🧐 1. Chno howa ChronoLeak? (Mode Prof)
Tasawer 3andek wa7ed l'gardien (Serveur). Melli t3tih l'clé s7i7a, kay7el l'bab f **1 seconde**. Melli t3tih l'clé ghalta, kay7el f **2 secondes** (3achrahou yqeleb f l'database).
L'outils l'9dam (bhal Nuclei, SQLMap) kaygoulou: "Safi, l'bab m7bel (403 wla 404), ma kaynch chi bug". 
**ChronoLeak** kaygoul: "Safi m7bel, walakin **ch7al men wa9t khedem l'serveur bach ygoul m7bel?**". Ila l'far9 f l'wa9t kayn, 3ndna bug (Blind IDOR, Blind SQLi, User Enumeration).

## 🧠 2. Kifach kaykhdem? (L'Math w l'Logique)
*   **A-B-A-B Testing**: Kayb3at request s7i7a (A), w mn ba3d wa7da ghalta (B), w mn ba3d A, w mn ba3d B... Hakda kayna7i l'ch3acha3 dyal l'wifi (Jitter) 7it l'joj kaymchiw f nafs l'hawa.
*   **Mann-Whitney U Test**: Kaydir 7sa bach ychof wch l'far9 7a9i9i wla ghir sda3. Ila `P-Value < 0.01`, ya3ni l'far9 7a9i9i 100%.

## 🛠️ 3. Chno kayt7taj l'Outils (Prérequis)
Khassk tkoun 3ndek `httpx`, `h2` (dyal HTTP/2), `numpy`, `scipy`, w `rich`. 
Ila `h2` ma kanch, dir: `pip3 install h2 --break-system-packages`.

## 🚀 4. Kifach tlancih? (L'Utilisation)
L'outil kaykhdem b l'commande `main.py`. Khass t3tih 3 dyal l'7wayj:
1. `--target`: L'URL dyal l'site, w fiha `{id}` fin bghit yt7et l'ID.
2. `--id-a`: L'ID s7i7 (Baseline).
3. `--id-b`: L'ID ghalet (Target).
4. `--samples`: Ch7al men marra y3awd l'9iyas (default: 40).

**Matal (Test 3la httpbin):**
```bash
python3 main.py --target "https://httpbin.org/delay/{id}" --id-a 1 --id-b 2 --samples 5
