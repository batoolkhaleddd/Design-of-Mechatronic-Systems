import threading
import tkinter as tk

from builtin_interfaces.msg import Duration
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

JOINTS = ['joint1', 'joint2', 'joint3', 'joint4']
LIMIT = 1.57


class ArmPublisher(Node):

    def __init__(self):
        super().__init__('arm_slider_publisher')
        self.pub = self.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10
        )

    def send(self, positions):
        msg = JointTrajectory()
        msg.joint_names = JOINTS
        point = JointTrajectoryPoint()
        point.positions = [float(p) for p in positions]
        point.time_from_start = Duration(sec=0, nanosec=500_000_000)
        msg.points = [point]
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = ArmPublisher()
    threading.Thread(target=rclpy.spin, args=(node,), daemon=True).start()

    root = tk.Tk()
    root.title('Arm sliders (rad)')
    sliders = []

    def on_change(_=None):
        node.send([s.get() for s in sliders])

    for name in JOINTS:
        s = tk.Scale(
            root,
            from_=-LIMIT,
            to=LIMIT,
            resolution=0.01,
            orient=tk.HORIZONTAL,
            length=400,
            label=name,
            command=on_change,
        )
        s.set(0.0)
        s.pack(padx=10, pady=5)
        sliders.append(s)

    def reset():
        for s in sliders:
            s.set(0.0)

    tk.Button(root, text='Reset to 0', command=reset).pack(pady=10)
    root.mainloop()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
