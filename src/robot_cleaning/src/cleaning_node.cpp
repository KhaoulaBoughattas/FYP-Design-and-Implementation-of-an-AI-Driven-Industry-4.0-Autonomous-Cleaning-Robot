/**
 * cleaning_node.cpp
 * FR2  — Liquid cleaning system: spray ON during motion, OFF when stopped
 * FR2  — Monitors liquid level and warns when low
 * FR10 — Logs cleaning events
 */

#include <chrono>
#include <fstream>
#include <memory>
#include <sstream>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_msgs/msg/string.hpp"
#include "geometry_msgs/msg/twist.hpp"

using namespace std::chrono_literals;

class CleaningNode : public rclcpp::Node
{
public:
  CleaningNode()
  : Node("cleaning_node"),
    mission_cleaning_active_(false),
    robot_is_moving_(false),
    spray_active_(false),
    liquid_level_(100.0f),
    liquid_warned_(false)
  {
    // Subscribe to mission command: enable/disable cleaning system
    cleaning_cmd_sub_ = this->create_subscription<std_msgs::msg::Bool>(
      "/cleaning_motor_cmd", 10,
      std::bind(&CleaningNode::cleaningCmdCallback, this, std::placeholders::_1));

    // Subscribe to cmd_vel to detect motion (FR2: spray only when moving)
    cmd_vel_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
      "/cmd_vel", 10,
      std::bind(&CleaningNode::cmdVelCallback, this, std::placeholders::_1));

    // Publishers
    spray_state_pub_ = this->create_publisher<std_msgs::msg::Bool>(
      "/spray_active", 10);

    liquid_level_pub_ = this->create_publisher<std_msgs::msg::Float32>(
      "/liquid_level", 10);

    cleaning_event_pub_ = this->create_publisher<std_msgs::msg::String>(
      "/cleaning_event", 10);

    // Update loop: monitor state and liquid level
    timer_ = this->create_wall_timer(
      500ms, std::bind(&CleaningNode::updateLoop, this));

    // Log file (FR10)
    log_file_.open("/tmp/cleaning_events.log", std::ios::app);
    logEvent("CleaningNode started");

    RCLCPP_INFO(this->get_logger(), "Cleaning Node Started — Liquid: %.0f%%", liquid_level_);
  }

  ~CleaningNode()
  {
    if (log_file_.is_open()) {
      logEvent("CleaningNode shutdown");
      log_file_.close();
    }
  }

private:
  // ============================================================
  void cleaningCmdCallback(const std_msgs::msg::Bool::SharedPtr msg)
  {
    bool was_active = mission_cleaning_active_;
    mission_cleaning_active_ = msg->data;

    if (mission_cleaning_active_ && !was_active) {
      RCLCPP_INFO(this->get_logger(), "🧹 Cleaning system ENABLED by mission");
      logEvent("CLEANING_SYSTEM_ENABLED");
    } else if (!mission_cleaning_active_ && was_active) {
      RCLCPP_INFO(this->get_logger(), "🧹 Cleaning system DISABLED by mission");
      logEvent("CLEANING_SYSTEM_DISABLED");
    }
  }

  void cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
  {
    // Robot is moving if linear or angular velocity is non-negligible
    double speed = std::abs(msg->linear.x) + std::abs(msg->angular.z);
    robot_is_moving_ = (speed > 0.01);
  }

  // ============================================================
  // FR2: Spray is ON only when mission enabled AND robot is moving
  // FR2: Liquid level decreases during spray
  // ============================================================
  void updateLoop()
  {
    // Determine spray state
    bool should_spray = mission_cleaning_active_ && robot_is_moving_ && (liquid_level_ > 0.0f);

    // Detect state change
    if (should_spray != spray_active_) {
      spray_active_ = should_spray;

      if (spray_active_) {
        RCLCPP_INFO(this->get_logger(), "💧 Spray ON");
        logEvent("SPRAY_ON");
      } else {
        RCLCPP_INFO(this->get_logger(), "💧 Spray OFF");
        logEvent("SPRAY_OFF");
      }
    }

    // Consume liquid when spraying (0.01%/500ms = 0.02%/s)
    if (spray_active_) {
      liquid_level_ = std::max(0.0f, liquid_level_ - 0.01f);
    }

    // Liquid level warnings (FR2)
    if (!liquid_warned_ && liquid_level_ < 20.0f) {
      RCLCPP_WARN(this->get_logger(),
        "💧 Liquid level LOW: %.1f%%", liquid_level_);
      logEvent("LIQUID_LOW — " + std::to_string(liquid_level_) + "%");
      publishEvent("LIQUID_LOW");
      liquid_warned_ = true;
    }
    if (liquid_level_ <= 0.0f && spray_active_) {
      RCLCPP_ERROR(this->get_logger(), "💧 Liquid EMPTY — spray disabled");
      logEvent("LIQUID_EMPTY");
      publishEvent("LIQUID_EMPTY");
      spray_active_ = false;
    }

    // Publish spray state
    std_msgs::msg::Bool spray_msg;
    spray_msg.data = spray_active_;
    spray_state_pub_->publish(spray_msg);

    // Publish liquid level
    std_msgs::msg::Float32 level_msg;
    level_msg.data = liquid_level_;
    liquid_level_pub_->publish(level_msg);
  }

  void publishEvent(const std::string & event)
  {
    std_msgs::msg::String msg;
    msg.data = event;
    cleaning_event_pub_->publish(msg);
  }

  void logEvent(const std::string & event)
  {
    if (!log_file_.is_open()) return;
    std::ostringstream oss;
    oss << "[" << this->now().seconds() << "] " << event << "\n";
    log_file_ << oss.str();
    log_file_.flush();
  }

  // ROS interfaces
  rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr cleaning_cmd_sub_;
  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_sub_;
  rclcpp::Publisher<std_msgs::msg::Bool>::SharedPtr spray_state_pub_;
  rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr liquid_level_pub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr cleaning_event_pub_;
  rclcpp::TimerBase::SharedPtr timer_;

  // State
  bool mission_cleaning_active_;
  bool robot_is_moving_;
  bool spray_active_;
  float liquid_level_;
  bool liquid_warned_;

  std::ofstream log_file_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CleaningNode>());
  rclcpp::shutdown();
  return 0;
}
