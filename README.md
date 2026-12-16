# Pauliceia: vgiws

The VGI (Volunteered Geographic Information) Web Service is the API behind the collaborative part of the platform, where researchers and volunteers add historical data about São Paulo.

It manages:

- **users**: registration, login (also with Google and Facebook) and curators;
- **layers**: creation from shapefiles, with name, description, references, keywords and temporal columns (the period each record existed);
- **features**: the records of each layer, and the **changesets** that keep the history of every collaborative edit;
- **notifications** between users.

The data is stored in a PostgreSQL/PostGIS database. When a layer is created or removed, vgiws asks [geoserver-rest](https://github.com/pauliceia/geoserver-rest) to publish it in GeoServer or remove it from there, so that the front end can show it on the map.

```
front end ──> vgiws ──> PostGIS
                └─────> geoserver-rest ──> GeoServer
```

## How to contribute

Thank you for your interest in contributing to Pauliceia 2.0. Before opening an issue or a pull request, read the guidelines in [CONTRIBUTING.md](https://github.com/pauliceia/issues/blob/master/CONTRIBUTING.md).

## Requirements

It is written in Python 3.7, with the Tornado web framework.

- Docker with Docker Compose v2 (`docker compose version`)

The service runs in the image `pauliceia/api-vgiws`, which has Python, GDAL and the dependencies of `requirements.txt`. There is no need to install them.

## How to run

### With the full platform (recommended)

Follow the README of [pdc](https://github.com/pauliceia/pdc), which sets up the whole platform (database, GeoServer, geoserver-rest, GeocodingAPI and front end) and runs this repository in the container `pauliceia_vgimws`. The API answers at `http://localhost:3001`.

### Standalone

Useful to work only on the API. Layers are not published in GeoServer in this mode.

1. Create the settings files from the samples:

   ```sh
   cp settings/SAMPLE_accounts.py settings/accounts.py
   cp settings/SAMPLE_db_settings.py settings/db_settings.py
   ```

   In `settings/accounts.py`, set the secrets used to sign the login tokens and the session cookies. Locally, any text works.

   ```python
   __JWT_SECRET__ = "<random text>"
   __JWT_ALGORITHM__ = "HS256"
   __COOKIE_SECRET__ = "<another random text>"
   ```

   In `settings/db_settings.py`, fill in only the debug block. The values match the database created in step 2: the name of its container, the user, password and database set in `docker run`, and the internal port of PostgreSQL:

   ```python
   __DEBUG_PGSQL_CONNECTION_SETTINGS__ = {
       "HOSTNAME": "vgiws_db",
       "USERNAME": "postgres",
       "PASSWORD": "postgres",
       "DATABASE": "pauliceia_test",
       "PORT": 5432
   }
   ```

   Leave the other blocks empty: they are used only in production and for GeoServer. 

2. Start a database and the API in the same Docker network:

   ```sh
   docker network create vgiws
   docker run -d --name vgiws_db --network vgiws \
     -e POSTGRES_USER=postgres -e POSTGRES_PASS=postgres \
     -e POSTGRES_DBNAME=pauliceia_test -e POSTGRES_MULTIPLE_EXTENSIONS=postgis,unaccent \
     kartoza/postgis:11.0-2.5
   docker run -d --name vgiws --network vgiws -p 8888:8888 -v "$PWD:/usr/src/vgiws" \
     pauliceia/api-vgiws:0.0.7 python -u main.py --debug=True --publish_layers_in_geoserver=False
   ```

   This creates two containers in the network `vgiws`: `vgiws_db`, the database, and `vgiws`, the API running the code of your folder at `http://localhost:8888`. If they already exist, start them with `docker start vgiws_db vgiws` (or remove them with `docker rm -f vgiws vgiws_db` to start over). 

3. When the database is ready (`docker logs vgiws_db` shows `postgres ready`), create the tables and the test data:

   ```sh
   docker exec -it vgiws python tests/util/clean_db.py --debug=True
   curl "http://localhost:8888/api/reference/?reference_id=1050"
   ```

   The `curl` must return the reference `"BookA"` of the test data. An empty list (`"features": []`) means that the tables are empty: run `clean_db.py` again.

   `clean_db.py` **deletes** the tables of the test database and creates them again with the test data, including the user `admin@admin.com` (password `admin`).

To stop: `docker stop vgiws vgiws_db`. To start again: `docker start vgiws_db vgiws`.

## Documentation

- [API documentation](doc/api/README.md): each resource (users, layers, features, changesets, references, keywords, notifications...), with parameters, examples and errors
- [Server documentation](doc/server/README.md): database connection and tests
- [Settings](doc/settings/settings.md)

## Troubleshooting

**`clean_db.py` stops with "it only works with a test database".** The debug block of `settings/db_settings.py` is empty (usually overwritten by the sample) or points to a database whose name does not end with `_test`. Fill it in as in step 1 of [Standalone](#alone-without-the-rest-of-the-platform).

**The API cannot connect to the database (name resolution or connection refused).** `HOSTNAME` in `db_settings.py` must be the name of the database container (`pauliceia_postgis` in pdc, `vgiws_db` when running alone), and both containers must be in the same Docker network.

**Every request fails with `relation ... does not exist`.** The tables were not created: run `clean_db.py --debug=True`.

**Creating a layer fails with `Fiona was not able to read it` or `column "nan" does not exist`.** The shapefile has a line with a single point or a record without geometry. Remove those records and upload it again.

## Pauliceia 2.0

Pauliceia 2.0 is an open source, collaborative web platform to map the history of São Paulo between 1870 and 1940. It is developed by the [Hímaco group](https://himaco.unifesp.br) (História, Mapas e Computadores, UNIFESP), and this service was originally created by researchers of INPE (Instituto Nacional de Pesquisas Espaciais).

## License

This project is licensed under the [MIT License](LICENSE).
