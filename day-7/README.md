# Day 7: Publishing an Image to Docker Hub

Until today, every image I ran came from someone else or stayed on my own
machine. Today I published my Day 5 Python app to Docker Hub, pulled it back,
versioned it, and ran it with Docker Compose using the published image.

## What I learned

- Docker Hub is a cloud-hosted registry for storing and sharing container
  images.
- `docker push` uploads an image to a registry; `docker pull` downloads one.
- An image name includes a Docker Hub account or organization, repository,
  and optional tag.
- Tags are names for image versions; they do not create a separate copy of
  the image.
- Compose can run a published image without needing the application's source
  code or Dockerfile on the deployment machine.

## Docker Hub and my account

A container registry stores images and makes them available to users with
the required access. Docker Hub is similar to GitHub in that both provide
accounts and repositories for sharing work, but Docker Hub stores container
images while GitHub primarily stores source code.

I created a Docker Hub account with the username `gbobok`. My public image
repository is [`gbobok/my-python-app`](https://hub.docker.com/r/gbobok/my-python-app).

![Docker Hub profile](screenshots/01-dockerhub-profile.png)

## Logging in safely

I authenticated from the terminal with:

```bash
docker login -u gbobok
```

I used a Docker Hub personal access token at the password prompt, with
read-and-write permissions so I could push. A read-only token can pull public
images but cannot push. Docker reported `Login Succeeded`.

Docker warned that this environment stores credentials in
`~/.docker/config.json` without a credential helper. Do not share that file
or commit it to Git. Use a credential helper where available, keep access
tokens private, and revoke a token if it may have been exposed. Never put a
token in a command, README, screenshot, or source file.

![Docker login succeeded](screenshots/02-docker-login.png)

## Naming the image

The usual image name format is:

```text
username/repository:tag
```

For this project:

- `gbobok` is my Docker Hub namespace.
- `my-python-app` is the image repository.
- `latest` and `v1.0` are tags.

If a tag is omitted, Docker uses `latest`. That tag is a movable label, not a
guarantee that the image is the newest or a particular release. A versioned
tag such as `v1.0` makes it clearer which image a deployment should use and
helps with rollbacks.

## Building and pushing the image

From the Day 5 application directory, I built the image and checked the local
image list:

```bash
cd ~/docker-7-day-challenge/Day5
docker build -t gbobok/my-python-app:latest .
docker images
```

The `-t` option tags the image with its Docker Hub name. The Docker Hub
namespace in the image name determines where a push will be made; the build
can succeed locally even if the namespace belongs to someone else, but that
account will not authorize my push.

I uploaded the image with:

```bash
docker push gbobok/my-python-app:latest
```

![Building the image](screenshots/03-build.png)

![Pushing the image](screenshots/04-push.png)

Docker images are made of layers. The registry can reuse layers it already
has, so Docker may report that a layer was mounted or already exists instead
of uploading it again. When I pushed the `v1.0` tag later, the layers were
already present and the push completed quickly.

## Verifying the Docker Hub repository

I checked the public repository page and confirmed the image tag, digest, and
last-updated information. Since the repository is public, another user can
pull it without logging in:

```bash
docker pull gbobok/my-python-app:latest
```

![Published Docker Hub repository](screenshots/05-repository.png)

## Pulling the image back

To confirm I could retrieve the image from the registry, I removed the local
tag, checked the image list, and pulled it again:

```bash
docker rmi gbobok/my-python-app:latest
docker images
docker pull gbobok/my-python-app:latest
docker images
```

The digest after the pull matched the digest from the push. Docker may still
reuse layers that are present locally, even when the image tag itself has
been removed.

![Pulling the image from Docker Hub](screenshots/07-pull.png)

## Adding a version tag

I added a release-style tag to the image and pushed it:

```bash
docker tag gbobok/my-python-app:latest gbobok/my-python-app:v1.0
docker push gbobok/my-python-app:v1.0
```

Both tags refer to the same image content at this point; adding a tag does
not rebuild or duplicate the image. `latest` can move when another image is
pushed under that tag, while `v1.0` identifies the version I chose to
publish.

![Docker Hub image tags](screenshots/06-tags.png)

![Pushing the v1.0 tag](screenshots/06a-tag-push.png)

## Running the published image with Compose

In `Day5/docker-compose.yml`, I changed the app service from building the
local Dockerfile:

```yaml
build: .
```

to using the published version:

```yaml
image: gbobok/my-python-app:v1.0
```

The app's port, environment variables, and dependency on the database stayed
the same. To make Compose pull the app image rather than reuse either local
tag, I stopped the stack and removed both local tags before starting it:

```bash
docker compose down
docker rmi gbobok/my-python-app:v1.0 gbobok/my-python-app:latest
docker compose up -d
docker compose ps
```

Both tags needed to be removed because they referred to the same local image.
With the app image absent, Compose pulled `gbobok/my-python-app:v1.0` from
Docker Hub. `docker compose ps` showed the app and database services running,
and I checked the app at [http://localhost:5000](http://localhost:5000).
The page displayed `Connected to MySQL successfully!`.

![Compose services running](screenshots/08-compose-ps.png)

![Application working in the browser](screenshots/09-browser.png)

Someone deploying this app does not need my Python source or Dockerfile to
run the published image. They need a Compose file that names the image and
provides the required configuration. Anyone who wants to rebuild or modify
the app still needs the source and build instructions.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Push denied | Confirm the image namespace is yours and the access token has write permission |
| Image not found | Check the username, repository name, and tag |
| Pull test did not download | Check whether another local tag still refers to the same image |
| App container restarts | Run `docker compose logs app` and check its configuration |
| App says MySQL is not ready | Run `docker compose logs database`; MySQL may still be initializing |
| Authentication fails | Check the token and its permissions; revoke and replace it if exposed |

Useful diagnostic commands:

```bash
docker images
docker compose ps
docker compose logs
docker compose pull
```

## Answers in my own words

**What is Docker Hub?**

A cloud registry where developers store, share, and download container
images.

**What is the difference between `docker push` and `docker pull`?**

Push uploads an image from my machine to a registry; pull downloads an image
from a registry to my machine.

**What are image layers?**

Layers are parts of an image created as the Dockerfile builds it. Reusing
layers already present in a registry avoids uploading the same data again.

**What is the purpose of image tags?**

Tags label images, often to identify versions. A version tag helps make
deployments predictable; a tag is not a separate copy of the image.

**What is the difference between `build:` and `image:` in Compose?**

`build:` tells Compose to build from a Dockerfile. `image:` names an image to
run, which Compose can pull if it is not already local.

**Why is Docker Hub useful when deploying applications?**

It lets a deployment machine pull a published image by name instead of
requiring the source code and Dockerfile to build it there.

## Takeaway

Publishing an image let me pull and run my Day 5 app on a machine without
rebuilding it from source. Version tags make it easier to choose a specific
release, while Compose still connects the app to its database.
