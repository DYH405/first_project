import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue    


def generate_launch_description():
    ##// 获取包路径-返回的是install目录下的share文件夹
    get_package = get_package_share_directory('pkg03_gazebo_20260814')
    ##// 模型路径
    model_path = os.path.join(get_package, 'urdf', 'main_robot.urdf.xacro')
    rviz_config = os.path.join(get_package, 'rviz', 'rviz.rviz')
    world_path = os.path.join(get_package, 'worlds', 'robocup_home.world')
    ##// 便于测试
    spawn_x = LaunchConfiguration('spawn_x', default='0.0')
    spawn_y = LaunchConfiguration('spawn_y', default='0.0')
    spawn_z = LaunchConfiguration('spawn_z', default='0.10')
    ##// 功能：可以选择不同的模型路径-意味：模型参数
    model_arg = DeclareLaunchArgument(
        name ='model',
        #翻译：默认值
        default_value = model_path,
        #翻译：描述-可以不写-不影响功能
        description = 'Absolute path to robot URDF file/绝对路径到机器人URDF文件'
    )

    ##// 功能：将xarco转换为urdf，并包装为字符串-意味：可以被ROS2节点读取和传递
    robot_description = ParameterValue(
        #command:执行终端命令-注意空格
        Command(['xacro ', model_path]),
        #value_type:指定参数类型为字符串
        #翻译：将xacro命令的输出转换为字符串，方便后续节点读取和使用
        value_type=str
    )
    robot_state_publisher = Node(
        #翻译：发布机器人状态节点-ROS2自带功能包
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description,
                     'publish_frequency':20.0,   #翻译：发布频率-默认20Hz
                     'use_tf_static':True,    #翻译：是否使用静态TF-默认True
                     'ignore_timestamp':False, #翻译：是否忽略时间戳-默认False
                     }]
    )
    ##// 功能：模拟关节转动
    joint_state_publisher = Node(
        #翻译：发布关节状态节点-ROS2自带功能包
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        output='screen',
    )
    ##// 功能：Riz可视化
    rviz2 = Node(
        #翻译：Rviz2节点-ROS2自带功能包
        package='rviz2',
        executable='rviz2',
        #配置参数文件尚未学习，暂不使用
        arguments=['-d', rviz_config],
        output='screen',
    )

    ##// 功能：启动Gazebo，并加载world文件
    gazebo = ExecuteProcess(
        #翻译：Gazebo节点-ROS2自带功能包
        cmd=[
            'gazebo',
            '--verbose',#翻译：开启详细模式-默认False
            world_path,#翻译：加载world文件路径
            '-s libgazebo_ros_init.so',# 提供/clock时钟同步-
            '-s libgazebo_ros_factory.so',#翻译：加载ROS2工厂插件-
        ]
    )
    #注入-实体
    spawn_entity_node = Node(
        #翻译：注入实体节点-ROS2自带功能包
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',#模型数据话题
            '-entity', 'robot_01',#实体名称-多机器人名称唯一性
            '-x', spawn_x,
            '-y', spawn_y,
            '-z', spawn_z#必须严格等于 URDF 中 base_footprint 到 base_link 的 z 偏移值
        ],
        output='screen',
    )
        # 延时注入，等待 Gazebo 引擎完全就绪
    delayed_spawn_entity_node = TimerAction(
        period=3.0,
        actions=[spawn_entity_node]
    )

    return LaunchDescription(
        [#model_arg,
         robot_state_publisher,
         #joint_state_publisher,
         rviz2,
         #gazebo,
         #delayed_spawn_entity_node
         ]
    )