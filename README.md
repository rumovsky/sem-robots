# Мобильный манипулятор

Шестиколёсная платформа с бортовым поворотом и шестью осями руки. ArduRover SITL через ArduPilotPlugin управляет левым и правым бортами. Команды для руки поступают из ROS 2 через ros_gz_bridge в контроллеры положения Gazebo. Обе системы работают с одной моделью.

[Демонстрация в RViz2](demo.mp4) · 22 с

За время записи платформа прошла 1,63 м и повернула на 43°. Все шесть суставов выполнили цикл во время движения. На записи справа показаны команды MAVProxy и данные из `/odom`, `/joint_states` и TF. Панель добавлена для демонстрации.

## Подготовка

Ubuntu 22.04 x86-64, ROS 2 Humble, Gazebo Harmonic. Подключить репозитории [ROS 2](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) и [Gazebo](https://gazebosim.org/docs/harmonic/install_ubuntu/). Для этой связки нужен [мост Harmonic](https://gazebosim.org/docs/harmonic/ros_installation/), который конфликтует с пакетами ros-humble-ros-gz для Fortress.

Из корня репозитория в Bash выполнить

```bash
sudo apt update
sudo apt install build-essential cmake pkg-config curl python3-venv python3-colcon-common-extensions \
  ros-humble-ros-base ros-humble-xacro ros-humble-robot-state-publisher ros-humble-rviz2 \
  ros-humble-ros-gzharmonic-bridge ros-humble-ros-gzharmonic-sim \
  gz-sim8-cli libgz-sim8-plugins libgz-sim8-dev rapidjson-dev
./setup.sh
source /opt/ros/humble/setup.bash
colcon build
```

Скрипт загружает ArduRover 4.7.3 и исходники ardupilot_gazebo, проверяет SHA-256, собирает ArduPilotPlugin и устанавливает MAVProxy в локальное окружение `.sitl`.

## Запуск

В первом терминале запустить симуляцию, мост, robot_state_publisher и RViz2.

```bash
./start.sh
```

В Gazebo модель называется `mobile_arm`. Для крупного плана удобно использовать RViz2, где камера следует за платформой. Вариант `./start.sh gui:=false` оставляет только окно RViz2. Для запуска без окон добавить `rviz:=false`.

Во втором терминале подключить SITL и MAVProxy.

```bash
./sitl-start.sh
```

Пока идёт калибровка, оставить робота неподвижным. Дождаться сообщений о готовности EKF и задании начала координат (`origin set`). В MAVProxy выполнить по очереди

```text
mode manual
rc 1 1500
rc 3 1500
arm throttle
```

После подтверждения ARMED подать `rc 3 1600`. Если IMU ещё калибруется, дождаться готовности и повторить `arm throttle`.

Во время движения в третьем терминале запустить цикл руки. Суставы последовательно меняют позу и возвращаются в ноль.

```bash
source /opt/ros/humble/setup.bash
./arm.py
```

Для поворота кратко дать в MAVProxy `rc 1 1600`, для возврата к прямому движению — `rc 1 1500`. Для остановки выполнить

```text
rc 3 1500
disarm
```

## Проверка

В RViz2 фиксированная система координат — `odom`. Включить слой TF для просмотра осей. Положение базы поступает из Gazebo, трансформации звеньев вычисляются по фактическим углам из `/joint_states`. Команды `/arm/j1` … `/arm/j6` задаются в радианах.

```bash
ros2 topic pub --once /arm/j1 std_msgs/msg/Float64 '{data: 0.6}'
ros2 topic echo --once /joint_states
ros2 run tf2_ros tf2_echo odom tool
```

Основание руки закреплено на площадке соединением `arm_mount`. Для звеньев использованы цилиндры и параллелепипеды, инерция рассчитывается из массы и размеров. Углы плеча, локтя и запястья ограничены, скорость приводов руки ограничена до 0,95 рад/с.

За основу взяты [настройки Wild Thumper](https://github.com/asmaslov/ros2_ws/tree/5b143ecdd626c21a7156915a66c328a966fe4a56) и [ArduPilotPlugin](https://github.com/ArduPilot/ardupilot_gazebo/tree/f116b03552d05c8d0b0bed5ed67033a1183121d1). Геометрия шасси и руки описана в Xacro.
