# Day 2: Build Your Own Whale (custom image with a Dockerfile)

I wrote a Dockerfile that starts from the official Apache image (`httpd:2.4`) and copies in my own `index.html`, built it into an image, and ran it as a container.

## Commands

    docker build -t my-first-site .
    docker run -d -p 8081:80 --name my-site my-first-site
    docker ps
    docker port my-site

## Port note

The brief uses `-p 8080:80`, but port 8080 on my machine was already used by my kind cluster, so the container failed to start with "port is already allocated". I used host port 8081 instead, so the page is at `http://localhost:8081`.
