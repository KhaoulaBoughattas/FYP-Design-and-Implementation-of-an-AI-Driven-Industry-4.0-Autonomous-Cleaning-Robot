cmake_minimum_required(VERSION 3.8)
project(robot_logger)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(tf2 REQUIRED)

add_executable(logger_node src/logger_node.cpp)

ament_target_dependencies(logger_node
  rclcpp
  nav_msgs
  std_msgs
  tf2
)

install(TARGETS logger_node DESTINATION lib/${PROJECT_NAME})
ament_package()
