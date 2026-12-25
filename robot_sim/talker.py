import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.pub = self.create_publisher(String, 'chatter', 10)
        self.create_timer(1.0, self.say_hello)

    def say_hello(self):
        msg = String()
        msg.data = 'hello robot'
        self.pub.publish(msg)

def main():
    rclpy.init()
    rclpy.spin(Talker())

if __name__ == '__main__':
    main()
