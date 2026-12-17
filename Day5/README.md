# Day 5: Flask and MySQL with Docker Compose

This project runs a small Flask web application and a MySQL database as two
services managed by Docker Compose. The Flask app connects to MySQL using the
Compose service name `database`.

## Project files

- `app.py` contains the Flask route and its MySQL connection.
- `Dockerfile` builds the Flask application image.
- `docker-compose.yml` defines the app and database services and a persistent
  volume for MySQL data.
- `requirements.txt` lists the pinned Python dependencies.

## Start the application

From this directory, build the app image and start both services:

```bash
docker compose up -d --build
docker compose ps
```

Open [http://localhost:5000](http://localhost:5000). When the database is
available, the page displays a successful MySQL connection message. On a
first start, MySQL may need time to initialize; refresh the page if it shows
the database-not-ready message.

View output from both services, or just one:

```bash
docker compose logs
docker compose logs app
docker compose logs database
```

## Compose networking and storage

Compose creates a private network for the services. The Flask container
connects to MySQL at hostname `database`, the database service name; its IP
address can change when containers are recreated. MySQL's ports are not
published to the host, while Flask is available on host port `5000`.

The `mysql_data` named volume stores the database files outside the database
container, so the data remains when the containers are removed.

## Stop and clean up

Stop the services but keep their containers:

```bash
docker compose stop
```

Remove the containers and Compose network:

```bash
docker compose down
```

The named database volume is retained by default. To delete it and its data
as well, run:

```bash
docker compose down -v
```

The database password in `docker-compose.yml` is for this local learning
exercise only. Do not use it as a production credential.
