import rclpy
from geometry_msgs.msg import PoseStamped,Pose
from nav2_simple_commander.robot_navigator import BasicNavigator,TaskResult
from rclpy.node import Node
from tf2_ros import TransformListener , Buffer# 坐标监听器
from tf_transformations import euler_from_quaternion,quaternion_from_euler #四元数转欧拉角,欧拉角转四元树
import math # 角度转弧度
from autopat_interfaces.srv import SpeechText 
from sensor_msgs.msg import Image #消息接口
from cv_bridge import CvBridge # 转换图像格式
import cv2 #图像处理库

class PatrolNode(BasicNavigator):
    def __init__(self, node_name='patrol_node', ):
        super().__init__(node_name)
        #声明相关参数
        self.declare_parameter("initial_point",[0.0,0.0,0.0])
        self.declare_parameter("target_points",[0.0,0.0,0.0,1.0,1.0,1.57])
        self.declare_parameter("img_save_path","")
        self.initial_point_ = self.get_parameter("initial_point").value
        self.target_points_ = self.get_parameter("target_points").value
        self.img_save_path_ = self.get_parameter("img_save_path").value
        self.buffer_ = Buffer()
        self.listener_ = TransformListener(self.buffer_,self)
        self.speech_client_=self.create_client(SpeechText,"speech_text")
        self.cv_bridge_ = CvBridge()
        self.latest_img_ = None
        self.img_sub_ = self.create_subscription(Image,"/camera_sensor/image_raw",self.img_callback,1)

    def img_callback(self,msg):
        self.latest_img_ = msg
    
    def record_img(self):
        if self.latest_img_ is not None:
            pose = self.get_current_pose()
            cv_image = self.cv_bridge_.imgmsg_to_cv2(self.latest_img_)
            path = f"{self.img_save_path_}img_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}.png"
            self.get_logger().info(f"正在保存图片到{path}")
            cv2.imwrite(path, cv_image)
        else:
            self.get_logger().warn("没有接收到图像，无法保存")


    def get_pose_by_xyyaw(self,x,y,yaw):
        """
        return PoseStamped对象
        """
        pose = PoseStamped()
        pose.header.frame_id="map"
        pose.pose.position.x = x
        pose.pose.position.y = y
        #返回顺序是xyzw
        quat = quaternion_from_euler(0,0,yaw)
        pose.pose.orientation.x =quat[0]
        pose.pose.orientation.y =quat[1]
        pose.pose.orientation.z =quat[2]
        pose.pose.orientation.w =quat[3]
        return pose
    
    def init_robot_pose(self):
        """
        初始化机器人位姿
        """
        self.initial_point_ = self.get_parameter("initial_point").value
        init_pose = self.get_pose_by_xyyaw(self.initial_point_[0],self.initial_point_[1],self.initial_point_[2])
        self.setInitialPose(init_pose)
        self.waitUntilNav2Active() #等待导航可用
    def get_target_points(self):
        """
        通过参数值获取目标点的集合
        """
        points = []
        self.target_points_=self.get_parameter("target_points").value #更新参数
        for index in range(int(len(self.target_points_)//3)):#因为参数不支持存二维i数组所以要
            x=self.target_points_[index*3]
            y=self.target_points_[index*3+1]
            yaw=self.target_points_[index*3+2]
            points.append([x,y,yaw])
            self.get_logger().info(f"获取到目标点{index}->{x}{y}{yaw}")
        return points


    def nav_to_pose(self,target_point):
        """
        导航到目标点
        """
        self.goToPose(target_point)
        while not self.isTaskComplete():
            feedback = self.getFeedback()
            self.get_logger().info(f"剩余距离：{feedback.distance_remaining}")
            #nav.cancelTask
        result = self.getResult()
        self.get_logger().info(f"导航结果:{result}")

    def get_current_pose(self):
        """
        获取机器人当前的位置
        """
        while rclpy.ok():
            try:
                result = self.buffer_.lookup_transform("map","base_footprint",
                        rclpy.time.Time(seconds =0),rclpy.time.Duration(seconds=1.0)) #查询实时坐标关系，等待时间1s
                transform = result.transform
                self.get_logger().info("平移:{}".format(transform.translation))
                return transform
            except Exception as e:
                self.get_logger().error("查询坐标关系失败:{}".format(str(e)))
        
    def speech_text(self,text):
        """
        调用服务合成语音
        """
        while not self.speech_client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("语音合成服务未上线，等待中... ")
        request = SpeechText.Request()
        request.text = text
        future  = self.speech_client_.call_async(request)
        rclpy.spin_until_future_complete(self,future)
        if future.result() is not None:
            reseponse = future.result()
            if reseponse.result == True:
                self.get_logger().info(f"语音合成成功{text}")
            else:
                self.get_logger().error(f"语音合成失败{text}")
        else:
            self.get_logger().warn(f"调用语音合成服务失败{text}")





def main():
    rclpy.init()
    patrol = PatrolNode() # 节点
    patrol.speech_text("正在准备初始化位置")    
    patrol.init_robot_pose()
    patrol.speech_text("初始化位置完成")

    while rclpy.ok():
        points =patrol.get_target_points()
        for point in points:
            x,y,yaw = point[0],point[1],point[2]
            target_pose = patrol.get_pose_by_xyyaw(x,y,yaw)
            patrol.speech_text(f"正在准备前往目标点{x},{y}")
            patrol.nav_to_pose(target_pose)
            patrol.speech_text(f"到达目标点{x},{y}，正在准备记录图片")
            patrol.record_img()
            patrol.speech_text(f"图片记录完成")
    rclpy.shutdown()

    


