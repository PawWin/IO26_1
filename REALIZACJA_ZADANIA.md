# Realizacja zadania 1 - Algorytmy ewolucyjne

## Osoba realizujaca projekt

Projekt realizowany indywidualnie.

Autor: PawWin

## Krotki opis zadania

Celem projektu bylo przygotowanie programu porownujacego klasyczny algorytm ewolucyjny (AE) oraz ewolucje roznicowa (DE) dla funkcji testowych w przestrzeni n-wymiarowej. Implementacja nie korzysta z gotowych bibliotek algorytmow ewolucyjnych ani bibliotek optymalizacyjnych.

Program obsluguje piec funkcji celu dla liczby wymiarow `3 <= n < 50`:

- Rotated Hyper-Ellipsoid,
- Zakharov,
- Michalewicz,
- Rastrigin,
- Rosenbrock.

Dla kazdej funkcji wykonywane sa eksperymenty AE i DE. W kazdej iteracji zapisywane sa: najlepsza, srednia i najgorsza wartosc funkcji celu oraz najlepszy znaleziony wektor. Dodatkowo program umozliwia wygenerowanie krokowej symulacji dla funkcji 3-wymiarowej z wizualizacja polozenia osobnikow.

## Sposob realizacji

Projekt zostal podzielony na kilka czesci:

- `functions` - definicje funkcji testowych oraz walidacja liczby wymiarow,
- `algorithms` - reczna implementacja AE oraz DE,
- `individual` - reprezentacja osobnika, populacji i statystyk iteracji,
- `reporting` - zapis historii iteracji oraz podsumowan do plikow CSV,
- `visualization` - generowanie wykresow zbieznosci i animacji 3D,
- `cli` - interfejs uruchamiany z linii polecen.

Osobnik jest reprezentowany jako lista liczb rzeczywistych. Dlugosc listy odpowiada liczbie wymiarow zadania. Populacja jest lista osobnikow, a kazdy osobnik jest oceniany przez wybrana funkcje celu. Wszystkie funkcje sa minimalizowane, dlatego lepsze rozwiazanie oznacza mniejsza wartosc funkcji.

Algorytm AE wykorzystuje:

- losowa inicjalizacje populacji w granicach funkcji,
- selekcje turniejowa,
- krzyzowanie arytmetyczne,
- mutacje Gaussa,
- ograniczanie wartosci genow do dopuszczalnego zakresu,
- elityzm, czyli przenoszenie najlepszych osobnikow do kolejnego pokolenia.

Algorytm DE wykorzystuje wariant `DE/rand/1/bin`:

- dla kazdego osobnika wybierane sa trzy inne osobniki,
- tworzony jest wektor mutant przez dodanie wazonej roznicy dwoch wektorow do trzeciego,
- wykonywane jest krzyzowanie binarne,
- nowy osobnik zastepuje poprzedniego tylko wtedy, gdy ma nie gorsza wartosc funkcji celu.

Raportowanie polega na zapisie historii iteracji do plikow CSV oraz utworzeniu zbiorczego podsumowania wynikow. Porownanie AE i DE jest wykonywane na podstawie najlepszych wynikow uzyskanych dla danej funkcji i liczby wymiarow.

## Pseudokod algorytmu ewolucyjnego AE

```text
wejscie:
    funkcja celu f
    liczba wymiarow n
    liczba iteracji T
    rozmiar populacji P
    parametry: rozmiar elity, rozmiar turnieju,
               prawdopodobienstwo krzyzowania,
               prawdopodobienstwo mutacji,
               odchylenie standardowe mutacji

utworz losowa populacje P osobnikow
ocen kazdego osobnika funkcja f
zapisz statystyki iteracji 0

dla iteracji od 1 do T:
    posortuj populacje wedlug wartosci funkcji celu
    przenies najlepsze osobniki do nowej populacji

    dopoki nowa populacja nie ma wymaganego rozmiaru:
        wybierz rodzica A selekcja turniejowa
        wybierz rodzica B selekcja turniejowa

        jezeli losowa liczba < prawdopodobienstwo krzyzowania:
            utworz dziecko przez krzyzowanie arytmetyczne A i B
        w przeciwnym razie:
            skopiuj rodzica A

        dla kazdego genu dziecka:
            jezeli losowa liczba < prawdopodobienstwo mutacji:
                dodaj losowa wartosc z rozkladu normalnego

        ogranicz geny dziecka do zakresu funkcji
        dodaj dziecko do nowej populacji

    zastap stara populacje nowa populacja
    ocen kazdego osobnika funkcja f
    zapisz najlepsza, srednia i najgorsza wartosc iteracji

zwroc historie statystyk
```

## Pseudokod ewolucji roznicowej DE

```text
wejscie:
    funkcja celu f
    liczba wymiarow n
    liczba iteracji T
    rozmiar populacji P
    parametry: waga roznicowa F, prawdopodobienstwo krzyzowania CR

utworz losowa populacje P osobnikow
ocen kazdego osobnika funkcja f
zapisz statystyki iteracji 0

dla iteracji od 1 do T:
    utworz pusta nowa populacje

    dla kazdego osobnika docelowego x_i w populacji:
        wybierz trzy rozne osobniki a, b, c,
        ktore nie sa osobnikiem x_i

        mutant = a + F * (b - c)
        ogranicz mutant do zakresu funkcji

        wybierz losowy indeks wymuszonego genu
        utworz pusty wektor probny trial

        dla kazdego genu j:
            jezeli losowa liczba < CR albo j jest indeksem wymuszonym:
                trial[j] = mutant[j]
            w przeciwnym razie:
                trial[j] = x_i[j]

        jezeli f(trial) <= f(x_i):
            dodaj trial do nowej populacji
        w przeciwnym razie:
            dodaj x_i do nowej populacji

    zastap stara populacje nowa populacja
    zapisz najlepsza, srednia i najgorsza wartosc iteracji

zwroc historie statystyk
```

## Pseudokod raportowania wynikow

```text
wejscie:
    lista funkcji
    liczba wymiarow
    liczba powtorzen
    parametry algorytmow

dla kazdej funkcji:
    dla algorytmu AE i DE:
        wykonaj zadana liczbe powtorzen
        dla pierwszego powtorzenia zapisz historie iteracji do CSV
        oblicz podsumowanie wynikow:
            najlepszy wynik
            sredni wynik koncowy
            najgorszy wynik koncowy

    wygeneruj wykres zbieznosci AE i DE

zapisz zbiorcze podsumowanie do pliku summary.csv
wypisz w konsoli porownanie najlepszych wynikow AE i DE
```

## Pseudokod symulacji krokowej 3D

```text
wejscie:
    algorytm AE albo DE
    funkcja celu
    liczba iteracji
    rozmiar populacji

ustaw liczbe wymiarow n = 3
uruchom wybrany algorytm i zapisz populacje z kazdej iteracji

utworz siatke punktow dla osi x1 i x2
ustal wartosc x3 dla przekroju funkcji
oblicz wartosci funkcji na siatce

dla kazdej iteracji:
    pobierz polozenia osobnikow
    narysuj osobnikow jako punkty na wykresie 3D
    pokoloruj punkty wedlug rzeczywistej wartosci funkcji celu

zapisz animacje do pliku HTML
```

## Wyniki i porownanie AE oraz DE

Program zapisuje szczegolowe wyniki w katalogu `results`. Dla kazdej iteracji dostepne sa wartosci:

- `best` - najlepsze rozwiazanie w populacji,
- `average` - srednia wartosc funkcji celu w populacji,
- `worst` - najgorsze rozwiazanie w populacji,
- `best_vector` - wektor najlepszego osobnika.

Porownanie algorytmow odbywa sie przez uruchomienie obu metod na tych samych funkcjach i przy tej samej liczbie wymiarow. Wyniki koncowe sa zestawiane w pliku `summary.csv` oraz wypisywane w konsoli w formie tabeli wskazujacej, ktory algorytm uzyskal lepszy najlepszy wynik dla danej funkcji.
