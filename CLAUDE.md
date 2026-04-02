# Ink Dashboard - E-Paper Dashboard pour Raspberry Pi

## Hardware

- **Ecran** : Waveshare 7.3" ACeP 7-Color E-Paper (800x480, SPI)
  - Modèle : 7.3inch e-Paper HAT (F) - Amazon ASIN B0BMQ83W7W
  - Driver Waveshare : `epd7in3f`
  - 7 couleurs : noir, blanc, vert, bleu, rouge, jaune, orange
  - Refresh : ~30 secondes (normal pour ACeP 7 couleurs)
  - Interface : SPI 4-wire
- **Board** : Raspberry Pi Zero 2 W (ARMv7)
  - OS : Raspbian GNU/Linux 13 (trixie)
  - Kernel : 6.12.75+rpt-rpi-v7
  - SPI activé

## Connexion SSH

- Hôte : `ink@inkscreenv2.local`
- Clé SSH : `~/.ssh/id_ed25519_perso`
- Commande : `ssh -i ~/.ssh/id_ed25519_perso ink@inkscreenv2.local`

## Arborescence sur le Pi

```
~/e-Paper/                              # Repo Waveshare (clone du zip)
  RaspberryPi_JetsonNano/python/
    lib/waveshare_epd/
      epd7in3f.py                       # Driver de l'ecran (NE PAS MODIFIER)
      epdconfig.py                      # Config SPI/GPIO
    examples/
      epd_7in3f_test.py                 # Demo officielle (ne marchait pas: fonts manquantes)
      test_colors_fix.py                # Notre script de test 7 couleurs (FONCTIONNE)
```

## Notes techniques importantes

### Mode image
- **TOUJOURS utiliser `Image.new('RGB', ...)`** pour les images
- JAMAIS `Image.new('1', ...)` ni `Image.new('L', ...)` - ca ne produit que du noir/blanc
- Le driver `getbuffer()` convertit le RGB vers la palette 7 couleurs via `quantize()`

### Couleurs RGB (pour PIL/Pillow)
```python
NOIR    = (0, 0, 0)
BLANC   = (255, 255, 255)
VERT    = (0, 255, 0)
BLEU    = (0, 0, 255)
ROUGE   = (255, 0, 0)
JAUNE   = (255, 255, 0)
ORANGE  = (255, 128, 0)
```

Note : dans le driver les couleurs sont en BGR (ex: `RED = 0x0000ff`), mais `getbuffer()` gere la conversion depuis RGB automatiquement.

### Cycle de vie du driver
```python
epd = epd7in3f.EPD()
epd.init()          # Init hardware + SPI
epd.Clear()         # Efface l'ecran (blanc)
epd.display(buf)    # Affiche le buffer (getbuffer retourne le format correct)
epd.sleep()         # Mode deep sleep (TOUJOURS appeler apres display)
```

### Fonts
Pas de fonts systeme fiables sur Raspbian Lite. Installer `fonts-dejavu` ou utiliser un .ttf embarque.

## Status du projet

- [x] SPI active et fonctionnel
- [x] Affichage noir OK
- [x] Affichage 7 couleurs OK (test_colors_fix.py)
- [ ] Script dashboard
- [ ] Sources de donnees (meteo, heure, etc.)
- [ ] Cron de refresh automatique
