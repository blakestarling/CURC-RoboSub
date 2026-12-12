# Jetson baseline bringup (KAN-16)

Target hardware: **NVIDIA Jetson Orin Nano with JetPack**, confirmed by the team. The design review (PDF pp. 19, 21, 22) names Jazzy and MAVROS for the onboard stack. This check runs only a ROS heartbeat; MAVROS, Pixhawk, sensors, shared vehicle interfaces, and SITL are separate work. December 2026 is the roadmap target window, not a committed deadline.

## Choose the ROS environment

On the Jetson host, identify the installed image before installing anything:

```bash
tr -d '\000' < /proc/device-tree/model; printf '\n'
uname -m
cat /etc/os-release
cat /etc/nv_tegra_release
dpkg-query -W nvidia-l4t-core
dpkg-query -W nvidia-jetpack  # May be absent if the JetPack metapackage wasn't installed.
```

If the metapackage is absent, record the L4T version and check the flashed image or provisioning record for JetPack. If you cannot establish the JetPack version, mark it unknown; the container's OS is not evidence of the host's JetPack version.

- **Ubuntu 22.04 JetPack host (e.g. JetPack 6):** use the Ubuntu 24.04 ROS container below. Do not add Ubuntu 24.04 ROS apt sources to the 22.04 host.
- **Ubuntu 24.04:** native Jazzy binaries are an option if the team's JetPack installation supports that host OS. Do not upgrade or reflash JetPack just for this baseline.
- **Other host or unexpected architecture:** review the installed image with the team. The target Jetson run should report `aarch64`.

### Container (recommended on Ubuntu 22.04)

Prerequisite: Docker Engine already installed on the Jetson. From the root of a clean checkout on the host:

```bash
docker pull ros:jazzy
docker image inspect ros:jazzy --format '{{.Os}}/{{.Architecture}} {{.Id}} {{json .RepoDigests}}'
docker run --rm -it --mount "type=bind,src=$PWD,dst=/checkout,readonly" ros:jazzy bash
```

Confirm the image reports `linux/arm64` on Jetson. Inside the container, copy the source to a writable workspace:

```bash
mkdir /tmp/robosub
cp -a /checkout/src /tmp/robosub/
cd /tmp/robosub
```

The container needs no NVIDIA runtime, privileged mode, host networking, or device mappings. Build results and logs are discarded when it exits; save the version and test output before then. `ros:jazzy` is a moving tag: record the digest and image ID above; use `ros@sha256:…` with the recorded repository digest to rerun the accepted image.

### Native Ubuntu 24.04

Follow the [official Jazzy Ubuntu deb setup](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) for ROS apt sources, then install `ros-jazzy-ros-base` and `ros-dev-tools`. If rosdep is not initialized, run `sudo rosdep init` once. Use a fresh Bash shell without another ROS distribution, ROS overlay, virtual environment, or alternate Python active. Run the following steps at the root of the clean checkout.

## Build, launch, and test

Run these in the chosen ROS environment and workspace:

```bash
source /opt/ros/jazzy/setup.bash
rosdep update --rosdistro jazzy
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y
colcon build --base-paths src
source install/local_setup.bash
env -u ROS_DOMAIN_ID -u DISABLE_ROS_ISOLATION \
  colcon test --base-paths src --return-code-on-test-failure
colcon test-result --verbose
```

The [isolated launch-test runner](https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Testing/Integration.html#register-the-test-in-the-cmakelists-txt) selects a domain for the automated test. The test verifies that a YAML override reaches a subscriber and that invalid configuration fails launch. Expect zero failures and zero errors.

To check the default launch, leave the workspace after sourcing the overlay. Use an unused domain ID if 78 is already in use:

```bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=78
cd /tmp
ros2 launch robosub_bringup baseline.launch.py
```

Open a second terminal in the **same environment** and change to the same workspace. For Docker, use `docker ps` and `docker exec -it CONTAINER_ID bash`, then `cd /tmp/robosub`. Use the same domain ID in both terminals:

```bash
source /opt/ros/jazzy/setup.bash
source install/local_setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_DOMAIN_ID=78
timeout 20s ros2 topic echo --once /robosub/baseline/heartbeat std_msgs/msg/String
```

Expect `data: robosub baseline ready`. Stop the launch with Ctrl-C. To try your own config, copy [baseline.yaml](<../src/robosub_bringup/config/baseline.yaml>), edit `message`, and pass its absolute path with `params_file:=/absolute/path/to/custom.yaml`.

## Version evidence and integration gate

Development smoke check (2026-12-12, **not Jetson acceptance**): Linux x86_64, Ubuntu 24.04.5 LTS inside the Docker Official Image `ros:jazzy` at repository digest `sha256:066420e07f60aa18262f2479981def87ebcfcec42eefb0c0c57c4a46098348ca`. The clean build, automated YAML override check, and default launch heartbeat ran successfully. Versions below are upstream versions, without Ubuntu package suffixes:

| Component | Tested version |
| --- | --- |
| ROS / ros-base / RMW Fast DDS | Jazzy / 0.11.0 / 8.4.4 |
| Python / CMake / colcon-core / rosdep | 3.12.3 / 3.28.3 / 0.21.3 / 0.27.0 |
| ament_cmake / ament_index_python | 2.5.6 / 1.8.4 |
| ament_cmake_ros / domain_coordinator | 0.12.1 / 0.12.1 |
| launch / launch_ros / ros2launch | 3.4.11 / 0.26.12 / 0.26.12 |
| rclpy / std_msgs | 7.1.12 / 5.3.8 |
| launch_testing / launch_testing_ament_cmake | 3.4.11 / 3.4.11 |

From the **ROS environment** (inside the container if used), capture:

```bash
printf 'ROS_DISTRO=%s\n' "$ROS_DISTRO"
uname -m
cat /etc/os-release
python3 --version
rosdep --version
ros2 doctor --report
dpkg-query -W -f='${Package}=${Version}\n' \
  ros-jazzy-{ros-base,ros2launch,ament-cmake,ament-cmake-ros,ament-index-python,domain-coordinator,launch,launch-ros,rclpy,std-msgs,launch-testing,launch-testing-ament-cmake,rmw-fastrtps-cpp} \
  cmake python3 python3-colcon-core python3-rosdep
```

**Jetson acceptance: pending.** On the actual Orin Nano, save the host and ROS environment versions, the checkout commit (`git rev-parse HEAD` on the host), the image digest/ID if applicable, and the clean build, test, and manual launch output in KAN-16. Resolve and re-test any architecture, host OS, ROS, or dependency incompatibility before attaching hardware. The isolated baseline does not establish MAVROS or device compatibility.
