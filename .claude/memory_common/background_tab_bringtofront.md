# Onglets en arrière-plan : `bringToFront` avant de lire/évaluer

Chrome **gèle (throttle) ou met en veille les onglets en arrière-plan**. Un `Runtime.evaluate` sur un tel onglet peut **timeout** sur le WebSocket CDP (la JS ne s'exécute pas tant que l'onglet n'est pas actif).

## Symptôme
`websocket._exceptions.WebSocketTimeoutException: Connection timed out` lors d'un `tab.eval(...)`, alors que la connexion s'ouvre bien.

## Fix
Avant tout `eval` sur un onglet pas forcément au premier plan :
```python
tab.call("Page.bringToFront")
tab.wait_for('document.readyState==="complete"', timeout=8)
v = tab.eval("...")
```
Optionnel : activer aussi via HTTP `GET /json/activate/<id>`.

Les onglets déjà au premier plan (ex. fil Gmail visible) répondent immédiatement — le `bringToFront` ne coûte rien, le mettre par défaut.
