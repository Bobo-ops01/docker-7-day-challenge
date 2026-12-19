# Connecting Python and MySQL Containers with Docker Compose

*Day 5 of my 7-day Docker challenge*

Yesterday I ran a website and a database side by side with Docker Compose, but
the website did not talk to the database. Today I connected a Python app in
one container to MySQL in another and displayed the result in a browser.

## What I built

```text
Browser -> Python (Flask) container -> MySQL container
```

The project has four files: `app.py` (the Flask app), `requirements.txt` (its
Python libraries), `Dockerfile` (the recipe for the app image), and
`docker-compose.yml` (the services and their configuration).

## The Python app

`requirements.txt` pins the dependencies used by the app:

```text
Flask==3.1.0
mysql-connector-python==9.1.0
```

Flask handles the web request, and `mysql-connector-python` lets Python
connect to MySQL. The homepage in `app.py` reads its database settings from
environment variables, with local-development defaults:

```python
conn = mysql.connector.connect(
    host=os.environ.get("DB_HOST", "database"),
    user=os.environ.get("DB_USER", "root"),
    password=os.environ.get("DB_PASSWORD", "changeme123"),
    database=os.environ.get("DB_NAME", "mydb"),
)
cursor = conn.cursor()
cursor.execute("SELECT 'Connected to MySQL successfully!' AS message")
result = cursor.fetchone()
```

`DB_HOST` defaults to `database`, the Compose service name. The query returns
a success message after the app reaches MySQL and executes SQL; it is a
connectivity check, not a read from a table containing application data. If a
MySQL connection error occurs, the page displays “Database not ready yet.”

At the bottom of `app.py`, Flask listens on `0.0.0.0` at port `5000`.
Listening on all container interfaces allows Docker to forward requests from
the host into the app container.

## The Dockerfile

I built an app image from the official Python slim image:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
```

- `FROM` selects the base Python image.
- `WORKDIR` sets the working directory inside the image.
- `COPY requirements.txt .` and `RUN pip install ...` install the dependencies.
- `COPY app.py .` adds the application code.
- `EXPOSE 5000` documents the port used by the app; Compose publishes it to
  the host.
- `CMD` starts the Flask application when the container runs.

Installing requirements before copying the app lets Docker reuse the
dependency-installation layer when only `app.py` changes.

## The Compose file

The Compose file defines the app and database services:

```yaml
services:
  app:
    build: .
    ports:
      - "5000:5000"
    environment:
      DB_HOST: database
      DB_USER: root
      DB_PASSWORD: changeme123
      DB_NAME: mydb
    depends_on:
      - database

  database:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: changeme123
      MYSQL_DATABASE: mydb
    volumes:
      - mysql_data:/var/lib/mysql

volumes:
  mysql_data:
```

`build: .` tells Compose to build the app image from the Dockerfile in this
directory. The database uses the official `mysql:8.0` image. The app gets its
connection settings through environment variables, and `depends_on` starts
the database service before the app. It does not wait for MySQL to finish
initializing, so the first browser request may show “Database not ready yet.”

The password is a simple value for this local learning exercise only. A
production project should use a securely managed secret instead.

## Building and starting the services

From the `Day5` directory, I ran:

```bash
docker compose up -d --build
docker compose ps
```

Compose builds the Flask image, downloads the MySQL image if it is not already
available locally, creates a default network and named volume, then starts
both containers. `docker compose ps` shows the service status and published
ports. The app is available on host port `5000`; MySQL's ports are not
published to the host.

Opening [http://localhost:5000](http://localhost:5000) displays
“Connected to MySQL successfully!” once the database is ready.

To inspect service output:

```bash
docker compose logs
docker compose logs app
docker compose logs database
```

## How the containers find each other

Compose puts both services on a private network and provides DNS there. The
app connects to MySQL using hostname `database`, which is the service name in
the Compose file. I do not need to look up the database container's IP
address, which may change when the container is recreated.

## Giving the database a permanent home

The `mysql_data` named volume is mounted at MySQL's data directory,
`/var/lib/mysql`. Docker manages this storage outside the database container,
so removing the container does not remove the database files. This differs
from a bind mount, which maps a folder from the host into a container.

## Cleaning up

Stop the containers but keep them:

```bash
docker compose stop
```

Remove the containers and Compose network:

```bash
docker compose down
```

By default, `down` keeps the named volume and its data. To remove the volume
as well:

```bash
docker compose down -v
```

## Where this fits on AWS

A custom app image can be stored in Amazon ECR and run as an ECS task.
Configuration can be supplied to the task, with sensitive values managed by
AWS Secrets Manager rather than kept in a Compose file. In a deployed
application, the database would usually be Amazon RDS instead of a MySQL
container, and the app would connect to the RDS endpoint.

## Reflection

**What surprised me most?**

The containers can find each other by service name without me looking up
their IP addresses.

**Why use a named volume?**

It keeps database files when the database container is removed.

**Why does the Python app use `database` as its host?**

That is the service name in Compose, and Docker's network DNS resolves it to
the database container.

**What was the hardest part?**

Remembering that `depends_on` starts the database first but does not wait for
MySQL to be ready to accept connections.
