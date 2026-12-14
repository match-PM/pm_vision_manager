# PM Vision Assistant
ROS2 Vision-Assistant to intuitivly build reusable vision-pipelines based on openCV and other python functions.
## 1. Description
The pm vision assistant (pm_vision_manager) is designed to intuitivly build reusable vision-pipelines based on openCV (and other python and custom) functions. It's basic idea is that the vision assistant manager runs vision functions (mostly based on openCV) defined in an processfile.json successively on an initial image to extract specific features. In order to do so, the vision manager offers some basic services, with which vision pipleines can be executed (ExecuteVision) or interactivly build (StartVisionAssistant). While a vision assistant service is running, a processed (and the original) image you subscribed to will be displayed while you can modify the vision pipeline in the processfile.json on the fly. It also has an feature to crossvalidate images from a database with the loaded vision_process.json. 

## 2. Repository overview
This repository contains the following packages:
* `pm_vision_manager`: ROS2 package that conatins the pm_vision_manager node and all of its python code.
* `pm_vision_interfaces`: Contains the message and service descriptions for the pm_vision_manager
* `vision_assistant_app`: Contains a python app, which can be used to build vision pipelines for the pm_vision_manager.

For further information read the README.me within the packages.

## 3. Installation 
* To run the vision assistant, the installation of ROS2 (tested on Humble) is mandatory!
* Start the installation by opening a terminal and chaneging the directory to your workspace!
* Clone package
```
git clone https://github.com/match-PM/pm_vision_manager.git
```
* Install mandatory python packages:
```
pip3 install keyboard
```
```
pip3 install PyQt6
```
```
sudo apt install libxcb-cursor0
```
* Go into the pm_vision_manager folder in your workspace and configure the node as described in the pm_vision_manager/pm_vision_manager/README.me

## 4. Large camera images (GigE cameras, e.g. Basler 2592x1944)

### Increase the UDP receive buffer of the system
The default Linux UDP receive buffer (`net.core.rmem_max` = 212 KB) is far too small for
large camera images. GigE camera streams and the ROS 2 (DDS) transport of the images then
lose network packets, and every lost packet costs a whole frame: the image topic arrives
with only a fraction of the camera frame rate. Check the counter `RcvbufErrors` in
`/proc/net/snmp` (it grows with every packet the kernel had to drop).

Set a 32 MB buffer (takes effect immediately):
```
sudo sysctl -w net.core.rmem_max=33554432 net.core.rmem_default=33554432
```
Keep it after a reboot:
```
echo -e "net.core.rmem_max=33554432\nnet.core.rmem_default=33554432" | sudo tee /etc/sysctl.d/60-gige-camera.conf
```
Restart the camera nodes and all nodes that subscribe to the images afterwards: the new
buffer size only applies to sockets created after the change.

### Image subscription reliability (camera config)
The camera configs (`camera_params` in e.g. `pm_robot_basler_top_cam_1.yaml`) have the key
`subscription_reliability`:
* `reliable` (default if the key is missing): lost image fragments are resent, so every
  frame arrives. Only the newest frame is kept (queue depth 1). Requires a reliable
  publisher, which the pylon camera driver is.
* `best_effort`: a frame is dropped if any of its fragments is lost. Use it only for
  publishers that publish best effort, because a reliable subscription does not connect
  to a best-effort publisher.

`ros2 topic hz` subscribes best effort, so for large images it shows a much lower rate
than a reliable subscriber receives.

## Notes
VS CODE gnome-terminal Issue
unset GTK_PATH
