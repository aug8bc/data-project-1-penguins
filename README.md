# data-project-1-penguins

## Pipeline purpose
Extracts penguin measurements from a CSV file, transforms them (removes duplicate
rows, rejects rows with missing species, island, or body mass, converts body mass
from grams to kilograms, and calculates the count and average body mass per species
and island), and loads the result into `output/summary.csv`.

## Data source
Palmer Penguins dataset (Horst, Hill and Gorman): Horst AM, Hill AP, Gorman KB (2020). palmerpenguins: Palmer Archipelago (Antarctica) penguin data. R package version 0.1.0. https://allisonhorst.github.io/palmerpenguins/. doi: 10.5281/zenodo.3960218.
The file `data/penguins_sample.csv` is a small hand-built
sample (9 rows) that follows the dataset's column format and includes one row with
missing values.

## Architecture diagram
![Architecture diagram](assets/architecture.png)

## Build command
```
docker build -t penguin .
```

## Run command
Runs the complete pipeline on the sample data:
```
docker run --rm -v "$(pwd)/output:/app/output" penguin
```
To run the published image without a build:
```
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/aug8bc/penguin:1.0.0
```

## Test command
```
docker run --rm penguin pytest
```

## Required configuration
None is required for the sample run.

Optional: the pipeline also loads the summary into MySQL when `DB_HOST` is set.
Copy `.env.example` to `.env` and set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`,
and `DB_NAME`. Then start MySQL and run the pipeline on the same Docker network:
```
docker network create etl-net
docker run -d --name etl-mysql --network etl-net \
  -e MYSQL_ROOT_PASSWORD="$(grep '^DB_PASSWORD=' .env | cut -d= -f2-)" \
  -e MYSQL_DATABASE=penguins mysql:8
docker run --rm --network etl-net --env-file .env \
  -v "$(pwd)/output:/app/output" penguin
```
Wait about 30 seconds after starting MySQL before the second `docker run`. The
data is saved in the table `penguin_summary`.

## Output location
`output/summary.csv`, in the folder mounted from your computer, so it remains
after the container finishes. Each run also prints metrics, for example:
`Run metrics: {'read': 9, 'rejected': 1, 'written': 3, 'seconds': 0.203}`

Example of the expected result:

+---------+-----------+---------------+------------------+
| species | island    | penguin_count | avg_body_mass_kg |
+---------+-----------+---------------+------------------+
| Adelie  | Biscoe    |             2 |              3.5 |
| Adelie  | Torgersen |             3 |              3.6 |
| Gentoo  | Biscoe    |             3 |            4.883 |
+---------+-----------+---------------+------------------+

## Data and code credits
Data: Palmer Penguins dataset (see Data source). Code: written for this assignment,
released under the MIT License (see `LICENSE`). Claude was used for general guidance on this assignment and for troubleshooting purposes, in accordance with the same standards presented in the CLAUDE.md files from the labs.