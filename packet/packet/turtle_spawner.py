

import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn
import random



class TurtleSpawner(Node):
    def __init__(self):
        super().__init__('turtle_spawner')

        self.client = self.create_client(Spawn, '/spawn')

        while self.client.wait_for_service(timeout_sec=1.0) is False:
                    self.get_logger().info('Waiting for the spawn service...')

        self.timer = self.create_timer(1.0, self.send_request)

        
        self.counter = 2

        self.req = Spawn.Request()
        
       
        

    def send_request(self):
        """Diese Methode ruft den Spawn-Service auf, um eine neue Turtle zu erzeugen."""

        
        self.req.x = random.uniform(0, 11.0)
        self.req.y = random.uniform(0, 11.0)
        self.req.theta = random.uniform(0.0, 6.28)
        self.counter += 1
        self.req.name = f'turtle{self.counter}'

        self.future = self.client.call_async(self.req)
        self.future.add_done_callback(self.spawn_callback)    #spawn_callback wird aufgerufen wenn Client ein Responce bekommt

    def spawn_callback(self, future):
        """Diese Methode wird aufgerufen, wenn der Spawn-Service eine Antwort zurückgibt."""
        try:
            response = future.result()
            self.get_logger().info(f'Spawned turtle: {response.name}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = TurtleSpawner()

    
    rclpy.spin(node)
    
    rclpy.shutdown()
    

        






