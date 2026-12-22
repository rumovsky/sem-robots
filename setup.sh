#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .sitl
cd .sitl
touch COLCON_IGNORE

fetch() {
    if ! echo "$3  $2" | sha256sum --check --status 2>/dev/null; then
        curl -fL --retry 3 "$1" -o "$2"
        echo "$3  $2" | sha256sum --check
    fi
}

fetch https://firmware.ardupilot.org/Rover/stable-4.7.3/SITL_x86_64_linux_gnu/ardurover \
    ardurover dd30abdc809bc37fcf4f7319afe44f7b1e4ccb6019193e1914fcf9bd72d19ebc
chmod +x ardurover
revision=f116b03552d05c8d0b0bed5ed67033a1183121d1
fetch "https://codeload.github.com/ArduPilot/ardupilot_gazebo/tar.gz/$revision" \
    plugin.tar.gz 0f6db0f476248f64ecdc39ae9da602cf4d98511cc18bab4c829460a95aa2e94e
mkdir -p plugin
tar xzf plugin.tar.gz -C plugin --strip-components=1 \
    "ardupilot_gazebo-$revision/include" "ardupilot_gazebo-$revision/src"
c++ -std=c++17 -O1 -fPIC -shared -Iplugin/include \
    plugin/src/{ArduPilotPlugin,SocketUDP,Util}.cc \
    -o libArduPilotPlugin.so $(pkg-config --cflags --libs gz-sim8)
python3 -m venv venv
venv/bin/pip install -q 'MAVProxy==1.8.74' 'numpy<2' future
