# 🕵️‍♂️ PhantomHunt - Le Guide Ultime des Tokens (Mode Prof)

Had l'fichier kaychrah b l'tafsil kifach tjib kol Token li kaytlebou l'programme, w 3lach kaytlebou.

## 🔑 Chno howa l'Token (L'Bracelet) ?
Melli katdir Login f chi site, l'serveur kay3tik "Bracelet" (Token). Had l'bracelet kaykhellik tdkhel l'pages bla ma t3awd tkteb l'password. Ay request katb3atha, khassk tdir m3aha l'bracelet.

---

## 🚪 1. Token dyal IDOR (L'Accès)
*   **3lach kaytleb 2 (Token A w Token B)?** 7it l'IDOR kay9aren bin l'compte dyalek (A) w l'compte dyal sa7bek (B).
*   **Kifach tjib Token A** :
    1. Dkhel b l'compte dyalek (User A).
    2. Dir `F12` -> Onglet `Network`.
    3. Refresh l'safha (`F5`).
    4. Clicki 3la ay requête -> `Headers`.
    5. Qeleb 3la `Authorization: Bearer eyJ...` wla `Cookie`. Copy l'valeur.
*   **Kifach tjib Token B** :
    1. 7el **Navigation Privée** (Ctrl+Shift+N).
    2. Dkhel b l'compte dyal sa7bek (User B).
    3. 3awd nafs l'khotwat. Copy l'Token B.

---

## 🎫 2. Token dyal JWT (L'Badge)
*   **3lach kaytleb 1 (Token)?** 7it l'programme kaydir "Décodage" l'l'Token bach ychof wch fih `alg:none` (bla khatm) wla ma 3ndouch wa9t expiration.
*   **Kifach tjibou** :
    1. Dkhel l'site (Compte wa7ed kafi).
    2. Dir `F12` -> `Network` -> `F5`.
    3. Clicki 3la ay requête -> `Headers`.
    4. Copy l'Token li kaybda b `eyJ...` (fih 3 dyal l'9ism mfarrqin b `.`).

---

## 🍦 3. Token dyal Price Tampering (L'Prix)
*   **3lach kaytleb 1 (Token)?** Bach yb3at l'request dyal `price=0` w howa mconnecté (bach l'serveur y9bel l'request kima l'utilisateur l'3adi).
*   **Kifach tjibou** : Nafs l'khotwa dyal JWT. Copy ay Token dyal User A.

---

## 📦 4. Token dyal SSRF (L'Serveur)
*   **3lach kaytleb 1 (Token)?** 7it l'endpoint li kaydir l'fetch (bhal `/api/fetch?url=`) ghaliban kaytleb login.
*   **Kifach tjibou** : Nafs l'khotwa. Copy Token dyal User A.

---

## ⚡ 5. Token dyal Race Condition (Coupon)
*   **3lach kaytleb 1 (Token)?** Bach yb3at 5 dyal les requêtes f nafs l'wa9t (bach ysta3mel coupon). Khassou ykoun mconnecté.
*   **Kifach tjibou** : Nafs l'khotwa. Copy Token dyal User A.
