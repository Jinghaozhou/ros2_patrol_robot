import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener , Buffer# 坐标监听器
from tf_transformations import euler_from_quaternion #四元数转欧拉角
import math # 角度转弧度

class TFListener(Node):
    def __init__(self):
        super().__init__('tf_listener')
        self.buffer_ = Buffer()
        self.listener_ = TransformListener(self.buffer_,self)
        self.timer_= self.create_timer(1.0,self.get_transform)

    def get_transform(self):
        """
        实时查询坐标关系 buffer
        """
        try:
            result = self.buffer_.lookup_transform("map","base_footprint",
                    rclpy.time.Time(seconds =0),rclpy.time.Duration(seconds=1.0)) #查询实时坐标关系，等待时间1s
            transform = result.transform
            self.get_logger().info("平移:{}".format(transform.translation))
            self.get_logger().info("旋转:{}".format(transform.rotation))
            rotation_euler = euler_from_quaternion([transform.rotation.x,
                                                   transform.rotation.y,
                                                   transform.rotation.z,
                                                   transform.rotation.w])
            self.get_logger().info("旋转欧拉角:{}".format(rotation_euler))
        except Exception as e:
            self.get_logger().error("查询坐标关系失败:{}".format(str(e)))
        

def main():
    rclpy.init()
    node = TFListener()
    rclpy.spin(node)
    rclpy.shutdown()