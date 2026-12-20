# Docker 7-Day Challenge

My seven-day Docker learning challenge, with the commands, screenshots, and
write-ups for each day.

## Challenge progress

- [Day 1: Docker basics](day-1/)
- [Day 2: Dockerfiles](day-2/)
- [Day 3: Docker volumes](day-3/)
- [Day 4: Docker Compose](Day4/)
- [Day 5: Flask and MySQL with Docker Compose](Day5/)
- [Day 6: Docker networking](day-6/)
- [Day 7: Publishing an image to Docker Hub](day-7/)

## Day 1

### Task 2: Prepare your machine
![docker version showing the client and server on 29.9.3](day-1/screenshots/task2-docker-version.png)

### Task 3: Is Docker alive?
![systemctl status docker showing active (running)](day-1/screenshots/task3-systemctl-status.png)

![docker info showing the full Server section](day-1/screenshots/task3-docker-info.png)

### Task 4: Run your first container
![docker run hello-world output](day-1/screenshots/task4-hello-world.png)

![docker run -it ubuntu bash pulling the image and entering the container](day-1/screenshots/task4-ubuntu.png)

### Task 5: Investigate your environment
![docker images output](day-1/screenshots/task5-docker-images.png)

![docker ps -a showing stopped and running containers](day-1/screenshots/task5-docker-ps-a.png)

### Task 6: Leave no zombies
![docker ps -a and docker images after cleanup](day-1/screenshots/task6-cleanup.png)
