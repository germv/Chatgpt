# Afval Inzameling Applicatie

Deze repository bevat een eenvoudige command line applicatie voor het beheren van afvalinzameling.

## Functies
- registreren van afvalstromen
- toevoegen van inzamelpunten
- plannen en bekijken van ophaalmomenten
- tonen van komende ophalingen

## Gebruik
Installatie is niet nodig; zorg dat Python 3.11 of hoger beschikbaar is.

### Afvalstromen toevoegen en bekijken
```bash
python waste_collection_cli.py add-stream PMD "Plastic, metaal en drankkartons" "Elke dinsdag"
python waste_collection_cli.py list-streams
```

### Inzamelpunt toevoegen
```bash
python waste_collection_cli.py add-point punt1 "Dorpsstraat 1" Middelburg 4331AA --notes "Gemeentehuis"
```

### Ophaling plannen
```bash
python waste_collection_cli.py schedule punt1 PMD "2024-05-01 08:00" --notes "Voor 8 uur buiten zetten"
```

### Aankomende ophalingen bekijken
```bash
python waste_collection_cli.py upcoming --within-days 14
```

Standaard worden gegevens opgeslagen onder `~/.waste_collection/data.json`. Gebruik de optie `--database` om een ander bestand in te stellen.
