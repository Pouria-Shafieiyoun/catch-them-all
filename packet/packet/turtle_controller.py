import math
from rclpy.qos import QoSProfile,QoSDurabilityPolicy
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist
from interface.msg import Turtle,TurtleArray
from interface.srv import CatchTurtle


class TurtleController(Node):
    def __init__(self) :
        super().__init__('turtle_controller')


        qos = QoSProfile(depth=10,durability=QoSDurabilityPolicy.TRANSIENT_LOCAL)
        self.x = None
        self.y = None
        self.theta = None
        self.linear_velocity = None
        self.angular_velocity = None

        self.target_x = None
        self.target_y = None
        self.target_name = None
        

        self.declare_parameter('catch_closest_turtle_first', True)
        self.catch_closest = self.get_parameter('catch_closest_turtle_first').value

        
        

        self.pose_subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.get_logger().info('Subscriber_Controller Node has been started.')

        self.pose_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        self.timer = self.create_timer(0.2, self.publish_speeds)

        self.get_logger().info('Publisher_Controller Node has been started.')

        self.subscribe_alive_turtle = self.create_subscription(TurtleArray, '/alive_turtles', self.call_intercept, qos)
        self.get_logger().info('i can see now the alive turtles via subsriber of alive_turtles')

        self.client_ = self.create_client(CatchTurtle,'/catch_turtle')
        while not self.client_.wait_for_service(timeout_sec=0.5):
            self.get_logger().info('server is not avaible, waiting again...')

        self.req = CatchTurtle.Request()
        self.catch_pending = False

    def send_req(self):
        """hier muss die Anfrage an Server gesendet werden"""
        name_of_turtle = self.target_name
        self.req.name = name_of_turtle
        self.future = self.client_.call_async(self.req)
        self.future.add_done_callback(self.catch_callback)

    def catch_callback(self,future):
        self.catch_pending = False
        try:
            response = future.result()
            situaion = response.success
            self.get_logger().info(f'Catching was {situaion}')
        except Exception as e:
            self.get_logger().error(f'Catch failed: {e}')
    

        
    def call_intercept(self, msg: TurtleArray):
        """Nimmt die näheste Schildkröte aus der Liste als neues Ziel."""
        if not msg.turtles:
            self.target_x = None
            self.target_y = None
            self.target_name = None
            return
        ziel = None
        kleinster_abstand = None
        if self.catch_closest:
            for turtle in msg.turtles:
                abstand = self.compute_distance(turtle.x,turtle.y)
                if kleinster_abstand is None or abstand < kleinster_abstand :
                    kleinster_abstand = abstand
                    ziel  = turtle
        else:
            ziel = msg.turtles[0]

        self.target_x = ziel.x
        self.target_y = ziel.y
        self.target_name = ziel.name
        
        
    def pose_callback(self, msg: Pose):
        
        self.x,self.y,self.theta, self.linear_velocity, self.angular_velocity = msg.x, msg.y, msg.theta, msg.linear_velocity, msg.angular_velocity


    def compute_distance(self,target_x, target_y):
        """diese Mthode berechnet den Abstand zwischen Turtle1 und dem Zielpunkt (target_x, target_y), Bneutze dabei Pythagoras"""
        
        if self.x is None or self.y is None:
            return None
        
        return ((self.x - target_x) ** 2 + (self.y - target_y) ** 2) ** 0.5

    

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
        self.linear_speed = verstaerkung * self.compute_distance(self.target_x, self.target_y)
        self.angular_speed = verstaerkung * self.normalize_angle(self.compute_angle() - self.theta)
        return self.linear_speed, self.angular_speed

    def publish_speeds(self):
        """diese Methode publisht die Geschwindigkeit an Turtle1"""

        if self.x is None or self.y is None:
            return
        
        if self.target_x is None or self.target_y is None:
                return 

        distance = self.compute_distance(self.target_x, self.target_y)

        if distance < 0.1 and not self.catch_pending:
            self.catch_pending = True
            self.get_logger().info('Turtle has reached the target point.')
            self.linear_speed = 0.0
            self.angular_speed = 0.0
            self.send_req()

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