/**
 * navigation_node.cpp
 * FR1 — Acts as Nav2 integration bridge
 *
 * Nav2 publishes velocity commands to /cmd_vel by default.
 * Our architecture uses cmd_vel_mux which combines:
 *   /safety_cmd_vel  (highest priority)
 *   /teleop_cmd_vel  (medium)
 *   /nav_cmd_vel     (Nav2, lowest)
 *
 * This node bridges Nav2's /cmd_vel output → /nav_cmd_vel
 * so the mux can apply safety priority correctly.
 *
 * It also monitors /scan for emergency context logging (FR10).
 * Actual path planning and obstacle avoidance is handled by Nav2.
 */

#include <chrono>
#include <memory>
#include <fstream>
#include <sstream>

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class NavigationNode : public rclcpp::Node
{
public:
  NavigationNode()
  : Node("navigation_node"),
    nearest_obstacle_(10.0f)
  {
    // Subscribe to Nav2's output velocity
    nav2_cmd_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
      "/cmd_vel_nav", 10,
      std::bind(&NavigationNode::nav2CmdCallback, this, std::placeholders::_1));

    // Subscribe to lidar for proximity awareness
    scan_sub_ = this->create_subscription<sensor_msgs::msg::LaserScan>(
      "/scan", rclcpp::SensorDataQoS(),
      std::bind(&NavigationNode::scanCallback, this, std::placeholders::_1));

    // Publish to nav_cmd_vel (input to cmd_vel_mux)
    nav_cmd_pub_ = this->create_publisher<geometry_msgs::msg::Twist>(
      "/nav_cmd_vel", 10);

    // Publish navigation status for FR10 logging
    status_pub_ = this->create_publisher<std_msgs::msg::String>(
      "/navigation_status", 10);

    // Status report timer
    status_timer_ = this->create_wall_timer(
      2s, std::bind(&NavigationNode::publishStatus, this));

    RCLCPP_INFO(this->get_logger(),
      "Navigation Bridge Node started");
    RCLCPP_INFO(this->get_logger(),
      "  Bridging: /cmd_vel_nav → /nav_cmd_vel");
    RCLCPP_INFO(this->get_logger(),
      "  Nav2 handles planning. Configure nav2_params.yaml for robot dimensions.");
  }

private:
  void nav2CmdCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
  {
    // Forward Nav2 commands to the mux input
    nav_cmd_pub_->publish(*msg);
  }

  void scanCallback(const sensor_msgs::msg::LaserScan::SharedPtr msg)
  {
    if (msg->ranges.empty()) return;

    // Find nearest obstacle across all rays
    float min_dist = msg->range_max;
    for (float r : msg->ranges) {
      if (r >= msg->range_min && r <= msg->range_max) {
        if (r < min_dist) min_dist = r;
      }
    }
    nearest_obstacle_ = min_dist;
  }

  void publishStatus()
  {
    std_msgs::msg::String msg;
    std::ostringstream oss;
    oss << "NAV_BRIDGE_OK nearest_obstacle=" << nearest_obstacle_ << "m";
    msg.data = oss.str();
    status_pub_->publish(msg);

    RCLCPP_DEBUG(this->get_logger(),
      "Nearest obstacle: %.2fm", nearest_obstacle_);
  }

  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr nav2_cmd_sub_;
  rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr scan_sub_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr nav_cmd_pub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr status_pub_;
  rclcpp::TimerBase::SharedPtr status_timer_;

  float nearest_obstacle_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<NavigationNode>());
  rclcpp::shutdown();
  return 0;
}
