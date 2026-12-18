# Day 6: Docker Networking

Yesterday I connected a Python app to MySQL with Docker Compose. Today I
explored what makes that communication work: Docker networks.

## What is a Docker network?

A Docker network is a virtual network managed by Docker. Containers attached
to the same network can communicate, while containers on separate networks
are isolated from one another by default.

## Default networks

Docker starts with three built-in networks:

| Network | Driver | Purpose |
| --- | --- | --- |
| `bridge` | bridge | Default network for containers started without `--network` |
| `host` | host | Shares the host network namespace on Linux |
| `none` | null | Disables external container networking |

Other networks shown by `docker network ls`, such as `day5_default`, `kind`,
and the custom networks created below, are not built-in defaults.

## Default bridge: IP works, names do not

I started two Alpine containers without specifying a network, so Docker
attached them to the default `bridge`:

```bash
docker run -d --name container1 alpine sleep 3600
docker run -d --name container2 alpine sleep 3600
```

My first `docker inspect` format used `.NetworkSettings.IPAddress` and
returned an error. On this Docker version, the address is under the
container's network entry:

```bash
docker inspect container1 --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

The reported IP was `172.17.0.2`. Pinging that IP from `container2` succeeded
with no packet loss, but pinging `container1` by name failed with “bad
address.” The default bridge does not provide the same automatic
name-resolution behavior as a user-defined bridge. Container IPs are
dynamic, so use the address reported by `docker inspect`, not this example
value.

## Custom bridge: names work

I created a user-defined bridge and attached two containers:

```bash
docker network create --driver bridge my-custom-network
docker rm -f container1 container2
docker run -d --name container1 --network my-custom-network alpine sleep 3600
docker run -d --name container2 --network my-custom-network alpine sleep 3600
docker exec container2 ping -c 3 container1
```

The ping by name succeeded. Docker's embedded DNS on a user-defined network
resolved `container1` to its network address.

Inspecting the network showed:

- **Subnet:** `172.21.0.0/16`
- **Gateway:** `172.21.0.1`
- **Container addresses:** `container1` at `172.21.0.2/16` and `container2`
  at `172.21.0.3/16`

Network inspection is useful for troubleshooting: it shows which containers
are attached and their addresses. Service or container names are more
reliable than depending on addresses that may change.

## Connecting a running container to another network

I started `container3` on the default bridge, connected it to
`my-custom-network`, and inspected its attachments:

```bash
docker run -d --name container3 alpine sleep 3600
docker network connect my-custom-network container3
docker inspect container3 --format '{{json .NetworkSettings.Networks}}'
docker network disconnect my-custom-network container3
docker inspect container3 --format '{{json .NetworkSettings.Networks}}'
```

After connecting it had **two network attachments**: `bridge` and
`my-custom-network`. After disconnecting it had **one**, the default
`bridge`.

## Network isolation

I created another user-defined bridge and attached a container to it:

```bash
docker network create isolated-network
docker run -d --name isolated-container --network isolated-network alpine sleep 3600
docker inspect isolated-container --format '{{(index .NetworkSettings.Networks "isolated-network").IPAddress}}'
```

`isolated-container` received `172.22.0.2`. From `container2` on
`my-custom-network`, the name did not resolve and a ping to that IP received
no replies. The containers did not share a Docker network.

Network separation is useful for limiting which parts of an application can
communicate. For example, an app and database can share a network while a
separate service remains disconnected. A bridge network is not automatically
an internet-isolated network; Docker reports `Internal` separately in network
inspection.

## Docker Compose networking

The Day 5 stack was already running. I first tried `docker compose` from the
repository root, where there was no Compose file, and got “no configuration
file provided.” Running the commands from `Day5/` worked:

```bash
cd ~/docker-7-day-challenge/Day5
docker compose ps
docker network inspect day5_default
```

Compose created `day5_default` and attached both services. Its inspected
subnet was `172.19.0.0/16`, with gateway `172.19.0.1`; the app had
`172.19.0.3/16` and the database had `172.19.0.2/16`. The app connects to
MySQL using the service name `database`, not the database's current IP.
Compose networking uses service-name DNS so the address can change without
requiring an app configuration change.

## Answers in my own words

- **What is a Docker network?** A virtual network Docker uses to connect
  containers and manage their network isolation.
- **Default vs. custom bridge?** The default bridge allows IP communication,
  but user-defined bridges also provide automatic name-based discovery.
- **Host and none?** Host networking shares the host's network namespace;
  `none` disables external networking for the container.
- **Why does name resolution work on custom networks?** Docker's embedded
  DNS resolves container names on user-defined networks.
- **How does Compose help?** It creates a network for a project's services,
  which can find each other by service name.
- **What is isolation and why is it useful?** Separate networks limit
  container-to-container communication to components that share a network.

## Cleanup

The transcript I used to write this guide does not show the final cleanup
commands. When finished with the standalone networking exercise, remove its
containers and custom networks:

```bash
docker rm -f container1 container2 container3 isolated-container
docker network rm my-custom-network isolated-network
docker network ls
```

The Day 5 Compose stack is separate. If you also want to stop and remove its
containers and network while keeping the MySQL volume:

```bash
cd ~/docker-7-day-challenge/Day5
docker compose down
```

## Screenshots to add

The screenshot files are not included in this branch yet. Capture and add
them under `day-6/screenshots/` before embedding them in this write-up:

- `01-network-ls.png`
- `02-ping-ip.png`
- `03-ping-name-fails.png`
- `04-ping-name-custom.png`
- `05-inspect.png`
- `06-multi-network.png`
- `07-isolation.png`
- `08-compose-network.png`
- `09-cleanup.png`

## Takeaway

The default bridge let my containers reach each other by IP, but a
user-defined bridge made name-based communication work. Compose uses that
same service-name discovery so containers can keep communicating even when
their IP addresses change.
