# 基于ROS2 和 Navigation2 的自动巡检机器人
## 1.项目介绍
本项目基于ROS2 操作系统 和Navigation2 导航框架 设计了一个自动巡检机器人仿真功能

该巡检机器人要能在不同目标点进行循环移动，每到达一个目标点后首先通过语音合成功能播放到达的目标信息，接着通过摄像头采集一张目标点的实施图像并且保存到本地
各功能包功能如下：
- robot_description 机器人描述文件，包括了仿真的相关配置
- robot_navigation2 机器人导航配置文件
- robot_application 机器人导航应用 Python 相关代码
- autopat_interfaces 自动巡检相关接口
- autopat_robot 自动巡检功能实现功能包
## 2.使用方法
本项目开发平台信息如下：
- 系统版本：Ubuntun 22.04
- ROS 版本：ROS 2 Humble
### 2.1 安装
本项目建图采用slam-toolbox, 导航采用Navigation2,仿真采用Gazebo，运动控制采用 ros2-control 实现，构建之前请先安装依赖，指令如下：
1. 安装SLAM 和 Navigation 2
```shell
sudo apt install ros-$ROS_DISTRO-nav2-bringup ros-$ROS_DISTRO-slam-toolbox
```
2. 安装仿真相关功能包
```shell
sudo apt install ros-$ROS_DISTRO-robot-state-publisher
ros-$ROS_DISTRO-joint-state-publisher
ros-$ROS_DISTRO-gazebo-ros-pkgs
ros-$ROS_DISTRO-ros2-controllers 
ros-$ROS_DISTRO-xacro
```
3. 安装语音合成和图像相关功能包
```shell
sudo apt install python3-pip -y
sudo apt install espeak-ng -y
sudo pip3 install espeakng
sudo apt install ros-$ROS_DISTRO-tf-transformations
sudo pip3 install transforms3d
```
### 2.2 运行
安装完成依赖后，可以使用colcon 工具进行构建和运行
进入上层文件夹
```shell
cd ..
```
构建功能包
```shell
colcon build
```
运行仿真环境
```shell
source install/setup.bash
ros2 launch robot_description gazebo_sim.launch.py
```
运行导航（要在不同的终端中）
```shell
source install/setup.bash
ros2 launch robot_navigation2 navigation2.launch.py
```
运行自动巡检（要在不同的终端中）
```shell
source install/setup.bash
ros2 launch autopat_robot autopatrol.launch.py
```
## 3.作者
- [fishros](https://github.com/fishros)
- [jinghao](https://github.com/Jinghaozhou)S