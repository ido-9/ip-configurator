# ip-configurator


# Windows tinklo nustatymų programa

Python skriptas, leidžiantis peržiūrėti ir keisti Windows tinklo nustatymus.

## Funkcijos

- Tinklo konfigūracijos peržiūra.
- Statinio IPv4 adreso, potinklio kaukės, šliuzo ir DNS nustatymas.
- Automatinio IP ir DNS gavimo (DHCP) įjungimas.
- Įvestų adresų tikrinimas.
- Pakeitimų patvirtinimas prieš vykdymą.

## Reikalavimai

- Windows 10 arba Windows 11.
- Python 3.
- Administratoriaus teisės.


## Paleidimas

1. Atsisiųsti ir išskleisti projektą.
2. paleisti paleidimas.bat su  adminstratoriaus teisėmis. 
3. Pasirinkti veiksmą ir sekti nurodymus.
4. Programos meniu ir pranešimai pateikiami anglų kalba. Pakeitimams patvirtinti įveskite YES, atšaukti – NO. Įvedus CANCEL, grįžtama į pagrindinį meniu.


## Testavimas

Programa išbandyta Windows 10 virtualioje mašinoje:

- Neegzistuojančio tinklo adapterio pavadinimo atmetimas.
- Netinkamo IPv4 adreso, potinklio kaukės, šliuzo ir DNS
  adreso atmetimas bei pakartotinis įvedimas.
- Netinkamo patvirtinimo atmetimas.
- Grįžimas į pagrindinį meniu įvedus `CANCEL`.
- Operacijos atšaukimas įvedus `NO`.
- Statinio IPv4 adreso, kaukės, šliuzo ir DNS nustatymas.
- Automatinio IP ir DNS gavimo atkūrimas įjungus DHCP.

## Pastabos

Keičiant nustatymus gali nutrūkti tinklo ryšys.
DHCP režimui tinkle turi veikti DHCP serveris.
IPv6 nustatymai nekeičiami.
Jei viena iš komandų nepavyksta, ankstesni pakeitimai automatiškai neatšaukiami.
