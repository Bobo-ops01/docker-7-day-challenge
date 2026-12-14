*Day 4 of my 7-day Docker challenge*

Yesterday, I used a volume to edit a website without rebuilding. But real applications are rarely one container. A typical web app has a web server and a database working together, and starting each with its own `docker run` command gets messy fast. Today I fixed that with Docker Compose.

## What Docker Compose does

Docker Compose lets you describe a whole application in one file, called `docker-compose.yml`, and start everything with one command. Each container in the file is called a **service**.

## The file

```yaml
services:
  web:
    image: httpd:latest
    ports:
      - "8081:80"
    volumes:
      - .:/usr/local/apache2/htdocs/

  db:
    image: mysql:8
    environment:
      MYSQL_ROOT_PASSWORD: changeme123
      MYSQL_DATABASE: mydb
```

- `services:` is the list of containers that make up the app.
- `web` runs the official Apache image. `ports` forwards port 8081 on my machine to port 80 in the container, and `volumes` mounts my project folder where Apache serves its pages, the same trick as yesterday. I used 8081 because 8080 was already taken by another container.
- `db` runs the official MySQL 8 image. `environment` passes settings into the container: a root password (a throwaway for this exercise) and a database name, so MySQL creates `mydb` when it first starts.

**📷 INSERT IMAGE 1 HERE: `1-folder.png`**  
**Title:** The project folder with both files  
**Alternative text:** Terminal showing ls in the Day4 folder, listing docker-compose.yml and index.html

## Starting everything

```bash
docker compose up -d
```

One command did four things. It pulled the `mysql:8` image, which wasn't on my machine yet and took about 150 seconds. It created a private network called `day4_default`. Then it started two containers, `day4-web-1` and `day4-db-1`. The names come from the folder, the service name and a number.

**📷 INSERT IMAGE 2 HERE: `2-compose-up.png`**  
**Title:** docker compose up -d starting both services  
**Alternative text:** Terminal output of docker compose up -d showing the mysql:8 image pulled, the day4_default network created, and the day4-web-1 and day4-db-1 containers started

`docker compose ps` showed both services running. The web container listed `8081->80`, and the database listed only its own ports (`3306` and `33060`), which means it can't be reached from my browser, only from inside the Compose network. Visiting `http://localhost:8081` showed my page, served by Apache.

**📷 INSERT IMAGE 3 HERE: `3-compose-ps.png`**  
**Title:** Both containers running  
**Alternative text:** Terminal output of docker compose ps showing day4-web-1 and day4-db-1 both Up, with port 8081 mapped to 80 on the web container

**📷 INSERT IMAGE 4 HERE: `4-browser.png`**  
**Title:** The website served by the web container  
**Alternative text:** Browser at localhost:8081 showing the heading "Welcome to my Docker Compose website!" with a whale emoji, and two lines of text

## The network I never created

Compose put both services on the `day4_default` network automatically. On that network, containers find each other by **service name**. If my website needed the database, it would connect to the hostname `db`, with no IP address to look up. That matters because container IP addresses change every time a container restarts, while names stay the same.

## Reading the logs

```bash
docker compose logs
```

This showed both services in one view, each line labelled `db-1` or `web-1`. The database printed far more output, because MySQL sets up its files and creates `mydb` the first time it starts. Apache only logged that it had started and the requests my browser made. You can also look at one service with `docker compose logs web` or `docker compose logs db`.

**📷 INSERT IMAGE 5 HERE: `5-logs.png`**  
**Title:** Combined logs from both services  
**Alternative text:** Terminal output of docker compose logs showing db-1 and web-1 lines, including MySQL initialising and creating the database mydb

## Editing live

After the site was running, I noticed a typo on my page. I fixed it in `index.html` and refreshed the browser, and the corrected text appeared straight away, with no restart. That's the volume from the compose file at work.

## Cleaning up

```bash
docker compose stop
docker compose down
```

`stop` halts the containers but leaves them in place, so they show as `Exited` and can start again. `down` stops them and removes the containers and the network. Either way my files were safe, because they live in my project folder.

**📷 INSERT IMAGE 6 HERE: `6-cleanup.png`**  
**Title:** After cleanup: only my other containers remain  
**Alternative text:** Terminal output showing docker compose stop, ps -a, down, and docker ps -a listing only two monitoring-demo containers

## Where this fits on AWS

A Compose file is a local way to describe containers that run together. On Amazon ECS, the closest idea is a task definition, which lists the containers that run together in one task. Containers in the same task communicate differently from Compose services: in the `awsvpc` network mode, they reach each other through `localhost`, not by service name. In a real AWS deployment, the database would usually be a managed service such as Amazon RDS, not a container.

## Reflection

**What surprised me most about Docker Compose?**  
One command started everything, and Docker created a private network on its own, so the containers could find each other without any setup from me.

**Why is Compose better than several `docker run` commands?**  
The whole setup lives in one readable file that I can start, stop and share, instead of long commands I'd have to remember.

**What is the difference between `docker compose stop` and `docker compose down`?**  
`stop` halts the containers but keeps them, while `down` stops and removes them along with the network.

**Which part was the most difficult?**  
Keeping track of ports. Port 8080 was already used by my monitoring cluster, so I switched to 8081, and I had to remember the database's ports aren't published to my machine.
