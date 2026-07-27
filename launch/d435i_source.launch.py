#!/usr/bin/env python3
"""Launch the head camera and optional left/right wrist camera sources."""

from pathlib import Path

import yaml
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def _default_camera_serial(config_key: str) -> str:
    config_path = Path.home() / ".openflex" / "cameras_config.yaml"
    if not config_path.exists():
        return ""
    try:
        with config_path.open("r", encoding="utf-8") as config_file:
            data = yaml.safe_load(config_file) or {}
        return str(data.get("cameras", {}).get(config_key, {}).get("serial_no", "")).strip()
    except Exception:
        return ""


def _serial_param(context, argument_name: str) -> str:
    serial_number = LaunchConfiguration(argument_name).perform(context).strip()
    if not serial_number:
        return ""
    return serial_number if serial_number.startswith("_") else f"_{serial_number}"


def _as_bool(context, argument_name: str) -> bool:
    return LaunchConfiguration(argument_name).perform(context).strip().lower() in {
        "1", "true", "yes", "on"
    }


def _create_stream_source(name: str, input_prefix: str, output_prefix: str) -> Node:
    return Node(
        package="openarmx_head_vision_h264",
        executable="camera_stream_source",
        name=f"{name}_stream_source",
        parameters=[{
            "enable_depth": False,
            "color_input_topic": f"/{input_prefix}/color/image_raw",
            "color_camera_info_input_topic": f"/{input_prefix}/color/camera_info",
            "color_output_topic": f"/{output_prefix}/color/image_raw",
            "color_camera_info_output_topic": f"/{output_prefix}/color/camera_info",
            "image_reliability": "reliable",
            "enable_stats": True,
            "stats_interval": 5.0,
        }],
        output="screen",
    )


def _create_wrist_camera(context, side: str, profile: str) -> Node:
    camera_name = f"cam_{side}"
    camera_type = LaunchConfiguration(f"{camera_name}_type").perform(context).strip().upper()
    if camera_type not in {"D405", "D435", "D435I"}:
        raise RuntimeError(
            f"Unsupported {camera_name}_type={camera_type}; use D405, D435, or D435I"
        )

    if camera_type == "D405":
        camera_profile_parameters = {
            "depth_module.color_profile": profile,
        }
        source_color_topic = f"/{camera_name}/{camera_name}/color/image_rect_raw"
    else:
        camera_profile_parameters = {
            "rgb_camera.color_profile": profile,
        }
        source_color_topic = f"/{camera_name}/{camera_name}/color/image_raw"

    serial_number = _serial_param(context, f"{camera_name}_serial")
    if not serial_number:
        raise RuntimeError(
            f"{camera_name}_serial is required when enable_hand_video=true"
        )

    parameters = {
        "serial_no": serial_number,
        "enable_color": True,
        "enable_depth": False,
        "align_depth.enable": False,
        "enable_infra1": False,
        "enable_infra2": False,
        "enable_gyro": False,
        "enable_accel": False,
        "pointcloud.enable": False,
        **camera_profile_parameters,
    }
    return Node(
        package="realsense2_camera",
        executable="realsense2_camera_node",
        name=camera_name,
        namespace=camera_name,
        parameters=[parameters],
        remappings=[
            (source_color_topic, f"/{camera_name}/color/image_raw"),
            (f"/{camera_name}/{camera_name}/color/camera_info",
             f"/{camera_name}/color/camera_info"),
        ],
        output="screen",
    )


def launch_setup(context):
    color_width = int(LaunchConfiguration("color_width").perform(context))
    color_height = int(LaunchConfiguration("color_height").perform(context))
    color_fps = int(LaunchConfiguration("color_fps").perform(context))
    depth_width = int(LaunchConfiguration("depth_width").perform(context))
    depth_height = int(LaunchConfiguration("depth_height").perform(context))
    depth_fps = int(LaunchConfiguration("depth_fps").perform(context))

    color_profile = f"{color_width}x{color_height}x{color_fps}"
    depth_profile = f"{depth_width}x{depth_height}x{depth_fps}"

    head_driver = Node(
        package="realsense2_camera",
        executable="realsense2_camera_node",
        name="camera",
        namespace="camera",
        parameters=[{
            "serial_no": _serial_param(context, "serial_number"),
            "rgb_camera.color_profile": color_profile,
            "depth_module.depth_profile": depth_profile,
            "enable_color": True,
            "enable_depth": ParameterValue(
                LaunchConfiguration("enable_depth"), value_type=bool),
            "align_depth.enable": ParameterValue(
                LaunchConfiguration("enable_depth"), value_type=bool),
            "enable_infra1": False,
            "enable_infra2": False,
            "enable_gyro": ParameterValue(
                LaunchConfiguration("enable_imu"), value_type=bool),
            "enable_accel": ParameterValue(
                LaunchConfiguration("enable_imu"), value_type=bool),
            "pointcloud.enable": False,
        }],
        remappings=[
            ("/camera/camera/color/image_raw", "/camera/color/image_raw"),
            ("/camera/camera/color/image_rect_raw", "/camera/color/image_raw"),
            ("/camera/camera/color/camera_info", "/camera/color/camera_info"),
            ("/camera/camera/aligned_depth_to_color/image_raw", "/camera/depth/image_raw"),
            ("/camera/camera/aligned_depth_to_color/camera_info", "/camera/depth/camera_info"),
        ],
        output="screen",
    )

    head_source = Node(
        package="openarmx_head_vision_h264",
        executable="camera_stream_source",
        name="camera_stream_source",
        parameters=[{
            "enable_depth": ParameterValue(
                LaunchConfiguration("enable_depth"), value_type=bool),
            "color_input_topic": LaunchConfiguration("color_input_topic"),
            "color_camera_info_input_topic": LaunchConfiguration(
                "color_camera_info_input_topic"),
            "depth_input_topic": LaunchConfiguration("depth_input_topic"),
            "depth_camera_info_input_topic": LaunchConfiguration(
                "depth_camera_info_input_topic"),
            "color_output_topic": "/vision/color/image_raw",
            "color_camera_info_output_topic": "/vision/color/camera_info",
            "depth_output_topic": "/vision/depth/image_raw",
            "depth_camera_info_output_topic": "/vision/depth/camera_info",
            "image_reliability": "reliable",
            "enable_stats": True,
            "stats_interval": 5.0,
        }],
        output="screen",
    )

    actions = [head_driver, head_source]
    if _as_bool(context, "enable_hand_video"):
        left_serial = LaunchConfiguration("cam_left_serial").perform(context).strip()
        right_serial = LaunchConfiguration("cam_right_serial").perform(context).strip()
        if left_serial and left_serial.lstrip("_") == right_serial.lstrip("_"):
            raise RuntimeError("cam_left_serial and cam_right_serial must be different")
        hand_width = int(LaunchConfiguration("hand_color_width").perform(context))
        hand_height = int(LaunchConfiguration("hand_color_height").perform(context))
        hand_fps = int(LaunchConfiguration("hand_color_fps").perform(context))
        hand_profile = f"{hand_width}x{hand_height}x{hand_fps}"
        actions.extend([
            _create_wrist_camera(context, "left", hand_profile),
            _create_stream_source("left_wrist", "cam_left", "vision/left"),
            _create_wrist_camera(context, "right", hand_profile),
            _create_stream_source("right_wrist", "cam_right", "vision/right"),
        ])
    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "serial_number", default_value=_default_camera_serial("head"),
            description="Head RealSense serial number; empty means auto-select"),
        DeclareLaunchArgument(
            "enable_hand_video", default_value="false",
            description="Start both left and right wrist color camera sources"),
        DeclareLaunchArgument(
            "cam_left_serial", default_value=_default_camera_serial("left_wrist"),
            description="Left wrist RealSense serial number"),
        DeclareLaunchArgument(
            "cam_right_serial", default_value=_default_camera_serial("right_wrist"),
            description="Right wrist RealSense serial number"),
        DeclareLaunchArgument(
            "cam_left_type", default_value="D405",
            description="Left wrist camera type: D405, D435, or D435I"),
        DeclareLaunchArgument(
            "cam_right_type", default_value="D405",
            description="Right wrist camera type: D405, D435, or D435I"),
        DeclareLaunchArgument("color_width", default_value="640"),
        DeclareLaunchArgument("color_height", default_value="480"),
        DeclareLaunchArgument("color_fps", default_value="30"),
        DeclareLaunchArgument("hand_color_width", default_value="424"),
        DeclareLaunchArgument("hand_color_height", default_value="240"),
        DeclareLaunchArgument("hand_color_fps", default_value="30"),
        DeclareLaunchArgument(
            "color_input_topic", default_value="/camera/color/image_raw"),
        DeclareLaunchArgument(
            "color_camera_info_input_topic",
            default_value="/camera/color/camera_info"),
        DeclareLaunchArgument("enable_depth", default_value="false"),
        DeclareLaunchArgument("enable_imu", default_value="false"),
        DeclareLaunchArgument("depth_width", default_value="640"),
        DeclareLaunchArgument("depth_height", default_value="480"),
        DeclareLaunchArgument("depth_fps", default_value="15"),
        DeclareLaunchArgument(
            "depth_input_topic", default_value="/camera/depth/image_raw"),
        DeclareLaunchArgument(
            "depth_camera_info_input_topic",
            default_value="/camera/depth/camera_info"),
        OpaqueFunction(function=launch_setup),
    ])
