# Docker Networking: Bridge Networks and Container DNS

*Day 6 of my 7-day Docker challenge*

Today I explored how Docker containers communicate on bridge networks, how
user-defined bridge networks provide name-based discovery, and how separate
networks isolate containers.

## What I learned

- Containers on Docker's default `bridge` network can communicate by IP
  address, but Docker does not provide the same automatic container-name DNS
  there.
- Containers on the same user-defined bridge network can resolve one another
  by container name.
- A container can be attached to more than one network.
- Containers on separate networks cannot communicate unless a network is
  shared or routing is configured.
- Docker Compose creates a project network for services defined in its
  Compose file.

## Testing the default bridge

I started two Alpine containers on Docker's default bridge:

```bash
docker run -d --name container1 alpine sleep 3600
docker run -d --name container2 alpine sleep 3600
```

The first attempt to inspect the IP with
`.NetworkSettings.IPAddress` returned an error because Docker stores the
address under the container's network entry. This command gets the address
for the default bridge:

```bash
docker inspect container1 --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

Pinging that IP from `container2` succeeded, but resolving `container1` by
name failed:

```bash
docker exec container2 ping -c 3 172.17.0.2
docker exec container2 ping -c 3 container1
```

The IP is assigned dynamically, so use the address reported by `docker
inspect` rather than expecting the example address above to stay the same.

Remove these two containers before reusing their names in the next exercise:

```bash
docker rm -f container1 container2
```

## Using a user-defined bridge network

I created a custom bridge network and started two containers on it:

```bash
docker network create --driver bridge my-custom-network
docker run -d --name container1 --network my-custom-network alpine sleep 3600
docker run -d --name container2 --network my-custom-network alpine sleep 3600
docker exec container2 ping -c 3 container1
```

This time, the ping by name succeeded. Docker's embedded DNS resolved
`container1` to its address on `my-custom-network`. The address can change;
the container name is the stable way for containers on the same user-defined
network to find one another.

## Connecting a container to another network

I started `container3` on the default bridge, connected it to the custom
network, inspected its network attachments, and disconnected it again:

```bash
docker run -d --name container3 alpine sleep 3600
docker network connect my-custom-network container3
docker inspect container3 --format '{{json .NetworkSettings.Networks}}'
docker network disconnect my-custom-network container3
docker inspect container3 --format '{{json .NetworkSettings.Networks}}'
```

The inspection showed `container3` attached to both networks after `connect`,
and only the default bridge after `disconnect`.

## Seeing network isolation

I created a separate bridge network and started another container on it:

```bash
docker network create isolated-network
docker run -d --name isolated-container --network isolated-network alpine sleep 3600
docker inspect isolated-container --format '{{(index .NetworkSettings.Networks "isolated-network").IPAddress}}'
```

From `container2`, a ping to `isolated-container` did not resolve, and a ping
to its inspected IP did not receive replies. The containers were attached to
different networks, so they had no shared Docker network for communication.

## Checking the Day 5 Compose network

The Day 5 app and database were still running on `day5_default`. Compose
commands need to run from the directory containing the Compose file:

```bash
cd ~/docker-7-day-challenge/Day5
docker compose ps
docker network inspect day5_default
docker network inspect day5_default --format '{{.Name}} | driver: {{.Driver}} | {{range .IPAM.Config}}subnet: {{.Subnet}} | gateway: {{.Gateway}}{{end}}'
docker network inspect day5_default --format '{{range .Containers}}{{.Name}}  {{.IPv4Address}}{{"\n"}}{{end}}'
```

Running `docker compose` from the repository root returned “no configuration
file provided” because the Compose file is in `Day5/`. The `day5_default`
network inspection showed both services attached. Within that Compose
network, the app uses the service name `database` instead of relying on the
database container's current IP address.

## Cleanup

When finished with the standalone networking exercise, remove only the
containers left after the tests and their user-defined networks:

```bash
docker rm -f container1 container2 container3 isolated-container
docker network rm my-custom-network isolated-network
```

This does not remove the Day 5 Compose stack. To stop and remove that stack
separately while keeping its named MySQL volume:

```bash
cd ~/docker-7-day-challenge/Day5
docker compose down
```

## Reflection

**Why did the first name-based ping fail?**

Those containers were on Docker's default bridge, which does not provide the
same automatic container-name resolution as a user-defined bridge.

**Why use a container name instead of an IP address?**

Docker can resolve the name on the shared user-defined network, while a
container's IP can change when it is recreated.

**What does a custom bridge network provide?**

It lets its attached containers communicate and discover each other by name.
Containers on a different network are isolated unless they share a network
or routing is configured.
