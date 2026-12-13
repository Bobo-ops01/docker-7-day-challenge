# Day 3: Serve a Site with a Docker Bind Mount

For Day 3, I mounted the `day-3` directory from my computer into an Apache container. This let the container serve `index.html` directly from the host folder.

## Run the bind-mount example

Run these commands from the `day-3` directory:

```bash
docker run -d --name my-volume-site \
  -p 8081:80 \
  -v "$(pwd)":/usr/local/apache2/htdocs/ \
  httpd:latest
```

Port `8080` was already in use by my kind cluster, so I mapped host port `8081` to Apache's container port `80`. The site is available at `http://localhost:8081/`.

The `-v` option here creates a **bind mount**: the absolute path from `$(pwd)` on the host is mounted at Apache's document root in the container. This is different from a Docker-managed named volume.

To confirm the mount and check the container:

```bash
docker inspect my-volume-site
docker ps
```

The bind mount means edits to the host's `index.html` are available to Apache from the mounted directory without rebuilding an image.

## Dockerfile

The `Dockerfile` in this directory is a separate image-building approach: it copies `index.html` into an Apache image when the image is built. The bind-mount example above ran `httpd:latest` directly, so it did not build or use this Dockerfile.

## Cleanup

```bash
docker stop my-volume-site
docker rm my-volume-site
```
