#!/usr/bin/env python3
import math
import time

import rclpy
from rclpy.parameter import Parameter
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64


POSES = [
    (2.5, (0.95, 0.39, 0.20, 0.65, 0.62, 1.10)),
    (3.0, (-0.85, -0.37, -0.45, -0.65, -0.70, -0.55)),
    (2.5, (0.00, 0.00, 0.00, 0.00, 0.00, 0.00)),
]


def main():
    rclpy.init()
    node = rclpy.create_node('arm_demo', parameter_overrides=[Parameter('use_sim_time', value=True)])
    joints = [f'j{i}' for i in range(1, 7)]
    pubs = [node.create_publisher(Float64, f'/arm/{j}', 1) for j in joints]
    state = {}

    def on_state(msg):
        state.update(zip(msg.name, msg.position))

    node.create_subscription(JointState, '/joint_states', on_state, 1)
    deadline = time.monotonic() + 15
    while not (all(j in state for j in joints) and all(p.get_subscription_count() for p in pubs)):
        if time.monotonic() > deadline:
            raise SystemExit('Проверьте симуляцию и ros_gz_bridge')
        rclpy.spin_once(node, timeout_sec=0.1)

    start = [state[j] for j in joints]
    now = node.get_clock().now
    for duration, target in POSES:
        begin = now()
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.02)
            t = min(1.0, (now() - begin).nanoseconds * 1e-9 / duration)
            weight = 0.5 - 0.5 * math.cos(math.pi * t)
            for pub, a, b in zip(pubs, start, target):
                pub.publish(Float64(data=a + weight * (b-a)))
            if t == 1.0:
                break
            time.sleep(0.02)
        start = target
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
