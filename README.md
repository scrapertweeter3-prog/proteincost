# proteincost

One-file Python calculator that prices a protein source by cost per usable
gram, raw and digestibility-adjusted, with the weekly number at your dose.

Package prices lie about protein. A pound of chicken and a pound of dry
lentils cost about the same, but the protein inside them is not the same
amount and your body does not use the same share of it. This file takes a
package price, the protein grams inside, and an optional digestibility
score, then prints the raw cost per gram, the adjusted cost per usable
gram, and what your daily protein target costs per week at that rate.

Running it with no flags beyond `--table` prints a fourteen-food price
table with discount-tier shelf prices (the Walmart and Aldi range). The
default daily dose is 150 g, roughly double the 0.8 g/kg RDA for a 90 kg
lifter. Every number below is reproducible from the file itself:

    $ proteincost --price 1.60 --grams 113 --score 0.7 --name "dry lentils (1 lb)"
    dry lentils (1 lb): $0.014 per gram raw, $0.020 per usable gram at score 0.70
    week at 150 g/day: $21.24

    $ proteincost --price 3.50 --grams 100 --name "chicken breast (1 lb)"
    chicken breast (1 lb): $0.035 per gram
    week at 150 g/day: $36.75

At those prices milk lands near $0.026 per gram and beats chicken breast
by roughly 30 percent per dollar of protein, which is the kind of result
the price-per-pound habit hides.

The `--score` flag applies a digestibility haircut the way published
PDCAAS tables do: lentils around 0.7, black beans 0.65, peanut butter
0.5, dairy and eggs and meat at the ceiling. The adjustment is applied
only where it changes a buying decision. `--table` runs the full ranked
list and names the cheapest and priciest usable grams. `--compare` puts
two price/gram pairs head to head (a tie exits 1 so a CI gate can catch
it), `--json` feeds scripts, and a zero price, a zero gram count, or a
score outside (0, 1.0] is refused at the flag.

Standard library only, offline, nothing leaves the machine.

The method, the digestibility adjustments, and the audit this defaults
set follows are written up on HackedSelf: https://hackedself.com/nutrition/cheapest-protein-sources-cost-per-gram/

## License

MIT
