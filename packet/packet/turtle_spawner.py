from rclpy.qos import QoSProfile,QoSDurabilityPolicy
import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn,Kill
import random
from interface.msg import Turtle, TurtleArray
from interface.srv import CatchTurtle


class TurtleSpawner(Node):
    def __init__(self):
        super().__init__('turtle_spawner')

        self.client = self.create_client(Spawn, '/spawn')

        
        qos = QoSProfile(depth=10,durability=QoSDurabilityPolicy.TRANSIENT_LOCAL)

        while self.client.wait_for_service(timeout_sec=1.0) is False:
                    self.get_logger().info('Waiting for the spawn service...')


        self.declare_parameter('spawn_frequency', 1.0)
        self.declare_parameter('turtle_name_prefix', 'turtle')

        spawn_frequency = self.get_parameter('spawn_frequency').value
        self.turtle_name_prefix = self.get_parameter('turtle_name_prefix').value

        self.timer = self.create_timer(1.0 / spawn_frequency, self.send_request)


        


        self.publisher = self.create_publisher(TurtleArray, 'alive_turtles', qos)
        self.get_logger().info('Publisher_Spawner Node has been started.')
        self.publiseh_timer = self.create_timer(0.2, self.publish_alive_turtles)


        
        self.counter = 2

        self.req = Spawn.Request()




        self.turtles = []


        self.srv = self.create_service(CatchTurtle,'catch_turtle',self.callback_catch_turtle)

        self.kill_client = self.create_client(Kill,'/kill')
        self.kill_req = Kill.Request()

    def kill_turtle(self,name_of_turtle):
        self.kill_req.name = name_of_turtle
        self.f = self.kill_client.call_async(self.kill_req)
        self.f.add_done_callback(self.get_response)


    def get_response(self, f):
        try:
            f.result()
            self.get_logger().info('Kill erfolgreich')
            self.publish_alive_turtles()
        except Exception as e:
            self.get_logger().error(f'Kill failed: {e}')

    def publish_alive_turtles(self):
        msg = TurtleArray()
        msg.turtles = self.turtles
        self.publisher.publish(msg)

    def callback_catch_turtle(self,request,response):
        self.get_logger().info(f"incoming request for the turtle with name{request.name}")
        response.success = True if self.find_and_kill_turtle(request.name) else False
        

        return response

    def find_and_kill_turtle(self,name):
        """diese Methode findet den Schildkröte und löscht aus der Liste und gleichzeitig ruft Kill bei trutlesim_node"""

        for n in range(len(self.turtles)):
            if self.turtles[n].name == name:
                self.kill_turtle(self.turtles[n].name)
                self.turtles.pop(n)
                return True
        

        
         

    def send_request(self):
        """Diese Methode ruft den Spawn-Service auf, um eine neue Turtle zu erzeugen."""

        x = random.uniform(0.0, 11.0)
        y = random.uniform(0.0, 11.0)
        theta = random.uniform(0.0, 6.28)
        self.counter += 1
        name = f'{self.turtle_name_prefix}{self.counter}'
        
        self.req.x =x
        self.req.y = y
        self.req.theta = theta
        self.req.name = name

        self.future = self.client.call_async(self.req)
        self.future.add_done_callback(lambda f: self.spawn_callback(f,x,y,name))    #spawn_callback wird aufgerufen wenn Client ein Responce bekommt

    def spawn_callback(self, future, x,y,name):
        """Diese Methode wird aufgerufen, wenn der Spawn-Service eine Antwort zurückgibt."""

        try:
            response = future.result()
            t = Turtle()
            t.x = x
            t.y = y
            t.name = name
    
            self.turtles.append(t)
            self.publish_alive_turtles()
            self.get_logger().info(f'Spawned turtle: {response.name}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = TurtleSpawner()

    
    rclpy.spin(node)
    
    rclpy.shutdown()
    

        






