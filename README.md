# OpenArmX Head Vision User Guide

English | [中文](./README-CN.md)

---

![Cover](./image/cover.gif)


This package sends color images from a head RealSense D435/D435i to VR and can
optionally send left and right wrist RealSense color streams. The head-only mode
remains the default.

## Preparation

```bash
cd ~/openflex_all/openflex_ws
source install/setup.bash
```

If you modified the code, build first:

```bash
colcon build --packages-select openarmx_head_vision_h264
source install/setup.bash
```

## RealSense Monocular

Launch RealSense color camera by default and send to VR:

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py
```

Specify RealSense serial number:

Check camera ID:

```bash
rs-enumerate-devices -s
```

The `Serial Number` in the output is the camera ID, for example:

```text
Device Name                   Serial Number
Intel RealSense D435          150622072782
```

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py serial_number:=150622072782
```

Custom resolution:

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py \
  config_mode:=custom \
  color_width:=1280 \
  color_height:=720 \
  color_fps:=30
```

The head VR video port is `5600`.

## Head and Wrist Video Streams

Launch all three camera and forwarding pipelines:

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py \
  serial_number:=261622071410 \
  enable_hand_video:=true \
  cam_left_serial:=260322274523 cam_left_type:=D405 \
  cam_right_serial:=260322274468 cam_right_type:=D405
```

The wrist defaults are `424x240@30` capture and `15 FPS` at `1000 kbps` per VR
stream. Wrist depth streams are disabled. The ports are:

```text
Head  5600
Left  5601
Right 5602
```

`cam_left_serial` and `cam_right_serial` are required and must differ. They can
also be configured in `~/.openflex/cameras_config.yaml` as `left_wrist` and
`right_wrist`.

## Forward Existing Image Topics Only

If you already have ROS image topics, you can only start the video forwarder:

```bash
ros2 launch openarmx_head_vision_h264 vr_forwarder_only.launch.py \
  image_topic:=/cam_head/color/image \
  udp_port:=5600
```

Forward existing head and wrist topics:

```bash
ros2 launch openarmx_head_vision_h264 vr_forwarder_only.launch.py \
  image_topic:=/cam_head/color/image \
  enable_hand_video:=true \
  left_image_topic:=/cam_left/color/image \
  right_image_topic:=/cam_right/color/image \
  udp_port:=5600 left_udp_port:=5601 right_udp_port:=5602
```

The Hand Video button in the VR video title bar starts or stops the two wrist
receivers. When stopped, the ROS wrist forwarders stop encoding after their
client timeout; the head stream remains active.

## Check Host IP

```bash
hostname -I
```

Enter the IP of the computer running ROS on the VR side.

## Normal Logs

After receiving a VR connection, you will see:

```text
VR UDP client registered from <vr_ip>:<port>
```

When sending is normal, statistics will grow:

```text
Stats: Recv=... Enc=... Sent=... Pkts=... Hello=... Client=...
```

If `Recv` grows but `Enc/Sent` does not, it usually means VR is not connected or the port is wrong.

## License

This work is licensed under Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0).

Copyright (c) 2026 Chengdu Changshu Robot Co., Ltd.

For details, please refer to the [LICENSE_CN.md](LICENSE) file or visit: http://creativecommons.org/licenses/by-nc-sa/4.0/

## Acknowledgments

This package is part of the OpenArmX robot platform ecosystem, developed specifically for research and industrial applications in the collaborative robotics field.

---

## 📞 Contact Us
### FOXTECH
| Contact | Information |
|---------|------|
| 📧 Email | support1@foxtechrobot.com |
| 📱 Phone / WhatsApp | +86 186 9812 6104 |
| 📍 Address | No.1 Plant, HIGHLAND Industrial Park, No.35 Cai Zhi Road, Xuefu Industrial Zone, Xiqing District, Tianjin,China. |
| 👤 Contact Person | Anni Zhang |
| 🛒 Get it | [Buy Now](https://store.foxtech.com/agility-a2-vr-teleoperation-dual-arm-robot-system-embodied-ai-vla-based-learning/?utm_source=github&utm_medium=foxtech-robotics&utm_campaign=agility-Robotic-Arm) ・ [Learn More](https://www.foxtechrobotics.com/agility-a2-vr-teleoperation-kit-dual-arm-robot-for-embodied-ai-vla-learning.html?utm_source=github&utm_medium=foxtech-robotics&utm_campaign=agility-Robotic-Arm) |
