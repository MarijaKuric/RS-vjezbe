## ZADATAK 1 – Sekvencijalni i konkurentni dohvat

| Način izvođenja | Trajanje | Uspješna očitanja |
|---|---:|---:|
| Sekvencijalno | 2,243 s | 5 |
| Konkurentno (2 zahtjeva) | 1,332 s | 5 |
| Konkurentno (6 zahtjeva) | 0,550 s | 5 |

**U drugom izvođenju:**

| Način izvođenja | Trajanje | Uspješna očitanja |
|---|---:|---:|
| Sekvencijalno | 2,381 s | 6 |
| Konkurentno (2 zahtjeva) | 1,372 s | 6 |
| Konkurentno (6 zahtjeva) | 0,439 s | 6 |

Napomena: Kamera PU-03 u prvom izvođenju vraćala je HTTP 404.

## ZADATAK 2

### 2.1 Testiranje scenarija

| Scenarij | Pokušaj | HTTP status |
|---|---:|---:|
| normalno | 1 | 200 |
| poteskoce | 1 | 503 |
| poteskoce | 2 | 200 |

### 2.2 Retry za PU-02

| Pokušaj | HTTP status | Trajanje |
|---|---:|---:|
| 1 | 503 | 0,07 s |
| 2 | 200 | 0,37 s |


### 2.3 Backoff za RO-02

| Pokušaj | Rezultat | Čekanje prije sljedećeg pokušaja |
|---|---|---:|
| 1 | TIMEOUT (1,00 s) | 0,5 s |
| 2 | TIMEOUT (1,01 s) | 1,0 s |
| 3 | TIMEOUT (1,00 s) | Nema |


### 2.4 Slanje 160 zahtjeva

| Rezultat | Broj |
|---|---:|
| Ukupno zahtjeva | 160 |
| HTTP 200 | 119 |
| HTTP 429 | 41 |
| Trajanje | 0,73 s |
| Retry-After | 30 s |

### 2.5 Ponavljanje odbijenih zahtjeva

- Broj odbijenih zahtjeva u prvom pokusaju: 41.
- Vrijeme cekanja : 30 sekundi.
- U ponovljenom izvođenju nije bilo odbijenih zahtjeva za ponavljanje.

## ZADATAK 3 – Istovremeno obrađivanje studenata
**Poslužitelj može istovremeno obrađivati 5 različitih studenata.**