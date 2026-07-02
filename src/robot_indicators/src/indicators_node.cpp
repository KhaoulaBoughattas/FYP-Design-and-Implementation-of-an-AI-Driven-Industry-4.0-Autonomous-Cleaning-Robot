/**
 * indicator_node.cpp
 * FR7  — Directional blinkers: left blink on left turn, right blink on right turn
 * FR8  — Red LED + buzzer on prolonged danger
 * NFR1 — Modular: subscribes to /safety_indicator and /cmd_vel independently
 */

#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
#include "geometry_msgs/msg/twist.hpp"

using namespace std::chrono_literals;

class IndicatorNode : public rclcpp::Node
{
public:
  IndicatorNode()
  : Node("indicator_node"),
    blink_state_(false),
    danger_mode_(false),
    current_angular_z_(0.0)
  {
    // Subscribe to safety events (FR8)
    safety_sub_ = this->create_subscription<std_msgs::msg::String>(
      "/safety_indicator", 10,
      std::bind(&IndicatorNode::safetyCallback, this, std::placeholders::_1));

    // Subscribe to cmd_vel to know turning direction (FR7)
    cmd_vel_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
      "/cmd_vel", 10,
      std::bind(&IndicatorNode::cmdVelCallback, this, std::placeholders::_1));

    // Publish indicator state (for visualization / hardware GPIO)
    indicator_state_pub_ = this->create_publisher<std_msgs::msg::String>(
      "/indicator_state", 10);

    // Blink timer at ~1.5 Hz (FR7: standard 1-2Hz blink frequency)
    blink_timer_ = this->create_wall_timer(
      333ms, std::bind(&IndicatorNode::blinkLoop, this));

    RCLCPP_INFO(this->get_logger(), "Indicator Node Started (FR7 + FR8)");
  }

private:
  // ============================================================
  void safetyCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    if (msg->data == "RED_BLINK_BUZZER_ON") {
      if (!danger_mode_) {
        RCLCPP_ERROR(this->get_logger(),
          "🚨 DANGER MODE ACTIVE — Red LED blinking + Buzzer ON");
        danger_mode_ = true;
      }
    } else {
      if (danger_mode_) {
        RCLCPP_INFO(this->get_logger(), "✅ Danger cleared — indicators normal");
        danger_mode_ = false;
      }
    }
  }

  // ============================================================
  void cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
  {
    current_angular_z_ = msg->angular.z;
  }

  // ============================================================
  // FR7 — Directional blinkers + FR8 danger mode
  // Called at ~1.5 Hz (333ms interval)
  // ============================================================
  void blinkLoop()
  {
    blink_state_ = !blink_state_;
    std::string state_str;

    if (danger_mode_) {
      // FR8: Red blink on all indicators + buzzer
      state_str = blink_state_ ? "DANGER_RED_ON_BUZZER_ON" : "DANGER_RED_OFF_BUZZER_ON";
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 2000,
        "🔴 DANGER: LED=%s BUZZER=ON", blink_state_ ? "ON" : "OFF");

    } else if (current_angular_z_ > 0.05) {
      // FR7: Turning LEFT (positive angular.z in ROS convention)
      state_str = blink_state_ ? "LEFT_BLINK_ON" : "LEFT_BLINK_OFF";
      if (blink_state_) {
        RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 1000,
          "⬅️  LEFT indicator blinking");
      }

    } else if (current_angular_z_ < -0.05) {
      // FR7: Turning RIGHT (negative angular.z)
      state_str = blink_state_ ? "RIGHT_BLINK_ON" : "RIGHT_BLINK_OFF";
      if (blink_state_) {
        RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 1000,
          "➡️  RIGHT indicator blinking");
      }

    } else {
      // Moving straight or stopped — all indicators off
      state_str = "ALL_OFF";
    }

    std_msgs::msg::String out;
    out.data = state_str;
    indicator_state_pub_->publish(out);
  }

  // --- ROS interfaces ---
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr safety_sub_;
  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_sub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr indicator_state_pub_;
  rclcpp::TimerBase::SharedPtr blink_timer_;

  // --- State ---
  bool blink_state_;
  bool danger_mode_;
  double current_angular_z_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<IndicatorNode>());
  rclcpp::shutdown();
  return 0;
}
