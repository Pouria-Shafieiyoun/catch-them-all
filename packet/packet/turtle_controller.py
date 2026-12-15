import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose


class TurtleController(Node):
    def __init__(self) :
        super().__init__('controller')

        self.pose_subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.get_logger().info('Subscriber_Controller Node has been started.')


    def pose_callback(self, msg: Pose):
        msg = Pose()
        x,y,theta, linear_velocity, angular_velocity = msg.x, msg.y, msg.theta, msg.linear_velocity, msg.angular_velocity
        return x,y,theta, linear_velocity, angular_velocity



def main(args=None):
    rclpy.init(args=args)
    node = TurtleController()
    rclpy.spin(node)
    
    rclpy.shutdown()

if __name__ == '__main__':
    main()