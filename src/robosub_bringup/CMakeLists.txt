cmake_minimum_required(VERSION 3.10)
project(robosub_bringup)

find_package(ament_cmake REQUIRED)

install(PROGRAMS scripts/heartbeat DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch config DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_ros REQUIRED)
  find_package(launch_testing_ament_cmake REQUIRED)
  add_launch_test(test/test_baseline.py TIMEOUT 40
    RUNNER "${ament_cmake_ros_DIR}/run_test_isolated.py"
    ENV ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST ROS_STATIC_PEERS=)
endif()

ament_package()
