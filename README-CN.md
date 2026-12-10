# OpenArmX 头部视觉使用说明

[English](./README.md) | 中文

---

![封面](./image/cover.gif)


本包用于把头部 RealSense D435/D435i 彩色画面发送到 VR 端，并可选发送
左右手腕 RealSense 彩色画面。三路视频相互独立，默认只启动头部视频。

## 准备

```bash
cd ~/openflex_all/openflex_ws
source install/setup.bash
```

如果修改过代码，先编译：

```bash
colcon build --packages-select openarmx_head_vision_h264
source install/setup.bash
```

## RealSense 单目

默认启动 RealSense 彩色相机，并发送到 VR：

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py
```

指定 RealSense 序列号：

查看相机 ID：

```bash
rs-enumerate-devices -s
```

输出中的 `Serial Number` 就是相机 ID，例如：

```text
Device Name                   Serial Number
Intel RealSense D435          150622072782
```

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py serial_number:=261622071410
```

自定义分辨率：

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py \
  config_mode:=custom \
  color_width:=1280 \
  color_height:=720 \
  color_fps:=30
```

头部 VR 视频端口为 `5600`。

## 头部与左右手三路视频

使用包内相机节点启动三路视频：

```bash
ros2 launch openarmx_head_vision_h264 d435i_vr.launch.py \
  serial_number:=261622071410 \
  enable_hand_video:=true \
  cam_left_serial:=260322274523 cam_left_type:=D405 \
  cam_right_serial:=260322274468 cam_right_type:=D405
```

左右手默认采集 `424x240@30`，分别以 `15 FPS`、`1000 kbps` 发送。左右手只开启
彩色流，不开启深度流。可使用以下参数调整：

```text
hand_color_width / hand_color_height / hand_color_fps
hand_vr_fps / hand_video_bitrate_kbps
```

端口分配固定为：

```text
头部 5600
左手 5601
右手 5602
```

`cam_left_serial` 和 `cam_right_serial` 必须填写且不能相同，也可以预先写入
`~/.openflex/cameras_config.yaml` 的 `left_wrist` 和 `right_wrist`。

## 只转发已有图像话题

如果已有 ROS 图像话题，可以只启动视频转发器：

```bash
ros2 launch openarmx_head_vision_h264 vr_forwarder_only.launch.py \
  image_topic:=/cam_head/color/image \
  udp_port:=5600
```

转发现有头部及左右手话题：

```bash
ros2 launch openarmx_head_vision_h264 vr_forwarder_only.launch.py \
  image_topic:=/cam_head/color/image \
  enable_hand_video:=true \
  left_image_topic:=/cam_left/cam_left/color/image_raw \
  right_image_topic:=/cam_right/cam_right/color/image_raw \
  udp_port:=5600 left_udp_port:=5601 right_udp_port:=5602
```

VR 打开主视频后，标题栏的“手部视频”按钮控制左右手两路接收。按钮关闭后 VR
停止发送 HELLO，ROS 转发器在客户端超时后停止左右手编码和网络发送，头部视频不受影响。

## 查看主机 IP

```bash
hostname -I
```

VR 端填写运行 ROS 的电脑 IP。

## 正常日志

收到 VR 连接后会看到：

```text
VR UDP client registered from <vr_ip>:<port>
```

发送正常时统计会增长：

```text
Stats: Recv=... Enc=... Sent=... Pkts=... Hello=... Client=...
```

如果 `Recv` 增长但 `Enc/Sent` 不增长，通常是 VR 没有连上或端口不对。

## 许可证

本作品采用知识共享 署名-非商业性使用-相同方式共享 4.0 国际许可协议 (CC BY-NC-SA 4.0) 进行许可。

版权所有 (c) 2026 成都长数机器人有限公司 (Chengdu Changshu Robot Co., Ltd.)

详情请参阅 [LICENSE_CN.md](LICENSE) 文件或访问：http://creativecommons.org/licenses/by-nc-sa/4.0/

## 致谢

本包是 OpenArmX 机器人平台生态系统的一部分，专为协作机器人领域的研究和工业应用而开发。

---

### 联系我们

### FOXTECH

| 联系方式 | 信息 |
|---------|------|
| 📧 邮箱 | support1@foxtechrobot.com |
| 📱 电话 / WhatsApp | +86 186 9812 6104 |
| 📍 地址 | 天津市西青区・国家级自主创新示范区（华苑科技园） |
| 👤 联系人 | 张女士 |
| 🛒 获取 | [购买](https://store.foxtech.com/agility-a2-vr-teleoperation-dual-arm-robot-system-embodied-ai-vla-based-learning/?utm_source=github&utm_medium=foxtech-robotics&utm_campaign=agility-Robotic-Arm) ・ [了解更多](https://www.foxtechrobotics.com/agility-a2-vr-teleoperation-kit-dual-arm-robot-for-embodied-ai-vla-learning.html?utm_source=github&utm_medium=foxtech-robotics&utm_campaign=agility-Robotic-Arm) |
