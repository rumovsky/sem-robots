#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
source install/local_setup.bash
export GZ_SIM_SYSTEM_PLUGIN_PATH="$PWD/.sitl:${GZ_SIM_SYSTEM_PLUGIN_PATH:-}"
exec ros2 launch mobile_arm lab.launch.py "$@"
