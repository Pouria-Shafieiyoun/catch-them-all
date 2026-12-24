import math

import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist


class TurtleController(Node):
    def __init__(self) :
        super().__init__('controller')
        self.x = None
        self.y = None
        self.theta = None
        self.linear_velocity = None
        self.angular_velocity = None

        self.declare_parameter('target_x', 8.0)
        self.declare_parameter('target_y', 8.0)

        self.target_x = self.get_parameter('target_x').value
        self.target_y = self.get_parameter('target_y').value

        self.pose_subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.get_logger().info('Subscriber_Controller Node has been started.')

        self.pose_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        self.timer = self.create_timer(0.2, self.publish_speeds)

        self.get_logger().info('Publisher_Controller Node has been started.')


    def pose_callback(self, msg: Pose):
        
        self.x,self.y,self.theta, self.linear_velocity, self.angular_velocity = msg.x, msg.y, msg.theta, msg.linear_velocity, msg.angular_velocity


    def compute_distance(self):
        """diese Mthode berechnet den Abstand zwischen Turtle1 und dem Zielpunkt (target_x, target_y), Bneutze dabei Pythagoras"""
        
        if self.x is None or self.y is None:
            return None
        
        return ((self.x - self.target_x) ** 2 + (self.y - self.target_y) ** 2) ** 0.5

    

    def compute_angle(self):
        """diese Methode berechnet den Winkel zwischen Turtle1 und dem Zielpunkt (target_x, target_y)"""
        
        if self.x is None or self.y is None:
            return None
        
        return math.atan2(self.target_y - self.y, self.target_x - self.x)

    def normalize_angle(self, angle):
        """Holt einen Winkel in den Bereich [-pi, pi] zurück."""
        while angle > math.pi:
            angle -= 2 * math.pi
        while angle < -math.pi:
            angle += 2 * math.pi
        return angle

    def compute_speeds(self):
        """diese Methode liefert die Speeds (linear.x, angular.z) """

        verstaerkung = 2
        self.linear_speed = verstaerkung * self.compute_distance()
        self.angular_speed = verstaerkung * self.normalize_angle(self.compute_angle() - self.theta)
        return self.linear_speed, self.angular_speed

    def publish_speeds(self):
        """diese Methode publisht die Geschwindigkeit an Turtle1"""

        if self.x is None or self.y is None:
            return

        distance = self.compute_distance()

        if distance < 0.1:
            self.get_logger().info('Turtle has reached the target point.')
            self.linear_speed = 0.0
            self.angular_speed = 0.0

            self.pose_publisher.publish(Twist())
            return
        
        linear_speed, angular_speed = self.compute_speeds()
        msg = Twist()

        msg.linear.x = linear_speed
        msg.linear.y = 0.0
        msg.linear.z = 0.0

        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = angular_speed

        self.pose_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = TurtleController()
    rclpy.spin(node)
    
    rclpy.shutdown()

if __name__ == '__main__':
    main()