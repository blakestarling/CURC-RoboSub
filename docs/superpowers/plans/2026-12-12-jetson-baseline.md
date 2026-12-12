# Jetson Baseline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development (recommended) or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give KAN-16 a reproducible, hardware-free ROS 2 Jazzy build and launch on the way to Jetson acceptance.

**Architecture:** Repository-root colcon workspace with one `robosub_bringup` package. Install a Python heartbeat executable, Python launch file, and YAML configuration into the ROS overlay; test through the installed launch and actual ROS topic.

**Tech Stack:** ROS 2 Jazzy, ament_cmake, rclpy, launch_testing, colcon.

**Spec:** KAN-16 and Final Design Review PDF pp. 19, 21, 22; team confirmed Jetson Orin Nano with JetPack.

## Global Constraints

- Default launch needs no hardware, simulator, GPU, or vehicle connection.
- ROS 2 Jazzy; native on supported Ubuntu 24.04, Ubuntu 24.04 ROS container when JetPack host is Ubuntu 22.04.
- Treat x86_64 results as development evidence only; actual Jetson and dependency versions must be recorded before hardware integration.

## Review Focus

- Installed package must not depend on the checkout paths to resolve its launch or default YAML.
- A YAML override must reach the publisher, not merely appear as a launch argument.
- A test must not rely on an existing external ROS graph or hardware.
- A JetPack host's OS must not be conflated with the ROS container OS.

### Task 1: Bringup package and smoke test

**Files:** `.gitignore`, `src/robosub_bringup/{package.xml,CMakeLists.txt,launch/baseline.launch.py,config/baseline.yaml,scripts/heartbeat,test/test_baseline.py,test/override.yaml}`.

- [x] Write the launch test for `/robosub/baseline/heartbeat` (`std_msgs/msg/String`); assert the YAML override publishes `override from smoke test`. Run against the Jazzy underlay to observe the missing package failure.
- [x] Install the package, `heartbeat` executable, and launch/config assets. `generate_launch_description()` launches the heartbeat in `/robosub/baseline`, with optional `params_file`. Default config publishes `robosub baseline ready` once per second.
- [x] Build in empty directories. Run `colcon test` and `colcon test-result --verbose`. Launch the installed package with default arguments outside the checkout and receive the default heartbeat.

### Task 2: Reproduction and hardware gate

**Files:** `README.md`, `docs/jetson-baseline.md`.

- [x] Document native and container setup, build, launch, manual check, and automated test. Record the tested environment's versions; give a Jetson run checklist with commands to collect platform and dependency evidence.
- [x] Independently review package and instructions. Re-run verification; leave Jetson acceptance open unless executed on the actual board.

Review follow-up: the baseline now fails on invalid configuration rather than reporting a successful exit, and the test uses the Jazzy domain coordinator. Both issues reproduced before the fixes and passed after them.
