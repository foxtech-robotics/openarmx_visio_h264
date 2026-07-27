#!/usr/bin/env python3
"""Launch the head VR stream and optional left/right wrist streams."""

from pathlib import Path

import yaml
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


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


def _value(context, name: str) -> str:
    return LaunchConfiguration(name).perform(context)


def launch_setup(context):
    presets = {
        "balanced": {
            "color_width": "1280", "color_height": "720", "color_fps": "30",
            "vr_fps": "20", "video_bitrate_kbps": "4000",
        },
        "high_quality": {
            "color_width": "1280", "color_height": "720", "color_fps": "30",
            "vr_fps": "25", "video_bitrate_kbps": "6000",
        },
        "low_latency": {
            "color_width": "640", "color_height": "480", "color_fps": "30",
            "vr_fps": "25", "video_bitrate_kbps": "2500",
        },
        "bandwidth_saving": {
            "color_width": "640", "color_height": "480", "color_fps": "15",
            "vr_fps": "15", "video_bitrate_kbps": "1500",
        },
    }
    preset = presets.get(_value(context, "config_mode"))
    color_width = preset["color_width"] if preset else _value(context, "color_width")
    color_height = preset["color_height"] if preset else _value(context, "color_height")
    color_fps = preset["color_fps"] if preset else _value(context, "color_fps")
    vr_fps = preset["vr_fps"] if preset else _value(context, "vr_fps")
    bitrate = (
        preset["video_bitrate_kbps"]
        if preset else _value(context, "video_bitrate_kbps")
    )

    launch_dir = Path(__file__).resolve().parent
    source_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(launch_dir / "d435i_source.launch.py")),
        launch_arguments={
            "serial_number": _value(context, "serial_number"),
            "enable_hand_video": _value(context, "enable_hand_video"),
            "cam_left_serial": _value(context, "cam_left_serial"),
            "cam_right_serial": _value(context, "cam_right_serial"),
            "cam_left_type": _value(context, "cam_left_type"),
            "cam_right_type": _value(context, "cam_right_type"),
            "color_width": color_width,
            "color_height": color_height,
            "color_fps": color_fps,
            "hand_color_width": _value(context, "hand_color_width"),
            "hand_color_height": _value(context, "hand_color_height"),
            "hand_color_fps": _value(context, "hand_color_fps"),
            "color_input_topic": _value(context, "color_input_topic"),
            "color_camera_info_input_topic": _value(
                context, "color_camera_info_input_topic"),
            "enable_depth": _value(context, "enable_depth"),
            "enable_imu": _value(context, "enable_imu"),
            "depth_width": _value(context, "depth_width"),
            "depth_height": _value(context, "depth_height"),
            "depth_fps": _value(context, "depth_fps"),
            "depth_input_topic": _value(context, "depth_input_topic"),
            "depth_camera_info_input_topic": _value(
                context, "depth_camera_info_input_topic"),
        }.items(),
    )

    forwarder_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(launch_dir / "vr_forwarder_only.launch.py")),
        launch_arguments={
            "image_topic": "/vision/color/image_raw",
            "enable_hand_video": _value(context, "enable_hand_video"),
            "left_image_topic": "/vision/left/color/image_raw",
            "right_image_topic": "/vision/right/color/image_raw",
            "vr_fps": vr_fps,
            "video_bitrate_kbps": bitrate,
            "hand_vr_fps": _value(context, "hand_vr_fps"),
            "hand_video_bitrate_kbps": _value(
                context, "hand_video_bitrate_kbps"),
            "keyframe_interval": _value(context, "keyframe_interval"),
            "video_codec": _value(context, "video_codec"),
            "udp_port": _value(context, "udp_port"),
            "udp_host": _value(context, "udp_host"),
            "left_udp_port": _value(context, "left_udp_port"),
            "right_udp_port": _value(context, "right_udp_port"),
            "tcp_port": _value(context, "tcp_port"),
            "tcp_host": _value(context, "tcp_host"),
            "flip_vertical": _value(context, "flip_vertical"),
            "flip_horizontal": _value(context, "flip_horizontal"),
        }.items(),
    )
    return [source_launch, forwarder_launch]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            "config_mode", default_value="low_latency",
            description="balanced, high_quality, low_latency, bandwidth_saving, or custom"),
        DeclareLaunchArgument(
            "serial_number", default_value=_default_camera_serial("head")),
        DeclareLaunchArgument(
            "enable_hand_video", default_value="false",
            description="Start and forward both left and right wrist cameras"),
        DeclareLaunchArgument(
            "cam_left_serial", default_value=_default_camera_serial("left_wrist")),
        DeclareLaunchArgument(
            "cam_right_serial", default_value=_default_camera_serial("right_wrist")),
        DeclareLaunchArgument("cam_left_type", default_value="D405"),
        DeclareLaunchArgument("cam_right_type", default_value="D405"),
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
        DeclareLaunchArgument("vr_fps", default_value="20"),
        DeclareLaunchArgument("video_bitrate_kbps", default_value="4000"),
        DeclareLaunchArgument("hand_vr_fps", default_value="15"),
        DeclareLaunchArgument("hand_video_bitrate_kbps", default_value="1000"),
        DeclareLaunchArgument("keyframe_interval", default_value="30"),
        DeclareLaunchArgument("video_codec", default_value="h264"),
        DeclareLaunchArgument("udp_port", default_value="-1"),
        DeclareLaunchArgument("udp_host", default_value=""),
        DeclareLaunchArgument("left_udp_port", default_value="5601"),
        DeclareLaunchArgument("right_udp_port", default_value="5602"),
        DeclareLaunchArgument("tcp_port", default_value="5600"),
        DeclareLaunchArgument("tcp_host", default_value="0.0.0.0"),
        DeclareLaunchArgument("flip_vertical", default_value="true"),
        DeclareLaunchArgument("flip_horizontal", default_value="false"),
        OpaqueFunction(function=launch_setup),
    ])
