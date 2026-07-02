#!/bin/bash

while true
do
    cp /home/khawla/cleaning_robot_ws/ai_data/robot.db \
       /var/lib/grafana-dbs/robot.db

    chown grafana:grafana /var/lib/grafana-dbs/robot.db

    sleep 2
done
