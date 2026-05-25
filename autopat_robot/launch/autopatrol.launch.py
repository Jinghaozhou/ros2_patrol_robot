import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():

    #获取默认的urdf路径
    autopatrol_robot_path= get_package_share_directory('autopat_robot')
    default_patrol_config_path = os.path.join(autopatrol_robot_path,"config","patrol_config.yaml")
    #启动巡逻节点
    action_patrol_node = launch_ros.actions.Node(
        package="autopat_robot",
        executable="patrol_node",
        output="screen",
        parameters=[default_patrol_config_path]
    )
    #启动语音合成节点
    action_speaker_node = launch_ros.actions.Node(
        package = "autopat_robot",
        executable = "speaker",
        output = "screen"
    )

    return launch.LaunchDescription([ 
        action_patrol_node,
        action_speaker_node,
        ])
                                      