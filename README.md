# Mini ERP aplikacija

## Pokreni aplikaciju (najlakše)

### Linux / macOS
```bash
./start.sh
```

### Windows
```bat
start.bat
```

### Direktno Python (sve platforme)
```bash
python3 run.py
```

Nakon pokretanja dobiješ link u terminalu, npr:
- `http://127.0.0.1:8080/web/`

Ako je 8080 zauzet, app automatski bira prvi slobodan port (8081-8130) i ispiše točan link.

## Što dobiješ
- web aplikaciju za unos kataloga i narudžbe
- izračun krojne liste (kerf/fuga, rubne trake, procjena cijene)
- preuzimanje CSV-a

## CLI opcija
```bash
python3 app.py --catalog data/catalog.json --order data/order_example.json --kerf 3.2 --out output/cutlist.csv
```


## Desktop app
Linux/macOS: `./start_desktop.sh`

Windows: `start_desktop.bat`

Ovo otvara nativnu desktop aplikaciju (bez browsera).
